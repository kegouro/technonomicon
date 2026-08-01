from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from pharos_procedural_memory.aporia import AporiaService as LegacyAporiaService
from pharos_technikon.aporia import AporiaService as CanonicalAporiaService
from pharos_technikon.cli import main as technikon_cli_main


def test_fusion_aporia_class_identity() -> None:
    assert CanonicalAporiaService is LegacyAporiaService


def test_fusion_immutable_contracts_checksums() -> None:
    root = Path(__file__).resolve().parents[2]
    immutable_json = root / "contracts" / "immutable_contracts.json"
    immutable_sha = root / "contracts" / "immutable_contracts.sha256"
    assert immutable_json.is_file()
    assert immutable_sha.is_file()

    actual_hash = hashlib.sha256(immutable_json.read_bytes()).hexdigest()
    expected_line = immutable_sha.read_text(encoding="utf-8").strip()
    expected_hash = expected_line.split()[0]
    assert actual_hash == expected_hash

    aporia_json = root / "contracts" / "aporia_contracts_v1.json"
    aporia_sha = root / "contracts" / "aporia_contracts_v1.sha256"
    assert aporia_json.is_file()
    assert aporia_sha.is_file()

    actual_aporia_hash = hashlib.sha256(aporia_json.read_bytes()).hexdigest()
    expected_aporia_hash = aporia_sha.read_text(encoding="utf-8").strip().split()[0]
    assert actual_aporia_hash == expected_aporia_hash


def test_fusion_cli_aporia_capture_and_rebuild(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cmd_args = [
        "technikon",
        "aporia",
        "capture",
        "--workspace",
        str(tmp_path),
        "--",
        "python3",
        "-c",
        "print('hello aporia')",
    ]
    monkeypatch.setattr("sys.argv", cmd_args)
    exit_code = technikon_cli_main(cmd_args[1:])
    assert exit_code == 0

    exit_rebuild = technikon_cli_main(["aporia", "rebuild"])
    assert exit_rebuild == 0


def test_fusion_cli_lattice_decide(tmp_path: Path) -> None:
    praxis_file = tmp_path / "praxis.yaml"
    praxis_file.write_text(
        """
task_id: task-001
intent: add_safe_normalization
workspace: .
budget: B1
""",
        encoding="utf-8",
    )
    exit_code = technikon_cli_main(["lattice", "decide", str(praxis_file)])
    assert exit_code == 0
