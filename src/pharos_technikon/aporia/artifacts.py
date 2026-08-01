from __future__ import annotations

import hashlib
from pathlib import Path

from .models import ArtifactRef
from .redaction import redact_text


class ArtifactStore:
    def __init__(self, base_dir: Path | str) -> None:
        self.base_dir = Path(base_dir).expanduser().resolve() / "artifacts"
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def store_text(
        self,
        content: str,
        *,
        media_type: str = "text/plain",
        redact: bool = True,
        max_bytes: int = 1_000_000,
    ) -> ArtifactRef:
        processed_content = redact_text(content) if redact else content
        content_bytes = processed_content.encode("utf-8")
        truncated = False

        if len(content_bytes) > max_bytes:
            content_bytes = content_bytes[:max_bytes]
            truncated = True

        sha256_hash = hashlib.sha256(content_bytes).hexdigest()
        prefix = sha256_hash[:2]
        target_dir = self.base_dir / "sha256" / prefix
        target_dir.mkdir(parents=True, exist_ok=True)
        target_file = target_dir / sha256_hash

        if not target_file.is_file():
            target_file.write_bytes(content_bytes)

        rel_path = target_file.relative_to(self.base_dir.parent).as_posix()

        return ArtifactRef(
            sha256=sha256_hash,
            media_type=media_type,
            encoding="utf-8",
            size_bytes=len(content_bytes),
            relative_storage_path=rel_path,
            redacted=redact,
            truncated=truncated,
        )

    def read_text(self, ref: ArtifactRef) -> str:
        artifact_path = self.base_dir.parent / ref.relative_storage_path
        if not artifact_path.is_file():
            raise FileNotFoundError(f"artifact not found: {artifact_path}")
        content_bytes = artifact_path.read_bytes()
        actual_hash = hashlib.sha256(content_bytes).hexdigest()
        if actual_hash != ref.sha256:
            raise ValueError(f"artifact hash mismatch: expected {ref.sha256}, got {actual_hash}")
        return content_bytes.decode("utf-8", errors="replace")
