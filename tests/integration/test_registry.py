from pharos_technikon.enums import ResolutionStatus
from pharos_technikon.retrieval.resolver import RecipeResolver


def test_registry_compiles_seed_recipes(registry) -> None:
    assert registry.count() == 8
    assert registry.registry_hash()


def test_exact_resolution(registry) -> None:
    response = RecipeResolver(registry).search("numpy.normalize_axis")
    assert response.status is ResolutionStatus.OK
    assert response.hits[0].recipe_id == "numpy.normalize_axis"
    assert response.hits[0].matched_by == ("exact_id",)


def test_alias_resolution(registry) -> None:
    response = RecipeResolver(registry).search("normalize_rows")
    assert response.hits[0].recipe_id == "numpy.normalize_axis"


def test_lexical_resolution(registry) -> None:
    response = RecipeResolver(registry).search("append structured json event")
    assert response.hits
    assert response.hits[0].recipe_id == "python.append_jsonl_event"
