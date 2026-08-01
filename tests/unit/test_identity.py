from __future__ import annotations

import hashlib
import json
import tomllib
from pathlib import Path

import yaml

import pharos_procedural_memory as legacy
import pharos_technikon as technikon
from pharos_procedural_memory.application.planner import ApplicationPlanner as LegacyPlanner
from pharos_technikon.application.planner import ApplicationPlanner
from pharos_technikon.cli import build_parser

ROOT = Path(__file__).resolve().parents[2]
EXPECTED_CONTRACT_HASH = "8d015db9bf6e6c375b6ac4d761c8e78b47aa423ab8a2a45be016fc4a481dbed9"


def test_canonical_identity_and_version() -> None:
    assert technikon.__version__ == "0.1.0a2"
    assert legacy.__version__ == technikon.__version__
    assert legacy.ApplicationPlan is technikon.ApplicationPlan
    assert LegacyPlanner is ApplicationPlanner


def test_cli_program_names_are_explicit() -> None:
    assert build_parser(prog="technikon").prog == "technikon"
    assert build_parser(prog="ppm").prog == "ppm"


def test_immutable_contract_file_was_not_rewritten() -> None:
    contract_path = ROOT / "contracts" / "immutable_contracts.json"
    digest = hashlib.sha256(contract_path.read_bytes()).hexdigest()
    assert digest == EXPECTED_CONTRACT_HASH


def test_identity_binding_points_to_immutable_contract_hash() -> None:
    binding = json.loads((ROOT / "contracts" / "identity_binding.json").read_text())
    assert binding["canonical_project"] == "Pharos Technikon"
    assert binding["canonical_python_package"] == "pharos_technikon"
    assert binding["canonical_cli"] == "technikon"
    assert binding["immutable_contract_sha256"] == EXPECTED_CONTRACT_HASH
    assert binding["semantic_contract_change"] is False


def test_release_metadata_is_synchronized() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text())
    version = (ROOT / "VERSION").read_text().strip()

    assert project["name"] == "pharos-technikon"
    assert project["version"] == technikon.__version__ == version
    assert citation["title"] == "Pharos Technikon"
    assert citation["version"] == version
