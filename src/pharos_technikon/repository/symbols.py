from __future__ import annotations

import ast
from collections.abc import Sequence
from pathlib import Path

from .models import SymbolLocation


class SymbolIndex:
    def __init__(self, symbols: Sequence[SymbolLocation] = ()) -> None:
        self.symbols: tuple[SymbolLocation, ...] = tuple(
            sorted(symbols, key=lambda s: (s.relative_path, s.line, s.name))
        )
        self._by_name: dict[str, list[SymbolLocation]] = {}
        for s in self.symbols:
            self._by_name.setdefault(s.name, []).append(s)

    @classmethod
    def build_from_files(
        cls, root: Path, python_files: Sequence[Path]
    ) -> tuple[SymbolIndex, tuple[str, ...]]:
        symbols: list[SymbolLocation] = []
        warnings: list[str] = []

        for file_path in python_files:
            try:
                rel_path = file_path.resolve().relative_to(root.resolve()).as_posix()
            except ValueError:
                rel_path = file_path.as_posix()

            try:
                content = file_path.read_text(encoding="utf-8")
                tree = ast.parse(content, filename=str(file_path))
            except SyntaxError as exc:
                warnings.append(f"Syntax error in {rel_path}: {exc.msg} (line {exc.lineno})")
                continue
            except (UnicodeDecodeError, OSError) as exc:
                warnings.append(f"Failed to read file {rel_path}: {exc}")
                continue

            module_prefix = rel_path.removesuffix(".py").replace("/", ".")
            if module_prefix.endswith(".__init__"):
                module_prefix = module_prefix.removesuffix(".__init__")

            for node in tree.body:
                if isinstance(node, ast.FunctionDef):
                    name = node.name
                    sig = cls._summarize_function_sig(node)
                    symbols.append(
                        SymbolLocation(
                            qualified_name=f"{module_prefix}.{name}",
                            name=name,
                            kind="function",
                            relative_path=rel_path,
                            line=node.lineno,
                            is_public=not name.startswith("_"),
                            signature_summary=sig,
                        )
                    )
                elif isinstance(node, ast.AsyncFunctionDef):
                    name = node.name
                    sig = cls._summarize_function_sig(node)
                    symbols.append(
                        SymbolLocation(
                            qualified_name=f"{module_prefix}.{name}",
                            name=name,
                            kind="async_function",
                            relative_path=rel_path,
                            line=node.lineno,
                            is_public=not name.startswith("_"),
                            signature_summary=sig,
                        )
                    )
                elif isinstance(node, ast.ClassDef):
                    name = node.name
                    symbols.append(
                        SymbolLocation(
                            qualified_name=f"{module_prefix}.{name}",
                            name=name,
                            kind="class",
                            relative_path=rel_path,
                            line=node.lineno,
                            is_public=not name.startswith("_"),
                            signature_summary=f"class {name}",
                        )
                    )
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            name = target.id
                            if not name.startswith("_"):
                                symbols.append(
                                    SymbolLocation(
                                        qualified_name=f"{module_prefix}.{name}",
                                        name=name,
                                        kind="variable",
                                        relative_path=rel_path,
                                        line=node.lineno,
                                        is_public=True,
                                        signature_summary=None,
                                    )
                                )
                elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                    name = node.target.id
                    if not name.startswith("_"):
                        symbols.append(
                            SymbolLocation(
                                qualified_name=f"{module_prefix}.{name}",
                                name=name,
                                kind="variable",
                                relative_path=rel_path,
                                line=node.lineno,
                                is_public=True,
                                signature_summary=None,
                            )
                        )

        return cls(symbols), tuple(warnings)

    @staticmethod
    def _summarize_function_sig(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
        args_parts: list[str] = [arg.arg for arg in node.args.args]
        prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
        return f"{prefix} {node.name}({', '.join(args_parts)})"

    def find_exact(self, name: str) -> list[SymbolLocation]:
        return list(self._by_name.get(name, []))

    def detect_collision(
        self, expected_symbols: Sequence[str], path: str | Path | None = None
    ) -> list[SymbolLocation]:
        collisions: list[SymbolLocation] = []
        target_path_str = Path(path).as_posix() if path else None
        for sym_name in expected_symbols:
            matches = self.find_exact(sym_name)
            for m in matches:
                if target_path_str is None or m.relative_path == target_path_str:
                    collisions.append(m)
        return collisions

    def detect_duplicate_helpers(self, name: str) -> list[SymbolLocation]:
        return self.find_exact(name)
