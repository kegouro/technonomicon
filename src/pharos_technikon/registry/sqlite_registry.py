from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterable
from pathlib import Path

from ..errors import RecipeNotFoundError, RegistryError
from ..hashing import canonical_json_hash
from ..models import CompiledRecipe, RecipeCard, RecipeManifest, SearchHit

_SEMVER = re.compile(
    r"^(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)(?P<suffix>.*)$"
)


def _version_key(version: str) -> tuple[int, int, int, int, str]:
    match = _SEMVER.fullmatch(version)
    if not match:
        return (0, 0, 0, 0, version)
    suffix = match.group("suffix")
    # Stable releases sort after prereleases with the same numeric version.
    return (
        int(match.group("major")),
        int(match.group("minor")),
        int(match.group("patch")),
        1 if not suffix else 0,
        suffix,
    )

_SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS registry_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS recipes (
    recipe_id TEXT NOT NULL,
    version TEXT NOT NULL,
    status TEXT NOT NULL,
    language TEXT NOT NULL,
    package_path TEXT NOT NULL,
    payload_sha256 TEXT NOT NULL,
    manifest_sha256 TEXT NOT NULL,
    manifest_json TEXT NOT NULL,
    card_json TEXT NOT NULL,
    PRIMARY KEY (recipe_id, version)
);
CREATE TABLE IF NOT EXISTS aliases (
    alias TEXT NOT NULL COLLATE NOCASE,
    recipe_id TEXT NOT NULL,
    version TEXT NOT NULL,
    UNIQUE(alias, recipe_id, version),
    FOREIGN KEY(recipe_id, version) REFERENCES recipes(recipe_id, version) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS relationships (
    recipe_id TEXT NOT NULL,
    version TEXT NOT NULL,
    relation TEXT NOT NULL,
    target_recipe_id TEXT NOT NULL,
    constraint_text TEXT,
    FOREIGN KEY(recipe_id, version) REFERENCES recipes(recipe_id, version) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS recipe_languages (
    recipe_id TEXT NOT NULL, version TEXT NOT NULL, language TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS recipe_dialects (
    recipe_id TEXT NOT NULL, version TEXT NOT NULL, dialect TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS recipe_runtimes (
    recipe_id TEXT NOT NULL, version TEXT NOT NULL, runtime TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS recipe_ecosystems (
    recipe_id TEXT NOT NULL, version TEXT NOT NULL, ecosystem TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS recipe_toolchains (
    recipe_id TEXT NOT NULL, version TEXT NOT NULL, toolchain TEXT NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS recipe_search_fts USING fts5(
    recipe_id UNINDEXED,
    version UNINDEXED,
    content,
    tokenize='unicode61 remove_diacritics 2'
);
"""


class SQLiteRegistry:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            try:
                connection.executescript(_SCHEMA)
            except sqlite3.DatabaseError as exc:
                raise RegistryError(f"failed to initialize registry: {exc}") from exc

    def replace_all(self, recipes: Iterable[CompiledRecipe]) -> str:
        compiled = sorted(recipes, key=lambda item: (item.manifest.id, item.manifest.version))
        registry_hash = canonical_json_hash(
            [(item.manifest.id, item.manifest.version, item.manifest_sha256) for item in compiled]
        )
        with self.connect() as connection:
            connection.executescript(_SCHEMA)
            connection.execute("DELETE FROM aliases")
            connection.execute("DELETE FROM relationships")
            connection.execute("DELETE FROM recipe_languages")
            connection.execute("DELETE FROM recipe_dialects")
            connection.execute("DELETE FROM recipe_runtimes")
            connection.execute("DELETE FROM recipe_ecosystems")
            connection.execute("DELETE FROM recipe_toolchains")
            connection.execute("DELETE FROM recipe_search_fts")
            connection.execute("DELETE FROM recipes")
            for item in compiled:
                manifest = item.manifest
                card = RecipeCard(
                    recipe_id=manifest.id,
                    version=manifest.version,
                    title=manifest.title,
                    purpose=manifest.purpose,
                    aliases=manifest.aliases,
                    intents=manifest.intents,
                    language=manifest.language,
                    domain=manifest.domain,
                    parameter_names=tuple(parameter.name for parameter in manifest.parameters),
                    status=manifest.status,
                    trust_level=manifest.trust_level,
                    risk_level=manifest.risk_level,
                )
                connection.execute(
                    """
                    INSERT INTO recipes(
                        recipe_id, version, status, language, package_path,
                        payload_sha256, manifest_sha256, manifest_json, card_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        manifest.id,
                        manifest.version,
                        manifest.status.value,
                        manifest.language,
                        item.package_path,
                        item.payload_sha256,
                        item.manifest_sha256,
                        manifest.model_dump_json(),
                        card.model_dump_json(),
                    ),
                )
                connection.execute(
                    "INSERT INTO recipe_languages(recipe_id, version, language) VALUES (?, ?, ?)",
                    (manifest.id, manifest.version, manifest.language),
                )
                for alias in manifest.aliases:
                    connection.execute(
                        "INSERT INTO aliases(alias, recipe_id, version) VALUES (?, ?, ?)",
                        (alias, manifest.id, manifest.version),
                    )
                for relationship in manifest.relationships:
                    connection.execute(
                        """
                        INSERT INTO relationships(
                            recipe_id, version, relation, target_recipe_id, constraint_text
                        ) VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            manifest.id,
                            manifest.version,
                            relationship.relation,
                            relationship.target_recipe_id,
                            relationship.constraint,
                        ),
                    )
                connection.execute(
                    "INSERT INTO recipe_search_fts(recipe_id, version, content) VALUES (?, ?, ?)",
                    (manifest.id, manifest.version, item.registry_content),
                )
            connection.execute(
                "INSERT OR REPLACE INTO registry_meta(key, value) VALUES ('registry_hash', ?)",
                (registry_hash,),
            )
        return registry_hash

    def registry_hash(self) -> str:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT value FROM registry_meta WHERE key = 'registry_hash'"
            ).fetchone()
        return str(row["value"]) if row else canonical_json_hash([])

    def count(self) -> int:
        with self.connect() as connection:
            row = connection.execute("SELECT COUNT(*) AS n FROM recipes").fetchone()
        return int(row["n"])

    def _latest_row(
        self, connection: sqlite3.Connection, recipe_id: str, column: str
    ) -> sqlite3.Row | None:
        if column not in {"manifest_json", "package_path", "card_json"}:
            raise ValueError("unsupported selected column")
        rows = connection.execute(
            f"SELECT version, {column} FROM recipes WHERE recipe_id = ?",
            (recipe_id,),
        ).fetchall()
        if not rows:
            return None
        res_row: sqlite3.Row = max(rows, key=lambda row: _version_key(str(row["version"])))
        return res_row

    def get_manifest(self, recipe_id: str, version: str | None = None) -> RecipeManifest:
        with self.connect() as connection:
            if version is None:
                row = self._latest_row(connection, recipe_id, "manifest_json")
            else:
                row = connection.execute(
                    "SELECT version, manifest_json FROM recipes "
                    "WHERE recipe_id = ? AND version = ?",
                    (recipe_id, version),
                ).fetchone()
        if row is None:
            raise RecipeNotFoundError(f"recipe not found: {recipe_id}")
        return RecipeManifest.model_validate_json(row["manifest_json"])

    def package_path(self, recipe_id: str, version: str | None = None) -> Path:
        with self.connect() as connection:
            if version is None:
                row = self._latest_row(connection, recipe_id, "package_path")
            else:
                row = connection.execute(
                    "SELECT version, package_path FROM recipes "
                    "WHERE recipe_id = ? AND version = ?",
                    (recipe_id, version),
                ).fetchone()
        if row is None:
            raise RecipeNotFoundError(f"recipe not found: {recipe_id}")
        return Path(row["package_path"])

    def exact_hit(self, query: str) -> SearchHit | None:
        with self.connect() as connection:
            row = self._latest_row(connection, query, "card_json")
            if row is not None:
                card = RecipeCard.model_validate_json(row["card_json"])
                return SearchHit(
                    recipe_id=card.recipe_id,
                    version=card.version,
                    score=1.0,
                    matched_by=("exact_id",),
                    hard_compatible=True,
                    card=card,
                )
            rows = connection.execute(
                """
                SELECT r.version, r.card_json
                FROM aliases a
                JOIN recipes r USING(recipe_id, version)
                WHERE a.alias = ? COLLATE NOCASE
                """,
                (query,),
            ).fetchall()
        if not rows:
            return None
        row = max(rows, key=lambda item: _version_key(str(item["version"])))
        card = RecipeCard.model_validate_json(row["card_json"])
        return SearchHit(
            recipe_id=card.recipe_id,
            version=card.version,
            score=0.97,
            matched_by=("exact_alias",),
            hard_compatible=True,
            card=card,
        )

    def lexical_hits(self, query: str, limit: int = 10) -> list[SearchHit]:
        normalized = "".join(character if character.isalnum() else " " for character in query)
        tokens = [token for token in normalized.split() if token]
        if not tokens:
            return []
        match_expression = " OR ".join(f'"{token}"' for token in tokens)
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT f.recipe_id, f.version, bm25(recipe_search_fts) AS rank, r.card_json
                FROM recipe_search_fts f
                JOIN recipes r ON r.recipe_id = f.recipe_id AND r.version = f.version
                WHERE recipe_search_fts MATCH ?
                ORDER BY rank
                LIMIT ?
                """,
                (match_expression, limit),
            ).fetchall()
        hits: list[SearchHit] = []
        for index, row in enumerate(rows):
            score = max(0.50, 0.88 - index * 0.05)
            hits.append(
                SearchHit(
                    recipe_id=row["recipe_id"],
                    version=row["version"],
                    score=score,
                    matched_by=("fts5",),
                    hard_compatible=True,
                    card=RecipeCard.model_validate_json(row["card_json"]),
                )
            )
        return hits
