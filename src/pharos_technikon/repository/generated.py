from __future__ import annotations

import fnmatch
from collections.abc import Sequence
from pathlib import Path

DEFAULT_GENERATED_PATTERNS: tuple[str, ...] = (
    "**/*_pb2.py",
    "**/*_pb2_grpc.py",
)


class GeneratedFileDetector:
    def __init__(
        self,
        custom_patterns: Sequence[str] = (),
        *,
        use_default_patterns: bool = True,
    ) -> None:
        patterns: list[str] = []
        if use_default_patterns:
            patterns.extend(DEFAULT_GENERATED_PATTERNS)
        patterns.extend(custom_patterns)
        self.patterns: tuple[str, ...] = tuple(dict.fromkeys(patterns))

    def is_generated(self, path: str | Path) -> bool:
        rel_str = Path(path).as_posix()
        for pattern in self.patterns:
            if fnmatch.fnmatch(rel_str, pattern):
                return True
            if fnmatch.fnmatch(Path(rel_str).name, pattern):
                return True
        return False
