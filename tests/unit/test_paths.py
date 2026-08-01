from pathlib import Path

import pytest

from pharos_technikon.errors import WorkspaceBoundaryError
from pharos_technikon.paths import resolve_inside


def test_path_inside_workspace(tmp_path: Path) -> None:
    assert resolve_inside(tmp_path, "src/example.py") == tmp_path / "src/example.py"


def test_path_escape_rejected(tmp_path: Path) -> None:
    with pytest.raises(WorkspaceBoundaryError):
        resolve_inside(tmp_path, "../escape.py")
