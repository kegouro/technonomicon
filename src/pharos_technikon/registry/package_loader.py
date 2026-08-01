from __future__ import annotations

import json
from pathlib import Path

import yaml
from pydantic import ValidationError

from ..errors import ManifestError
from ..hashing import canonical_json_hash, sha256_file
from ..models import CompiledRecipe, RecipeManifest


def load_recipe_package(package_path: Path) -> CompiledRecipe:
    manifest_path = package_path / "manifest.yaml"
    if not manifest_path.is_file():
        raise ManifestError(f"missing manifest.yaml in {package_path}")

    try:
        raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ManifestError(f"invalid YAML: {manifest_path}") from exc
    if not isinstance(raw, dict):
        raise ManifestError(f"manifest root must be a mapping: {manifest_path}")

    try:
        manifest = RecipeManifest.model_validate(raw)
    except ValidationError as exc:
        raise ManifestError(f"invalid manifest {manifest_path}: {exc}") from exc

    payload_path = (package_path / manifest.payload_path).resolve()
    package_root = package_path.resolve()
    try:
        payload_path.relative_to(package_root)
    except ValueError as exc:
        raise ManifestError("payload_path escapes recipe package") from exc
    if not payload_path.is_file():
        raise ManifestError(f"missing payload: {payload_path}")

    payload_hash = sha256_file(payload_path)
    manifest_for_hash = manifest.model_dump(mode="json")
    manifest_for_hash["payload_sha256"] = payload_hash
    manifest_for_hash["manifest_sha256"] = "AUTO"
    manifest_hash = canonical_json_hash(manifest_for_hash)

    if manifest.payload_sha256 not in {"AUTO", payload_hash}:
        raise ManifestError(f"payload hash mismatch for {manifest.id}@{manifest.version}")
    if manifest.manifest_sha256 not in {"AUTO", manifest_hash}:
        raise ManifestError(f"manifest hash mismatch for {manifest.id}@{manifest.version}")

    registry_content = "\n".join(
        [
            manifest.id,
            manifest.title,
            manifest.purpose,
            manifest.description,
            " ".join(manifest.aliases),
            " ".join(manifest.intents),
            " ".join(manifest.keywords),
            " ".join(manifest.domain),
            " ".join(
                parameter.name + " " + parameter.description
                for parameter in manifest.parameters
            ),
        ]
    )
    # Force serialization now so compiled data is known to be JSON-safe.
    json.dumps(manifest.model_dump(mode="json"), ensure_ascii=False)
    return CompiledRecipe(
        manifest=manifest,
        package_path=str(package_root),
        payload_sha256=payload_hash,
        manifest_sha256=manifest_hash,
        registry_content=registry_content,
    )
