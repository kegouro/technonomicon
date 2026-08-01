from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .application.planner import ApplicationPlanner
from .application.transaction import ApplicationTransaction
from .context.compiler import ContextCompiler
from .enums import HydrationLevel
from .models import ApplicationPlan
from .registry.compiler import RegistryCompiler
from .registry.sqlite_registry import SQLiteRegistry
from .repository.profiler import RepositoryProfiler
from .retrieval.resolver import RecipeResolver


def _root() -> Path:
    return Path.cwd()


def _default_registry_path() -> Path:
    """Return the Technikon registry, with a read-compatible legacy fallback."""
    primary = _root() / ".technikon" / "registry.sqlite"
    legacy = _root() / ".ppm" / "registry.sqlite"
    if not primary.exists() and legacy.exists():
        return legacy
    return primary


def _registry(path: str | None) -> SQLiteRegistry:
    return SQLiteRegistry(Path(path) if path else _default_registry_path())


def _parse_value(value: str) -> Any:
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value


def _sets(items: list[str]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for item in items:
        if "=" not in item:
            raise ValueError(f"--set requires key=value, got {item!r}")
        key, value = item.split("=", 1)
        result[key] = _parse_value(value)
    return result


def build_parser(*, prog: str = "technikon") -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=prog,
        description="Pharos Technikon — executable knowledge for bounded intelligence",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--db", help="registry SQLite path")
    sub = parser.add_subparsers(dest="command", required=True)

    compile_parser = sub.add_parser("compile", help="compile procedure packages into SQLite/FTS")
    compile_parser.add_argument("--recipes", default="recipes")

    search_parser = sub.add_parser("search", help="search procedures")
    search_parser.add_argument("query")
    search_parser.add_argument("--language", default="python")
    search_parser.add_argument("--repository-id")
    search_parser.add_argument("--limit", type=int, default=5)

    inspect_parser = sub.add_parser("inspect", help="hydrate a procedure")
    inspect_parser.add_argument("recipe_id")
    inspect_parser.add_argument(
        "--level",
        action="append",
        choices=[level.value for level in HydrationLevel],
        default=[],
    )
    inspect_parser.add_argument("--token-budget", type=int, default=4096)

    plan_parser = sub.add_parser("plan", help="create a hash-bound application plan")
    plan_parser.add_argument("recipe_id")
    plan_parser.add_argument("--target", required=True)
    plan_parser.add_argument("--workspace", required=True)
    plan_parser.add_argument("--set", action="append", default=[])
    plan_parser.add_argument("--output", required=True)

    apply_parser = sub.add_parser("apply", help="dry-run or apply a saved plan")
    apply_parser.add_argument("plan_path")
    apply_parser.add_argument("--dry-run", action="store_true")

    # repo subcommand group
    repo_parser = sub.add_parser("repo", help="repository inspection tools")
    repo_sub = repo_parser.add_subparsers(dest="repo_command", required=True)

    repo_inspect_parser = repo_sub.add_parser(
        "inspect", help="inspect repository and produce RepositoryProfile"
    )
    repo_inspect_parser.add_argument("path", help="path to repository root")
    repo_inspect_parser.add_argument("--output", help="optional output JSON file")

    sub.add_parser("doctor", help="check local registry prerequisites")
    return parser


def _run(argv: list[str] | None, *, prog: str) -> int:
    parser = build_parser(prog=prog)
    args = parser.parse_args(argv)
    registry = _registry(args.db)
    try:
        if args.command == "compile":
            count, registry_hash = RegistryCompiler(Path(args.recipes), registry).compile()
            print(
                json.dumps(
                    {
                        "status": "ok",
                        "procedures": count,
                        "registry_hash": registry_hash,
                        "registry_path": str(registry.db_path),
                    },
                    indent=2,
                )
            )
            return 0
        if args.command == "search":
            result = RecipeResolver(registry).search(
                args.query,
                language=args.language,
                repository_id=args.repository_id,
                limit=args.limit,
            )
            print(result.model_dump_json(indent=2))
            return 0 if result.hits else 2
        if args.command == "inspect":
            levels = tuple(HydrationLevel(level) for level in (args.level or ["L0"]))
            bundle = ContextCompiler(registry).hydrate(
                args.recipe_id,
                levels=levels,
                token_budget=args.token_budget,
            )
            print(bundle.model_dump_json(indent=2))
            return 0
        if args.command == "plan":
            plan = ApplicationPlanner(registry).plan(
                args.recipe_id,
                target=Path(args.target),
                workspace=Path(args.workspace),
                supplied_parameters=_sets(args.set),
            )
            output = Path(args.output)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(plan.model_dump_json(indent=2) + "\n", encoding="utf-8")
            print(
                json.dumps(
                    {"status": "ok", "plan": str(output), "plan_id": plan.plan_id},
                    indent=2,
                )
            )
            return 0
        if args.command == "apply":
            plan = ApplicationPlan.model_validate_json(
                Path(args.plan_path).read_text(encoding="utf-8")
            )
            report = ApplicationTransaction().execute(plan, dry_run=args.dry_run)
            print(report.model_dump_json(indent=2))
            return 0 if report.status.value in {"DRY_RUN", "VERIFIED", "NO_CHANGE"} else 3
        if args.command == "repo" and args.repo_command == "inspect":
            profile = RepositoryProfiler(args.path).profile()
            json_str = profile.model_dump_json(indent=2)
            if args.output:
                out_path = Path(args.output)
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(json_str + "\n", encoding="utf-8")
            print(json_str)
            return 0
        if args.command == "doctor":
            import sqlite3

            import pydantic
            import yaml

            with sqlite3.connect(":memory:") as connection:
                connection.execute("CREATE VIRTUAL TABLE x USING fts5(content)")
            print(
                json.dumps(
                    {
                        "status": "ok",
                        "project": "Pharos Technikon",
                        "version": __version__,
                        "invoked_as": prog,
                        "python": sys.version.split()[0],
                        "pydantic": pydantic.__version__,
                        "yaml": yaml.__version__,
                        "sqlite_fts5": True,
                        "default_registry": str(_default_registry_path()),
                        "model_required": False,
                    },
                    indent=2,
                )
            )
            return 0
    except Exception as exc:  # CLI boundary: typed failure without traceback by default.
        print(
            json.dumps(
                {"status": "error", "type": type(exc).__name__, "message": str(exc)},
                indent=2,
            ),
            file=sys.stderr,
        )
        return 1
    return 1


def main(argv: list[str] | None = None) -> int:
    """Run the public Technikon CLI."""
    return _run(argv, prog="technikon")


def legacy_main(argv: list[str] | None = None) -> int:
    """Run the temporary compatibility CLI under the historical ``ppm`` name."""
    return _run(argv, prog="ppm")


if __name__ == "__main__":
    raise SystemExit(main())
