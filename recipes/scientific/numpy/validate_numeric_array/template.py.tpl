def {{ function_name }}(values: np.ndarray) -> np.ndarray:
    """Return a floating array with the required dimensionality."""
    array = np.asarray(values, dtype=float)
    if array.ndim != {{ expected_ndim }}:
        raise ValueError(
            f"Expected {{ expected_ndim }} dimensions, received {array.ndim}."
        )
    return array
