
import math

import pytest

from labbench.laboratories.waves.optics.optical_interference import (
    OpticalInterference,
)


def make_interference(**overrides):
    parameters = {
        "amplitude_1": 1.0,
        "amplitude_2": 1.0,
        "wavelength": 500e-9,
        "path_difference": 0.0,
        "phase_offset": 0.0,
    }
    parameters.update(overrides)
    return OpticalInterference(**parameters)


def test_phase_difference_at_zero_path_difference():
    model = make_interference()

    assert model.phase_difference == 0.0


def test_phase_difference_from_path_difference():
    model = make_interference(path_difference=125e-9)

    assert model.phase_difference == pytest.approx(math.pi / 2)


def test_phase_offset_contributes_to_phase_difference():
    model = make_interference(
        path_difference=0.0,
        phase_offset=math.pi / 3,
    )

    assert model.phase_difference == pytest.approx(math.pi / 3)


def test_constructive_interference():
    model = make_interference(path_difference=500e-9)

    assert model.is_constructive
    assert not model.is_destructive
    assert model.intensity == pytest.approx(4.0)


def test_destructive_interference():
    model = make_interference(path_difference=250e-9)

    assert model.is_destructive
    assert not model.is_constructive
    assert model.intensity == pytest.approx(0.0)


def test_quarter_wavelength_path_difference():
    model = make_interference(path_difference=125e-9)

    assert model.intensity == pytest.approx(2.0)


def test_resultant_amplitude():
    model = make_interference(path_difference=0.0)

    assert model.resultant_amplitude == pytest.approx(2.0)


def test_maximum_intensity():
    model = make_interference()

    assert model.maximum_intensity == pytest.approx(4.0)


def test_minimum_intensity():
    model = make_interference()

    assert model.minimum_intensity == pytest.approx(0.0)


def test_relative_intensity_at_maximum():
    model = make_interference()

    assert model.relative_intensity == pytest.approx(1.0)


def test_relative_intensity_at_minimum():
    model = make_interference(path_difference=250e-9)

    assert model.relative_intensity == pytest.approx(0.0)


def test_unequal_amplitudes_minimum_intensity():
    model = make_interference(
        amplitude_1=3.0,
        amplitude_2=1.0,
        path_difference=250e-9,
    )

    assert model.minimum_intensity == pytest.approx(4.0)
    assert model.intensity == pytest.approx(4.0)


def test_unequal_amplitudes_maximum_intensity():
    model = make_interference(
        amplitude_1=3.0,
        amplitude_2=1.0,
    )

    assert model.maximum_intensity == pytest.approx(16.0)


def test_intensity_is_symmetric_under_wave_exchange():
    first = make_interference(
        amplitude_1=2.0,
        amplitude_2=3.0,
        path_difference=100e-9,
    )
    second = make_interference(
        amplitude_1=3.0,
        amplitude_2=2.0,
        path_difference=100e-9,
    )

    assert first.intensity == pytest.approx(second.intensity)


def test_zero_amplitudes():
    model = make_interference(
        amplitude_1=0.0,
        amplitude_2=0.0,
    )

    assert model.intensity == 0.0
    assert model.relative_intensity == 0.0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("amplitude_1", -1.0),
        ("amplitude_1", float("nan")),
        ("amplitude_2", -1.0),
        ("amplitude_2", float("inf")),
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("wavelength", float("nan")),
        ("path_difference", float("inf")),
        ("phase_offset", float("nan")),
        ("amplitude_1", True),
    ],
)
def test_invalid_inputs_are_rejected(field, value):
    parameters = {
        "amplitude_1": 1.0,
        "amplitude_2": 1.0,
        "wavelength": 500e-9,
        "path_difference": 0.0,
        "phase_offset": 0.0,
    }
    parameters[field] = value

    with pytest.raises(ValueError):
        OpticalInterference(**parameters)
