from __future__ import annotations

import ast

from ..errors import SymbolConflictError
from .editor import EditResult


def _top_level_symbols(source: str) -> dict[str, ast.AST]:
    tree = ast.parse(source or "")
    symbols: dict[str, ast.AST] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            symbols[node.name] = node
    return symbols


def _normalized(node: ast.AST) -> str:
    return ast.dump(node, include_attributes=False)


def _existing_imports(source: str) -> set[str]:
    tree = ast.parse(source or "")
    imports: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            segment = ast.get_source_segment(source, node)
            if segment:
                imports.add(segment.strip())
            else:
                imports.add(ast.unparse(node).strip())
    return imports


class PythonAstEditor:
    """Bounded top-level insertion using AST checks and source-preserving append.

    Existing source is never regenerated. New imports and the rendered payload are
    appended in deterministic blocks. A future CST adapter can implement the same
    protocol for more sophisticated placement.
    """

    def insert_module_members(
        self,
        original: str,
        snippet: str,
        required_imports: tuple[str, ...],
    ) -> EditResult:
        original_symbols = _top_level_symbols(original)
        snippet_symbols = _top_level_symbols(snippet)
        if not snippet_symbols:
            raise SymbolConflictError(
                "rendered payload contains no top-level function or class"
            )
        for name, node in snippet_symbols.items():
            existing = original_symbols.get(name)
            if existing is not None:
                if _normalized(existing) == _normalized(node):
                    return EditResult(
                        source=original, changed=False, symbols=tuple(snippet_symbols)
                    )
                raise SymbolConflictError(
                    f"symbol already exists with different implementation: {name}"
                )

        existing_imports = _existing_imports(original)
        new_imports = [
            line.strip()
            for line in required_imports
            if line.strip() and line.strip() not in existing_imports
        ]
        for line in new_imports:
            parsed_stmt = ast.parse(line).body
            if (
                len(parsed_stmt) != 1
                or not isinstance(parsed_stmt[0], (ast.Import, ast.ImportFrom))
            ):
                raise SymbolConflictError(f"required import is not an import statement: {line}")

        blocks: list[str] = []
        normalized_original = original.rstrip()
        if normalized_original:
            blocks.append(normalized_original)
        if new_imports:
            blocks.append("\n".join(new_imports))
        blocks.append(snippet.rstrip())
        updated = "\n\n".join(blocks) + "\n"
        ast.parse(updated)
        return EditResult(source=updated, changed=True, symbols=tuple(snippet_symbols))
