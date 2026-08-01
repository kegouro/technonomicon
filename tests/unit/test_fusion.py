from pharos_technikon.retrieval.fusion import reciprocal_rank_fusion


def test_rrf_combines_rankings() -> None:
    scores = reciprocal_rank_fusion([["a", "b"], ["b", "a"]])
    assert scores["a"] == scores["b"]
