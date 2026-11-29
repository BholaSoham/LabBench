
import math

import pytest

from labbench.laboratories.waves.interactions.resonance import DrivenOscillator


def make_model(**overrides):
    values = {
        "mass": 1.0,
        "spring_constant": 100.0,
        "damping_coefficient": 2.0,
        "driving_force_amplitude": 10.0,
        "driving_angular_frequency": 10.0,
    }
    values.update(overrides)
    return DrivenOscillator(**values)


def test_natural_angular_frequency():
    assert make_model().natural_angular_frequency == pytest.approx(10.0)


def test_damping_ratio():
    assert make_model().damping_ratio == pytest.approx(0.1)


def test_underdamped_classification():
    assert make_model().damping_regime == "underdamped"


def test_critically_damped_classification():
    model = make_model(damping_coefficient=20.0)
    assert model.damping_regime == "critically damped"


def test_overdamped_classification():
    model = make_model(damping_coefficient=25.0)
    assert model.damping_regime == "overdamped"


def test_damped_natural_frequency():
    expected = 10.0 * math.sqrt(1.0 - 0.1**2)
    assert make_model().damped_natural_angular_frequency == pytest.approx(expected)


def test_damped_frequency_is_none_when_not_underdamped():
    model = make_model(damping_coefficient=20.0)
    assert model.damped_natural_angular_frequency is None


def test_response_amplitude_at_natural_frequency():
    model = make_model()
    assert model.response_amplitude == pytest.approx(0.5)


def test_response_amplitude_at_zero_driving_frequency():
    model = make_model(driving_angular_frequency=0.0)
    assert model.response_amplitude == pytest.approx(0.1)


def test_phase_lag_at_zero_driving_frequency():
    model = make_model(driving_angular_frequency=0.0)
    assert model.phase_lag == pytest.approx(0.0)


def test_phase_lag_at_natural_frequency():
    model = make_model()
    assert model.phase_lag == pytest.approx(math.pi / 2.0)


def test_displacement_resonance_frequency():
    model = make_model()
    expected = 10.0 * math.sqrt(1.0 - 2.0 * 0.1**2)
    assert model.displacement_resonance_frequency == pytest.approx(expected)


def test_displacement_resonance_peak_absent_for_heavy_damping():
    model = make_model(damping_coefficient=15.0)
    assert model.displacement_resonance_frequency is None


def test_static_displacement():
    assert make_model().static_displacement == pytest.approx(0.1)


def test_zero_force_has_zero_response():
    model = make_model(driving_force_amplitude=0.0)
    assert model.response_amplitude == pytest.approx(0.0)


@pytest.mark.parametrize("value", [0.0, -1.0])
def test_invalid_mass(value):
    with pytest.raises(ValueError):
        make_model(mass=value)


@pytest.mark.parametrize("value", [0.0, -1.0])
def test_invalid_spring_constant(value):
    with pytest.raises(ValueError):
        make_model(spring_constant=value)


@pytest.mark.parametrize("value", [0.0, -1.0])
def test_invalid_damping(value):
    with pytest.raises(ValueError):
        make_model(damping_coefficient=value)


@pytest.mark.parametrize("value", [-1.0, -0.1])
def test_negative_force_amplitude(value):
    with pytest.raises(ValueError):
        make_model(driving_force_amplitude=value)


@pytest.mark.parametrize("value", [-1.0, -0.1])
def test_negative_driving_frequency(value):
    with pytest.raises(ValueError):
        make_model(driving_angular_frequency=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_non_finite_mass(value):
    with pytest.raises(ValueError):
        make_model(mass=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_non_finite_damping(value):
    with pytest.raises(ValueError):
        make_model(damping_coefficient=value)


def test_model_is_immutable():
    model = make_model()
    with pytest.raises((AttributeError, TypeError)):
        model.mass = 2.0
