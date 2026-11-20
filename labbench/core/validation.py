
"""Shared validation utilities for LabBench."""

import math
from numbers import Real


def validate_finite(
    name: str,
    value: float,
    *,
    minimum: float | None = None,
    strictly_greater: bool = False,
) -> float:
    """Validate a real, finite numeric input and return it as a float."""

    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a real number.")

    try:
        value = float(value)
    except (OverflowError, TypeError, ValueError):
        raise ValueError(f"{name} must be a finite number.") from None

    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite.")

    if minimum is not None:
        if strictly_greater and value <= minimum:
            raise ValueError(f"{name} must be greater than {minimum}.")

        if not strictly_greater and value < minimum:
            raise ValueError(f"{name} must be at least {minimum}.")

    return value
