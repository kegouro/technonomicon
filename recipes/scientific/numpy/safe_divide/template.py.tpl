def {{ function_name }}(
    numerator: np.ndarray,
    denominator: np.ndarray,
    *,
    fill_value: float = {{ fill_value }},
) -> np.ndarray:
    """Divide arrays and fill positions where the denominator is zero."""
    left, right = np.broadcast_arrays(
        np.asarray(numerator, dtype=float),
        np.asarray(denominator, dtype=float),
    )
    output = np.full(left.shape, fill_value, dtype=float)
    return np.divide(left, right, out=output, where=right != 0)
