
import math
import pytest
from labbench.core.validation import validate_finite


def test_validate_finite_returns_float():
    assert validate_finite("Speed", 20) == 20.0


@pytest.mark.parametrize(
    "value",
    [True, False, "20", None, complex(2, 3)],
)
def test_validate_finite_rejects_invalid_types(value):
    with pytest.raises(ValueError):
        validate_finite("Speed", value)


@pytest.mark.parametrize(
    "value",
    [math.nan, math.inf, -math.inf],
)
def test_validate_finite_rejects_non_finite_values(value):
    with pytest.raises(ValueError):
        validate_finite("Speed", value)


def test_validate_finite_enforces_minimum():
    with pytest.raises(ValueError):
        validate_finite("Speed", -1, minimum=0)


def test_validate_finite_enforces_strict_minimum():
    with pytest.raises(ValueError):
        validate_finite(
            "Gravity",
            0,
            minimum=0,
            strictly_greater=True,
        )


def test_validate_finite_accepts_valid_boundary():
    assert validate_finite("Speed", 0, minimum=0) == 0.0
