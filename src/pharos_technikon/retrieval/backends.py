from __future__ import annotations

from typing import Protocol


class EmbeddingBackend(Protocol):
    def embed_query(self, text: str) -> list[float]: ...

    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...

    def health(self) -> dict[str, object]: ...


class NoEmbeddingBackend:
    def health(self) -> dict[str, object]:
        return {"enabled": False, "backend": "none"}
