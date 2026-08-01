from __future__ import annotations

from packaging.specifiers import SpecifierSet
from packaging.version import Version

from ..enums import RecipeStatus, ResolutionStatus
from ..models import RecipeManifest, SearchHit, SearchResponse
from ..registry.sqlite_registry import SQLiteRegistry
from ..repository.languages import LanguageCertainty, TaskLanguageResolution
from ..repository.models import RepositoryProfile

_BLOCKED_STATES = {RecipeStatus.QUARANTINED, RecipeStatus.REJECTED}
_STD_MODULES = {
    "os",
    "sys",
    "json",
    "math",
    "ast",
    "typing",
    "pathlib",
    "re",
    "uuid",
    "tempfile",
    "difflib",
    "configparser",
    "contextlib",
    "fnmatch",
    "tomllib",
    "collections",
    "types",
    "importlib",
    "unittest",
    "time",
    "functools",
    "itertools",
    "dataclasses",
    "logging",
}


def _is_python_compatible(recipe_spec: str | None, repo_spec: str | None) -> bool:
    if not recipe_spec or not repo_spec:
        return True
    try:
        r_spec = SpecifierSet(recipe_spec)
        p_spec = SpecifierSet(repo_spec)
        sample_versions = ("3.9", "3.10", "3.11", "3.12", "3.13", "3.14")
        return any(Version(v) in r_spec and Version(v) in p_spec for v in sample_versions)
    except Exception:
        return True


class RecipeResolver:
    def __init__(self, registry: SQLiteRegistry) -> None:
        self.registry = registry

    def search(
        self,
        query: str,
        *,
        language: str = "python",
        language_resolution: TaskLanguageResolution | None = None,
        repository_id: str | None = None,
        profile: RepositoryProfile | None = None,
        limit: int = 5,
    ) -> SearchResponse:
        effective_repo_id = repository_id or (profile.repository_id if profile else None)

        target_langs: tuple[str, ...] = ()
        hard_filter = False
        if language_resolution:
            if language_resolution.certainty in (
                LanguageCertainty.EXPLICIT,
                LanguageCertainty.EXACT,
                LanguageCertainty.STRONG,
            ):
                target_langs = tuple(
                    lang_item.lower() for lang_item in language_resolution.selected_languages
                )
                hard_filter = True
        elif language:
            target_langs = (language.lower(),)
            hard_filter = True

        exact = self.registry.exact_hit(query)
        candidates = (
            [exact]
            if exact
            else self.registry.lexical_hits(query, limit=max(limit * 2, 10))
        )
        filtered: list[SearchHit] = []
        incompatible_count = 0
        for hit in candidates:
            if hit is None:
                continue
            manifest = self.registry.get_manifest(hit.recipe_id, hit.version)

            if hard_filter and target_langs:
                recipe_langs = tuple(
                    lang_item.lower() for lang_item in manifest.compatibility.languages
                )
                if not any(lang in recipe_langs for lang in target_langs):
                    incompatible_count += 1
                    continue

            compatible = self._compatible(
                manifest,
                language=language,
                repository_id=effective_repo_id,
                profile=profile,
            )
            if not compatible:
                incompatible_count += 1
                continue
            filtered.append(hit)
            if len(filtered) >= limit:
                break
        if filtered:
            return SearchResponse(status=ResolutionStatus.OK, query=query, hits=tuple(filtered))
        if incompatible_count:
            return SearchResponse(
                status=ResolutionStatus.INCOMPATIBLE,
                query=query,
                hits=(),
                reason="matching recipes failed hard compatibility filters",
            )
        return SearchResponse(
            status=ResolutionStatus.NO_MATCH,
            query=query,
            hits=(),
            reason="no indexed recipe matched the query",
        )

    @staticmethod
    def _compatible(
        manifest: RecipeManifest,
        *,
        language: str,
        repository_id: str | None,
        profile: RepositoryProfile | None = None,
    ) -> bool:
        if manifest.status in _BLOCKED_STATES:
            return False
        if language not in manifest.compatibility.languages:
            return False
        if repository_id and repository_id in manifest.compatibility.forbidden_repositories:
            return False
        if (
            manifest.compatibility.repositories
            and repository_id not in manifest.compatibility.repositories
        ):
            return False

        if profile:
            # Python version compatibility check
            if not _is_python_compatible(manifest.compatibility.python, profile.python_constraint):
                return False

            # Declared dependency check
            declared_deps = {dep.name.lower() for dep in profile.dependencies}
            for opt_group in profile.optional_dependency_groups.values():
                declared_deps.update(d.lower() for d in opt_group)

            req_deps = dict(manifest.compatibility.dependencies)
            for imp in manifest.application.required_imports:
                tokens = [t for t in imp.replace(",", " ").split() if t]
                if len(tokens) >= 2 and tokens[0] in ("import", "from"):
                    pkg = tokens[1].split(".")[0]
                    if pkg not in _STD_MODULES and pkg not in req_deps:
                        req_deps[pkg] = "any"

            if req_deps and profile.dependency_files:
                for req_dep in req_deps:
                    if req_dep.lower() not in declared_deps:
                        return False

        return True
