from __future__ import annotations

import configparser
import contextlib
import re
import tomllib
from pathlib import Path

from .models import DependencySpec


def _parse_req_string(
    req_str: str, source_file: str, kind: str = "runtime", group: str | None = None
) -> DependencySpec | None:
    req_str = req_str.strip()
    if not req_str or req_str.startswith("#") or req_str.startswith("-"):
        return None

    pattern = r"^([a-zA-Z0-9_\-\.]+)(.*)$"
    match = re.match(pattern, req_str)
    if not match:
        return None

    name = match.group(1).strip()
    constraint = match.group(2).strip() or None
    return DependencySpec(
        name=name,
        constraint=constraint,
        kind=kind,  # type: ignore[arg-type]
        group=group,
        source_file=source_file,
    )


def extract_dependencies(
    root: Path,
) -> tuple[tuple[DependencySpec, ...], dict[str, tuple[str, ...]], tuple[str, ...]]:
    specs: list[DependencySpec] = []
    optional_groups: dict[str, list[str]] = {}
    dependency_files: list[str] = []

    # 1. pyproject.toml
    pyproject_path = root / "pyproject.toml"
    if pyproject_path.is_file():
        dependency_files.append("pyproject.toml")
        try:
            data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
            proj = data.get("project", {})

            # Standard PEP 621 dependencies
            for dep in proj.get("dependencies", []):
                spec = _parse_req_string(str(dep), "pyproject.toml", kind="runtime")
                if spec:
                    specs.append(spec)

            # Standard PEP 621 optional-dependencies
            opt_deps = proj.get("optional-dependencies", {})
            if isinstance(opt_deps, dict):
                for grp, dep_list in opt_deps.items():
                    group_names: list[str] = []
                    for dep in dep_list:
                        is_dev = grp in ("dev", "development", "test", "testing")
                        k_name = "dev" if is_dev else "optional"
                        spec = _parse_req_string(str(dep), "pyproject.toml", kind=k_name, group=grp)
                        if spec:
                            specs.append(spec)
                            group_names.append(spec.name)
                    optional_groups[grp] = group_names

            # Poetry dependencies
            poetry_deps = data.get("tool", {}).get("poetry", {}).get("dependencies", {})
            if isinstance(poetry_deps, dict):
                for name, ver in poetry_deps.items():
                    if name.lower() != "python":
                        c_str = str(ver) if isinstance(ver, (str, dict)) else None
                        specs.append(
                            DependencySpec(
                                name=name,
                                constraint=c_str,
                                kind="runtime",
                                source_file="pyproject.toml",
                            )
                        )

        except Exception:
            pass

    # 2. setup.cfg
    setup_cfg_path = root / "setup.cfg"
    if setup_cfg_path.is_file():
        dependency_files.append("setup.cfg")
        config = configparser.ConfigParser()
        with contextlib.suppress(Exception):
            config.read(setup_cfg_path, encoding="utf-8")
            if config.has_section("options"):
                install_reqs = config.get("options", "install_requires", fallback="")
                for line in install_reqs.splitlines():
                    spec = _parse_req_string(line, "setup.cfg", kind="runtime")
                    if spec:
                        specs.append(spec)

            if config.has_section("options.extras_require"):
                for grp in config.options("options.extras_require"):
                    req_lines = config.get("options.extras_require", grp, fallback="")
                    grp_names: list[str] = []
                    for line in req_lines.splitlines():
                        kind = "dev" if grp in ("dev", "test") else "optional"
                        spec = _parse_req_string(line, "setup.cfg", kind=kind, group=grp)
                        if spec:
                            specs.append(spec)
                            grp_names.append(spec.name)
                    optional_groups[grp] = grp_names

    # 3. requirements*.txt
    for req_file in sorted(root.glob("requirements*.txt")):
        rel_name = req_file.name
        if rel_name not in dependency_files:
            dependency_files.append(rel_name)
        kind = "dev" if "dev" in rel_name or "test" in rel_name else "runtime"
        with contextlib.suppress(Exception):
            for line in req_file.read_text(encoding="utf-8").splitlines():
                spec = _parse_req_string(line, rel_name, kind=kind)
                if spec:
                    specs.append(spec)

    # 4. Track lockfiles
    for lockfile in ("uv.lock", "poetry.lock", "pdm.lock", "Pipfile.lock", "Pipfile"):
        if (root / lockfile).is_file() and lockfile not in dependency_files:
            dependency_files.append(lockfile)

    sorted_specs = tuple(sorted(specs, key=lambda s: (s.name, s.source_file)))
    frozen_optional = {grp: tuple(sorted(names)) for grp, names in optional_groups.items()}
    return sorted_specs, frozen_optional, tuple(dependency_files)
