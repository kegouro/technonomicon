from __future__ import annotations

import hashlib
import re
from enum import Enum
from pathlib import Path
from typing import Any

from ..models import FrozenModel


class LanguageCertainty(str, Enum):  # noqa: UP042
    EXPLICIT = "EXPLICIT"
    EXACT = "EXACT"
    STRONG = "STRONG"
    WEAK = "WEAK"
    AMBIGUOUS = "AMBIGUOUS"
    UNKNOWN = "UNKNOWN"


class LanguageEvidence(FrozenModel):
    source: str
    value: str
    relative_path: str | None = None
    weight: int


class LanguageInventoryEntry(FrozenModel):
    language: str
    dialects: tuple[str, ...] = ()
    runtimes: tuple[str, ...] = ()
    ecosystems: tuple[str, ...] = ()
    toolchains: tuple[str, ...] = ()
    file_count: int
    source_bytes: int
    representative_paths: tuple[str, ...]
    evidence: tuple[LanguageEvidence, ...]


class LanguageInventory(FrozenModel):
    entries: tuple[LanguageInventoryEntry, ...] = ()
    dominant_language: str | None = None
    inventory_sha256: str = ""


class TaskLanguageResolution(FrozenModel):
    selected_languages: tuple[str, ...] = ()
    selected_dialects: tuple[str, ...] = ()
    runtimes: tuple[str, ...] = ()
    ecosystems: tuple[str, ...] = ()
    toolchains: tuple[str, ...] = ()
    certainty: LanguageCertainty = LanguageCertainty.UNKNOWN
    evidence: tuple[LanguageEvidence, ...] = ()
    warnings: tuple[str, ...] = ()


# File extension to language mapping
EXTENSION_MAP: dict[str, tuple[str, tuple[str, ...]]] = {
    ".py": ("Python", ()),
    ".pyi": ("Python", ("TypeHint",)),
    ".ts": ("TypeScript", ()),
    ".tsx": ("TypeScript", ("TSX",)),
    ".js": ("JavaScript", ()),
    ".jsx": ("JavaScript", ("JSX",)),
    ".mjs": ("JavaScript", ("ESM",)),
    ".cjs": ("JavaScript", ("CommonJS",)),
    ".rs": ("Rust", ()),
    ".c": ("C", ()),
    ".h": ("C", ()),
    ".cpp": ("C++", ()),
    ".hpp": ("C++", ()),
    ".cc": ("C++", ()),
    ".cxx": ("C++", ()),
    ".sh": ("POSIX sh", ()),  # May be upgraded to Bash via shebang/parser
    ".bash": ("Bash", ()),
    ".json": ("JSON", ()),
    ".yaml": ("YAML", ()),
    ".yml": ("YAML", ()),
    ".toml": ("TOML", ()),
    ".md": ("Markdown", ()),
}


class LanguageDetector:
    """Deterministic language detection and inventory profiling."""

    def __init__(self, root_path: Path | str) -> None:
        self.root = Path(root_path).expanduser().resolve()

    def build_inventory(self) -> LanguageInventory:
        if not self.root.exists() or not self.root.is_dir():
            return LanguageInventory(entries=(), dominant_language=None, inventory_sha256="0" * 64)

        lang_stats: dict[str, dict[str, Any]] = {}
        EXCLUDED_PARTS = ("node_modules", "target", "build", "dist", ".venv", "__pycache__")
        for file_path in self.root.rglob("*"):
            if file_path.is_file() and not any(
                p.startswith(".") or p in EXCLUDED_PARTS
                for p in file_path.relative_to(self.root).parts
            ):
                rel_str = str(file_path.relative_to(self.root))
                size = file_path.stat().st_size
                ext = file_path.suffix.lower()

                # Check manifest files first for ecosystem & language indicators
                if rel_str in ("pyproject.toml", "setup.py", "requirements.txt"):
                    self._add_stat(
                        lang_stats,
                        "Python",
                        size=0,
                        file_path=rel_str,
                        evidence=LanguageEvidence(
                            source="manifest", value=rel_str, relative_path=rel_str, weight=10
                        ),
                        ecosystems=("pip", "pypi"),
                        runtimes=("CPython",),
                        toolchains=("pytest", "ruff", "mypy"),
                    )
                elif rel_str == "package.json":
                    # Check for module type
                    module_type = "CommonJS"
                    try:
                        content = file_path.read_text(encoding="utf-8")
                        if '"type": "module"' in content or "'type': 'module'" in content:
                            module_type = "ESM"
                    except Exception:
                        pass
                    self._add_stat(
                        lang_stats,
                        "JavaScript",
                        size=0,
                        file_path=rel_str,
                        evidence=LanguageEvidence(
                            source="manifest", value=rel_str, relative_path=rel_str, weight=10
                        ),
                        dialects=(module_type,),
                        ecosystems=("npm",),
                        runtimes=("Node.js",),
                        toolchains=("npm", "tsc"),
                    )
                elif rel_str == "Cargo.toml":
                    self._add_stat(
                        lang_stats,
                        "Rust",
                        size=0,
                        file_path=rel_str,
                        evidence=LanguageEvidence(
                            source="manifest", value=rel_str, relative_path=rel_str, weight=10
                        ),
                        ecosystems=("cargo", "crates.io"),
                        runtimes=("rustc",),
                        toolchains=("cargo", "rustc"),
                    )

                # Process extension & shebang
                lang_info = EXTENSION_MAP.get(ext)
                lang_name = lang_info[0] if lang_info else None
                dialects = lang_info[1] if lang_info else ()

                if not lang_name:
                    # Check shebang for extensionless scripts
                    shebang_lang, shebang_dialects = self._check_shebang(file_path)
                    if shebang_lang:
                        lang_name = shebang_lang
                        dialects = shebang_dialects

                if lang_name == "POSIX sh":
                    # Refine bash vs posix sh
                    is_bash, bash_dialects = self._check_bash(file_path)
                    if is_bash:
                        lang_name = "Bash"
                        dialects = bash_dialects

                if lang_name:
                    self._add_stat(
                        lang_stats,
                        lang_name,
                        size=size,
                        file_path=rel_str,
                        evidence=LanguageEvidence(
                            source="extension" if ext else "shebang",
                            value=ext or rel_str,
                            relative_path=rel_str,
                            weight=5,
                        ),
                        dialects=dialects,
                    )

        entries_list: list[LanguageInventoryEntry] = []
        dominant_lang: str | None = None

        for lang, stats in sorted(lang_stats.items()):
            rep_paths = tuple(sorted(stats["paths"]))[:5]
            ev_tuple = tuple(stats["evidence"])
            entry = LanguageInventoryEntry(
                language=lang,
                dialects=tuple(sorted(set(stats["dialects"]))),
                runtimes=tuple(sorted(set(stats["runtimes"]))),
                ecosystems=tuple(sorted(set(stats["ecosystems"]))),
                toolchains=tuple(sorted(set(stats["toolchains"]))),
                file_count=stats["file_count"],
                source_bytes=stats["source_bytes"],
                representative_paths=rep_paths,
                evidence=ev_tuple,
            )
            entries_list.append(entry)

        CONFIG_MARKUP_LANGUAGES = {"TOML", "YAML", "JSON", "Markdown"}
        code_entries = [e for e in entries_list if e.language not in CONFIG_MARKUP_LANGUAGES]
        candidate_entries = code_entries if code_entries else entries_list

        if candidate_entries:
            dominant_lang = max(
                candidate_entries, key=lambda e: (e.source_bytes, e.file_count)
            ).language

        inv_tuple = tuple(entries_list)
        raw_sha = f"{dominant_lang}|" + ";".join(
            f"{e.language}:{e.file_count}:{e.source_bytes}" for e in inv_tuple
        )
        inv_sha = hashlib.sha256(raw_sha.encode("utf-8")).hexdigest()

        return LanguageInventory(
            entries=inv_tuple,
            dominant_language=dominant_lang,
            inventory_sha256=inv_sha,
        )

    def resolve_task_language(
        self,
        target_path: Path | str | None = None,
        explicit_language: str | None = None,
        inventory: LanguageInventory | None = None,
    ) -> TaskLanguageResolution:
        inv = inventory or self.build_inventory()
        evidence_list: list[LanguageEvidence] = []
        warnings: list[str] = []

        # Precedence 1: Explicit task language
        if explicit_language:
            ev = LanguageEvidence(source="explicit_task", value=explicit_language, weight=100)
            evidence_list.append(ev)
            return TaskLanguageResolution(
                selected_languages=(explicit_language,),
                certainty=LanguageCertainty.EXPLICIT,
                evidence=tuple(evidence_list),
            )

        if target_path:
            t_path = Path(target_path)
            target_rel = str(t_path)
            ext = t_path.suffix.lower()

            # Precedence 2: Target file extension
            if ext in EXTENSION_MAP:
                lang, dialects = EXTENSION_MAP[ext]
                if lang == "POSIX sh" and t_path.exists():
                    is_bash, b_dialects = self._check_bash(t_path)
                    if is_bash:
                        lang = "Bash"
                        dialects = b_dialects
                ev = LanguageEvidence(
                    source="target_extension", value=ext, relative_path=target_rel, weight=80
                )
                evidence_list.append(ev)
                return TaskLanguageResolution(
                    selected_languages=(lang,),
                    selected_dialects=dialects,
                    certainty=LanguageCertainty.EXACT,
                    evidence=tuple(evidence_list),
                )

            # Precedence 3 & 4: Target file shebang (for extensionless target files)
            if t_path.exists() and t_path.is_file():
                shebang_lang, shebang_dialects = self._check_shebang(t_path)
                if shebang_lang:
                    ev = LanguageEvidence(
                        source="target_shebang",
                        value=shebang_lang,
                        relative_path=target_rel,
                        weight=75,
                    )
                    evidence_list.append(ev)
                    return TaskLanguageResolution(
                        selected_languages=(shebang_lang,),
                        selected_dialects=shebang_dialects,
                        certainty=LanguageCertainty.STRONG,
                        evidence=tuple(evidence_list),
                    )

            # Target path specified but language unrecognized from file extension or shebang
            warnings.append(f"Target path '{target_rel}' extension/shebang not recognized.")

        # Precedence 5 & 6 & 7: Repository manifests and dominant language
        if inv.dominant_language:
            dom_entry = next((e for e in inv.entries if e.language == inv.dominant_language), None)
            if dom_entry and dom_entry.file_count > 0:
                ev = LanguageEvidence(
                    source="dominant_repository_language",
                    value=inv.dominant_language,
                    weight=30,
                )
                evidence_list.append(ev)
                return TaskLanguageResolution(
                    selected_languages=(inv.dominant_language,),
                    selected_dialects=dom_entry.dialects,
                    runtimes=dom_entry.runtimes,
                    ecosystems=dom_entry.ecosystems,
                    toolchains=dom_entry.toolchains,
                    certainty=LanguageCertainty.WEAK if target_path else LanguageCertainty.STRONG,
                    evidence=tuple(evidence_list),
                    warnings=tuple(warnings),
                )

        # Precedence 8: UNKNOWN
        return TaskLanguageResolution(
            selected_languages=(),
            certainty=LanguageCertainty.UNKNOWN,
            evidence=tuple(evidence_list),
            warnings=tuple(warnings),
        )

    def _add_stat(
        self,
        stats: dict[str, dict[str, Any]],
        language: str,
        size: int,
        file_path: str,
        evidence: LanguageEvidence,
        dialects: tuple[str, ...] = (),
        runtimes: tuple[str, ...] = (),
        ecosystems: tuple[str, ...] = (),
        toolchains: tuple[str, ...] = (),
    ) -> None:
        if language not in stats:
            stats[language] = {
                "file_count": 0,
                "source_bytes": 0,
                "paths": set(),
                "evidence": [],
                "dialects": set(),
                "runtimes": set(),
                "ecosystems": set(),
                "toolchains": set(),
            }
        s = stats[language]
        s["file_count"] += 1
        s["source_bytes"] += size
        s["paths"].add(file_path)
        s["evidence"].append(evidence)
        s["dialects"].update(dialects)
        s["runtimes"].update(runtimes)
        s["ecosystems"].update(ecosystems)
        s["toolchains"].update(toolchains)

    def _check_shebang(self, path: Path) -> tuple[str | None, tuple[str, ...]]:
        try:
            with path.open("r", encoding="utf-8", errors="ignore") as f:
                first_line = f.readline()
                if first_line.startswith("#!"):
                    line = first_line.lower()
                    if "bash" in line:
                        return "Bash", ()
                    if "sh" in line:
                        return "POSIX sh", ()
                    if "python" in line:
                        return "Python", ()
                    if "node" in line:
                        return "JavaScript", ()
        except Exception:
            pass
        return None, ()

    def _check_bash(self, path: Path) -> tuple[bool, tuple[str, ...]]:
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
            if "#!/bin/bash" in content or "#!/usr/bin/env bash" in content:
                return True, ()
            if re.search(r"\b(function\s+\w+|\[\[\s+.*\s+\]\]|<<<)\b", content):
                return True, ("Bashism",)
        except Exception:
            pass
        return False, ()
