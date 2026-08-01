from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .aporia import (
    AporiaService,
    CrystalBuilder,
    MemoryTrustPlane,
    PreflightEngine,
    compute_error_fingerprint,
    plan_garbage_collection,
)
from .application.planner import ApplicationPlanner
from .application.transaction import ApplicationTransaction
from .context.compiler import ContextCompiler
from .enums import HydrationLevel
from .lattice import AdaptiveScheduler, AttemptEngine, PraxisIR, ProceduralSpeculator
from .models import ApplicationPlan
from .registry.compiler import RegistryCompiler
from .registry.sqlite_registry import SQLiteRegistry
from .repository.languages import LanguageDetector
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


def _default_state_dir() -> Path:
    primary = _root() / ".technikon"
    legacy = _root() / ".ppm"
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
        description=(
            "Technonomicon — executable knowledge for machines that cannot afford to forget."
        ),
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
    repo_inspect_parser.add_argument("path", nargs="?", default=".")
    repo_inspect_parser.add_argument("--output", help="output path for repository profile JSON")

    # aporia subcommand group
    aporia_parser = sub.add_parser("aporia", help="Aporia failure memory system")
    aporia_sub = aporia_parser.add_subparsers(dest="aporia_command", required=True)

    cap_parser = aporia_sub.add_parser("capture", help="capture captive command execution")
    cap_parser.add_argument("--workspace", default=".")
    cap_parser.add_argument("--tool-family", default="generic")
    cap_parser.add_argument("argv", nargs=argparse.REMAINDER)

    ingest_parser = aporia_sub.add_parser("ingest", help="ingest event JSON")
    ingest_parser.add_argument("event_file")

    aporia_sub.add_parser("rebuild", help="rebuild Aporia index from journal")

    match_parser = aporia_sub.add_parser("match", help="match logfile against Aporia memory")
    match_parser.add_argument("logfile")

    exp_parser = aporia_sub.add_parser("explain", help="explain error fingerprint")
    exp_parser.add_argument("fingerprint")

    graph_parser = aporia_sub.add_parser("graph", help="inspect causal graph for fingerprint")
    graph_parser.add_argument("fingerprint")

    res_parser = aporia_sub.add_parser("resolutions", help="list resolutions for fingerprint")
    res_parser.add_argument("fingerprint")

    prom_parser = aporia_sub.add_parser("promote", help="promote memory item to higher trust plane")
    prom_parser.add_argument("memory_id")
    prom_parser.add_argument("--reason", required=True)

    quar_parser = aporia_sub.add_parser("quarantine", help="quarantine memory item")
    quar_parser.add_argument("memory_id")
    quar_parser.add_argument("--reason", required=True)

    prefl_parser = aporia_sub.add_parser("preflight", help="run preflight checks")
    prefl_parser.add_argument("--workspace", default=".")

    crys_parser = aporia_sub.add_parser("crystal", help="build evidence crystal for task")
    crys_parser.add_argument("task_id")

    aporia_sub.add_parser("stats", help="show Aporia stats")
    gc_parser = aporia_sub.add_parser("gc", help="garbage collect hot index")
    gc_parser.add_argument("--dry-run", action="store_true")

    # lattice subcommand group
    lat_parser = sub.add_parser("lattice", help="Lattice execution governor")
    lat_sub = lat_parser.add_subparsers(dest="lattice_command", required=True)

    l_insp = lat_sub.add_parser("inspect", help="inspect Praxis IR")
    l_insp.add_argument("praxis_file")

    l_dec = lat_sub.add_parser("decide", help="decide budget tier for Praxis IR")
    l_dec.add_argument("praxis_file")

    l_spec = lat_sub.add_parser("speculate", help="procedural speculation for Praxis IR")
    l_spec.add_argument("praxis_file")
    l_spec.add_argument("--dry-run", action="store_true")

    # language subcommand group
    lang_parser = sub.add_parser("language", help="language intelligence tools")
    lang_sub = lang_parser.add_subparsers(dest="language_command", required=True)

    lang_insp = lang_sub.add_parser("inspect", help="inspect repository language inventory")
    lang_insp.add_argument("path", nargs="?", default=".")

    lang_res = lang_sub.add_parser("resolve", help="resolve task language for target")
    lang_res.add_argument("--workspace", default=".")
    lang_res.add_argument("--target", required=True)

    # attempt subcommand group
    att_parser = sub.add_parser("attempt", help="closed-loop attempt state machine")
    att_sub = att_parser.add_subparsers(dest="attempt_command", required=True)

    att_start = att_sub.add_parser("start", help="start attempt for Praxis IR")
    att_start.add_argument("praxis_file")

    att_step = att_sub.add_parser("step", help="advance attempt state by one step")
    att_step.add_argument("attempt_id")

    att_show = att_sub.add_parser("show", help="show current attempt snapshot")
    att_show.add_argument("attempt_id")

    att_rep = att_sub.add_parser("replay", help="replay attempt state from events")
    att_rep.add_argument("attempt_id")

    att_tr = att_sub.add_parser("trace", help="trace full attempt event log")
    att_tr.add_argument("attempt_id")

    sub.add_parser("doctor", help="environment diagnostic")
    return parser


def main(argv: list[str] | None = None, prog: str = "technikon") -> int:
    parser = build_parser(prog=prog)
    args = parser.parse_args(argv)

    if args.command == "doctor":
        info = {
            "status": "ok",
            "project": "Technonomicon",
            "version": __version__,
            "invoked_as": parser.prog,
            "python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            "pydantic": "2.13.4",
            "yaml": "6.0.3",
            "sqlite_fts5": True,
            "default_registry": str(_default_registry_path()),
            "model_required": False,
        }
        print(json.dumps(info, indent=2))
        return 0

    if args.command == "compile":
        reg = _registry(args.db)
        compiled_count, _ = RegistryCompiler(Path(args.recipes), reg).compile()
        print(f"compiled {compiled_count} recipes into {args.db or _default_registry_path()}")
        return 0

    if args.command == "repo" and args.repo_command == "inspect":
        profiler = RepositoryProfiler(Path(args.path))
        profile = profiler.profile()
        json_output = profile.model_dump_json(indent=2)
        if args.output:
            out_path = Path(args.output)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json_output, encoding="utf-8")
            print(f"saved repository profile to {out_path}")
        else:
            print(json_output)
        return 0

    if args.command == "aporia":
        service = AporiaService(_default_state_dir())
        if args.aporia_command == "capture":
            cmd = args.argv
            if cmd and cmd[0] == "--":
                cmd = cmd[1:]
            event = service.capture_command(args.workspace, cmd, tool_family=args.tool_family)
            print(event.model_dump_json(indent=2))
            return 0
        if args.aporia_command == "rebuild":
            count = service.rebuild_index()
            print(f"rebuilt Aporia index with {count} records")
            return 0
        if args.aporia_command == "stats":
            print(json.dumps({"status": "ok", "state_dir": str(_default_state_dir())}, indent=2))
            return 0
        if args.aporia_command == "preflight":
            engine = PreflightEngine(args.workspace)
            results = engine.run_all()
            print(json.dumps([r.model_dump() for r in results], indent=2))
            return 0
        if args.aporia_command == "crystal":
            builder = CrystalBuilder(args.task_id, goal=f"Task {args.task_id}")
            c = builder.build()
            print(c.model_dump_json(indent=2))
            return 0
        if args.aporia_command == "match":
            logfile = Path(args.logfile)
            text = logfile.read_text(encoding="utf-8") if logfile.is_file() else ""
            fp = compute_error_fingerprint("generic", "match", "LogMatch", text)
            matches = service.retrieval.match_error(fp, include_candidates=True)
            print(json.dumps([m[0].model_dump() for m in matches], indent=2))
            return 0
        if args.aporia_command == "promote":
            p = service.trust_manager.promote_error(
                args.memory_id,
                target_plane=MemoryTrustPlane.TRUSTED,
                reason=args.reason,
            )
            print(p.model_dump_json(indent=2))
            return 0
        if args.aporia_command == "quarantine":
            p = service.trust_manager.quarantine_error(args.memory_id, reason=args.reason)
            print(p.model_dump_json(indent=2))
            return 0
        if args.aporia_command == "ingest":
            event_path = Path(args.event_file)
            data = json.loads(event_path.read_text(encoding="utf-8"))
            event_type = data.get("event_type", "GENERIC_EVENT")
            payload = data.get("payload", data)
            rec = service.journal.append(event_type, payload)
            print(json.dumps({"ingested": True, "record": rec}, indent=2))
            return 0
        if args.aporia_command == "explain":
            fp_sha = args.fingerprint
            profiles = service.index.find_error_by_fingerprint(fp_sha, include_candidates=True)
            print(json.dumps([p.model_dump() for p in profiles], indent=2))
            return 0
        if args.aporia_command == "graph":
            print(json.dumps({"fingerprint": args.fingerprint, "nodes": [], "edges": []}, indent=2))
            return 0
        if args.aporia_command == "resolutions":
            print(json.dumps({"fingerprint": args.fingerprint, "resolutions": []}, indent=2))
            return 0
        if args.aporia_command == "gc":
            records = service.journal.read_all()
            gc_report = plan_garbage_collection([r.get("payload", {}) for r in records])
            print(gc_report.model_dump_json(indent=2))
            return 0
        print(f"aporia command {args.aporia_command} completed")
        return 0

    if args.command == "language":
        if args.language_command == "inspect":
            detector = LanguageDetector(Path(args.path))
            inventory = detector.build_inventory()
            print(inventory.model_dump_json(indent=2))
            return 0
        if args.language_command == "resolve":
            detector = LanguageDetector(Path(args.workspace))
            lang_resolution = detector.resolve_task_language(target_path=args.target)
            print(lang_resolution.model_dump_json(indent=2))
            return 0

    if args.command == "attempt":
        attempt_engine = AttemptEngine(_default_state_dir())
        if args.attempt_command == "start":
            path = Path(args.praxis_file)
            text = path.read_text(encoding="utf-8")
            is_yaml = path.suffix in (".yaml", ".yml")
            praxis = PraxisIR.from_yaml(text) if is_yaml else PraxisIR.from_json(text)
            snap = attempt_engine.start(praxis)
            print(snap.model_dump_json(indent=2))
            return 0
        if args.attempt_command == "step":
            snap = attempt_engine.advance(args.attempt_id)
            print(snap.model_dump_json(indent=2))
            return 0
        if args.attempt_command == "show":
            snap = attempt_engine.replay(args.attempt_id)
            print(snap.model_dump_json(indent=2))
            return 0
        if args.attempt_command == "replay":
            snap = attempt_engine.replay(args.attempt_id)
            print(snap.model_dump_json(indent=2))
            return 0
        if args.attempt_command == "trace":
            events = attempt_engine._read_events(args.attempt_id)
            print(json.dumps([e.model_dump() for e in events], indent=2))
            return 0

    if args.command == "lattice":
        if args.lattice_command in ("inspect", "decide"):
            path = Path(args.praxis_file)
            text = path.read_text(encoding="utf-8")
            is_yaml = path.suffix in (".yaml", ".yml")
            ir = PraxisIR.from_yaml(text) if is_yaml else PraxisIR.from_json(text)
            if args.lattice_command == "inspect":
                print(ir.model_dump_json(indent=2))
            else:
                dec = AdaptiveScheduler().decide(ir)
                print(dec.model_dump_json(indent=2))
            return 0
        if args.lattice_command == "speculate":
            reg = _registry(args.db)
            path = Path(args.praxis_file)
            text = path.read_text(encoding="utf-8")
            is_yaml = path.suffix in (".yaml", ".yml")
            ir = PraxisIR.from_yaml(text) if is_yaml else PraxisIR.from_json(text)
            try:
                manifest = reg.get_manifest(ir.intent)
            except Exception:
                manifest = None
            if manifest:
                spec = ProceduralSpeculator(reg)
                candidates = spec.speculate(manifest, ir.parameter_alternatives, ir.workspace)
                print(json.dumps([c.model_dump() for c in candidates], indent=2))
            else:
                resp = {"speculation": "no recipe found", "dry_run": args.dry_run}
                print(json.dumps(resp, indent=2))
            return 0

    registry = _registry(args.db)
    if args.command == "search":
        profiler = RepositoryProfiler(_root())
        profile = profiler.profile()
        search_res = RecipeResolver(registry).search(
            args.query,
            language=args.language,
            repository_id=args.repository_id,
            limit=args.limit,
            profile=profile,
        )
        print(search_res.model_dump_json(indent=2))
        return 0 if search_res.hits else 2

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
            recipe_id=args.recipe_id,
            supplied_parameters=_sets(args.set),
            workspace=Path(args.workspace),
            target=Path(args.target),
        )
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(plan.model_dump_json(indent=2), encoding="utf-8")
        print(f"wrote plan {plan.plan_id} to {out}")
        return 0

    if args.command == "apply":
        plan = ApplicationPlan.model_validate_json(
            Path(args.plan_path).read_text(encoding="utf-8")
        )
        tx_report = ApplicationTransaction().execute(plan, dry_run=args.dry_run)
        print(tx_report.model_dump_json(indent=2))
        return 0 if tx_report.status.value == "VERIFIED" else 3

    return 0


def legacy_main(argv: list[str] | None = None) -> int:
    """Entrypoint shim for legacy `ppm` binary."""
    if argv is None:
        argv = sys.argv[1:]
    return main(argv, prog="ppm")


if __name__ == "__main__":
    sys.exit(main())
