
import math

import pytest

from labbench.laboratories.waves.interactions.dispersion import WaveDispersion


def make_model(**overrides):
    values = {
        "wavenumber": 2.0,
        "linear_speed": 3.0,
        "cubic_coefficient": 0.5,
    }
    values.update(overrides)
    return WaveDispersion(**values)


def test_angular_frequency():
    assert make_model().angular_frequency == pytest.approx(10.0)


def test_frequency():
    assert make_model().frequency == pytest.approx(10.0 / (2.0 * math.pi))


def test_wavelength():
    assert make_model().wavelength == pytest.approx(math.pi)


def test_phase_velocity():
    assert make_model().phase_velocity == pytest.approx(5.0)


def test_group_velocity():
    assert make_model().group_velocity == pytest.approx(9.0)


def test_normal_dispersion_classification():
    assert make_model().is_normal_dispersion
    assert not make_model().is_anomalous_dispersion


def test_anomalous_dispersion_classification():
    model = make_model(cubic_coefficient=-0.1)
    assert model.is_anomalous_dispersion
    assert not model.is_normal_dispersion


def test_linear_relation_has_equal_phase_and_group_velocity():
    model = make_model(cubic_coefficient=0.0)
    assert model.phase_velocity == pytest.approx(3.0)
    assert model.group_velocity == pytest.approx(3.0)
    assert not model.is_normal_dispersion
    assert not model.is_anomalous_dispersion


def test_negative_cubic_coefficient_can_be_valid():
    model = make_model(cubic_coefficient=-0.1)
    assert model.angular_frequency > 0


@pytest.mark.parametrize("value", [0.0, -1.0])
def test_non_positive_wavenumber_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(wavenumber=value)


@pytest.mark.parametrize("value", [0.0, -1.0])
def test_non_positive_linear_speed_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(linear_speed=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_non_finite_wavenumber_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(wavenumber=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_non_finite_linear_speed_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(linear_speed=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_non_finite_cubic_coefficient_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(cubic_coefficient=value)


def test_non_positive_resulting_angular_frequency_is_rejected():
    with pytest.raises(ValueError):
        make_model(cubic_coefficient=-1.0)


def test_model_is_immutable():
    model = make_model()
    with pytest.raises((AttributeError, TypeError)):
        model.wavenumber = 4.0
