def {{ function_name }}(values: np.ndarray) -> np.ndarray:
    """Return values as an array after rejecting NaN and infinity."""
    array = np.asarray(values)
    if not np.all(np.isfinite(array)):
        raise ValueError({{ label }} + " must contain only finite values.")
    return array
