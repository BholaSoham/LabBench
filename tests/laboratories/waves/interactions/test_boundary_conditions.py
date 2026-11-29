
import math

import pytest

from labbench.laboratories.waves.interactions.boundary_conditions import (
    StringBoundaryCondition,
)


def make_model(**overrides):
    values = {
        "incident_amplitude": 2.0,
        "boundary_type": "fixed",
    }
    values.update(overrides)
    return StringBoundaryCondition(**values)


def test_fixed_boundary_reflection_coefficient():
    assert make_model().reflection_coefficient == -1.0


def test_free_boundary_reflection_coefficient():
    assert make_model(boundary_type="free").reflection_coefficient == 1.0


def test_absorbing_boundary_reflection_coefficient():
    assert make_model(boundary_type="absorbing").reflection_coefficient == 0.0


def test_fixed_boundary_reflected_amplitude():
    assert make_model().reflected_amplitude == -2.0


def test_free_boundary_reflected_amplitude():
    assert make_model(boundary_type="free").reflected_amplitude == 2.0


def test_absorbing_boundary_has_no_reflected_amplitude():
    assert make_model(boundary_type="absorbing").reflected_amplitude == 0.0


def test_fixed_boundary_has_zero_displacement_at_boundary():
    assert make_model().boundary_displacement_amplitude == pytest.approx(0.0)


def test_free_boundary_has_doubled_displacement_at_boundary():
    assert make_model(
        boundary_type="free"
    ).boundary_displacement_amplitude == pytest.approx(4.0)


def test_absorbing_boundary_has_no_reflected_component():
    assert make_model(
        boundary_type="absorbing"
    ).boundary_displacement_amplitude == pytest.approx(2.0)


def test_fixed_boundary_reflects_all_energy():
    assert make_model().reflected_energy_fraction == 1.0
    assert make_model().absorbed_energy_fraction == 0.0


def test_free_boundary_reflects_all_energy():
    model = make_model(boundary_type="free")
    assert model.reflected_energy_fraction == 1.0
    assert model.absorbed_energy_fraction == 0.0


def test_absorbing_boundary_absorbs_all_energy():
    model = make_model(boundary_type="absorbing")
    assert model.reflected_energy_fraction == 0.0
    assert model.absorbed_energy_fraction == 1.0


def test_zero_incident_amplitude():
    model = make_model(incident_amplitude=0.0)
    assert model.reflected_amplitude == 0.0
    assert model.boundary_displacement_amplitude == 0.0


@pytest.mark.parametrize("value", [-1.0, -0.1])
def test_negative_incident_amplitude_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(incident_amplitude=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_non_finite_incident_amplitude_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(incident_amplitude=value)


@pytest.mark.parametrize("value", ["", "rigid", "open", "fixed end", None])
def test_invalid_boundary_type_is_rejected(value):
    with pytest.raises((TypeError, ValueError)):
        make_model(boundary_type=value)


def test_model_is_immutable():
    model = make_model()
    with pytest.raises((AttributeError, TypeError)):
        model.incident_amplitude = 5.0
