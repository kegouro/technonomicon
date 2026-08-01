from __future__ import annotations

import json
from pathlib import Path

from pharos_technikon.cli import legacy_main, main


def test_technonomicon_doctor(capsys, monkeypatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    status = main(["doctor"], prog="technonomicon")
    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert status == 0
    assert payload["project"] == "Technonomicon"
    assert payload["version"] == "0.1.0a5"
    assert payload["invoked_as"] == "technonomicon"
    assert payload["model_required"] is False
    assert payload["default_registry"].endswith(".technikon/registry.sqlite")


def test_technikon_doctor_reports_canonical_identity(capsys, monkeypatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    status = main(["doctor"], prog="technikon")
    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert status == 0
    assert payload["project"] == "Technonomicon"
    assert payload["version"] == "0.1.0a5"
    assert payload["invoked_as"] == "technikon"


def test_legacy_cli_remains_a_compatibility_surface(capsys, monkeypatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    status = legacy_main(["doctor"])
    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert status == 0
    assert payload["project"] == "Technonomicon"
    assert payload["version"] == "0.1.0a5"
    assert payload["invoked_as"] == "ppm"


def test_legacy_registry_is_read_when_primary_does_not_exist(
    capsys, monkeypatch, tmp_path: Path
) -> None:
    legacy_db = tmp_path / ".ppm" / "registry.sqlite"
    legacy_db.parent.mkdir()
    legacy_db.touch()
    monkeypatch.chdir(tmp_path)

    status = legacy_main(["doctor"])
    payload = json.loads(capsys.readouterr().out)

    assert status == 0
    assert payload["default_registry"] == str(legacy_db)
