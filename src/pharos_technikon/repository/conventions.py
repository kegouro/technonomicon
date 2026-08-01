from __future__ import annotations

import ast
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

from .models import ImportConventions


def detect_import_conventions(root: Path, python_files: Sequence[Path]) -> ImportConventions:
    future_annotations_count = 0
    total_parsed_files = 0
    alias_counts: dict[str, Counter[str]] = {}
    relative_imports_count = 0
    absolute_imports_count = 0

    for file_path in python_files:
        try:
            content = file_path.read_text(encoding="utf-8")
            tree = ast.parse(content, filename=str(file_path))
        except (SyntaxError, UnicodeDecodeError, OSError):
            continue

        total_parsed_files += 1

        for node in ast.walk(tree):
            if (
                isinstance(node, ast.ImportFrom)
                and node.module == "__future__"
                and any(alias.name == "annotations" for alias in node.names)
            ):
                future_annotations_count += 1

            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.asname:
                        mod = alias.name
                        as_name = alias.asname
                        alias_counts.setdefault(mod, Counter())[as_name] += 1
                        absolute_imports_count += 1
                    else:
                        absolute_imports_count += 1

            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    relative_imports_count += 1
                elif node.module:
                    absolute_imports_count += 1
                    for alias in node.names:
                        if alias.asname:
                            full_name = f"{node.module}.{alias.name}"
                            alias_counts.setdefault(full_name, Counter())[alias.asname] += 1

    future_annotations = (
        (future_annotations_count > 0 and future_annotations_count >= total_parsed_files / 2)
        if total_parsed_files > 0
        else False
    )

    observed_aliases: dict[str, str] = {}
    for mod, counts in alias_counts.items():
        if counts:
            most_common = counts.most_common(1)[0][0]
            observed_aliases[mod] = most_common

    prefer_relative = relative_imports_count > absolute_imports_count

    return ImportConventions(
        future_annotations=future_annotations,
        observed_aliases=observed_aliases,
        prefer_relative=prefer_relative,
        import_group_order=(),
    )
