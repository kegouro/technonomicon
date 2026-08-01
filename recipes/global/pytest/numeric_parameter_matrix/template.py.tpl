@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0.0, 0.0),
        (1.0, 1.0),
    ],
)
def {{ test_name }}(value: float, expected: float) -> None:
    """Check explicit numerical cases."""
    assert {{ target_symbol }}(value) == pytest.approx(expected)
