def {{ function_name }}(
    values: np.ndarray,
    *,
    axis: int = {{ default_axis }},
    epsilon: float = {{ epsilon }},
    zero_policy: str = {{ zero_policy }},
) -> np.ndarray:
    """Normalize values along an axis without mutating the input."""
    array = np.asarray(values, dtype=float)
    norms = np.linalg.norm(array, axis=axis, keepdims=True)
    near_zero = norms <= epsilon
    if zero_policy == "raise" and np.any(near_zero):
        raise ValueError("Cannot normalize zero or near-zero vectors.")
    safe_norms = np.where(near_zero, 1.0, norms)
    normalized = array / safe_norms
    if zero_policy == "preserve":
        normalized = np.where(np.broadcast_to(near_zero, array.shape), array, normalized)
    return normalized
