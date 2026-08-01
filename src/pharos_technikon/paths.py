from __future__ import annotations

from pathlib import Path

from .errors import WorkspaceBoundaryError


def resolve_inside(workspace: Path, candidate: Path | str) -> Path:
    root = workspace.expanduser().resolve(strict=False)
    path = Path(candidate).expanduser()
    if not path.is_absolute():
        path = root / path
    resolved = path.resolve(strict=False)
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise WorkspaceBoundaryError(f"path escapes workspace: {candidate}") from exc
    return resolved
