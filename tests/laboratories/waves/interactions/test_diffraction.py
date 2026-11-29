
import math
import pytest
from labbench.laboratories.waves.interactions.diffraction import (
    SingleSlitDiffraction,
)


def make_diffraction(
    slit_width=2e-6,
    wavelength=500e-9,
    amplitude=1.0,
):
    return SingleSlitDiffraction(
        slit_width=slit_width,
        wavelength=wavelength,
        incident_amplitude=amplitude,
    )


def test_central_maximum_intensity():
    diffraction = make_diffraction()

    assert diffraction.intensity(0.0) == pytest.approx(1.0)


def test_central_maximum_with_amplitude():
    diffraction = make_diffraction(amplitude=3.0)

    assert diffraction.intensity(0.0) == pytest.approx(9.0)


def test_relative_intensity_at_central_maximum():
    diffraction = make_diffraction()

    assert diffraction.relative_intensity(0.0) == pytest.approx(1.0)


def test_intensity_at_first_minimum():
    diffraction = make_diffraction()

    angle = diffraction.minimum_angle(1)

    assert diffraction.intensity(angle) == pytest.approx(0.0, abs=1e-12)


def test_first_minimum_angle():
    diffraction = make_diffraction()

    expected = math.asin(0.25)

    assert diffraction.minimum_angle(1) == pytest.approx(expected)


def test_second_minimum_angle():
    diffraction = make_diffraction()

    expected = math.asin(0.5)

    assert diffraction.minimum_angle(2) == pytest.approx(expected)


def test_minimum_angles():
    diffraction = make_diffraction()

    assert diffraction.minimum_angles(2) == pytest.approx(
        (math.asin(0.25), math.asin(0.5))
    )


def test_minimum_outside_observable_range():
    diffraction = make_diffraction()

    with pytest.raises(ValueError):
        diffraction.minimum_angle(5)


def test_negative_observation_angle():
    diffraction = make_diffraction()

    assert diffraction.intensity(-0.2) == pytest.approx(
        diffraction.intensity(0.2)
    )


def test_diffraction_parameter():
    diffraction = make_diffraction()

    expected = (
        math.pi
        * 2e-6
        * math.sin(0.2)
        / 500e-9
    )

    assert diffraction.diffraction_parameter(0.2) == pytest.approx(expected)


@pytest.mark.parametrize("width", [0.0, -1.0, math.inf, math.nan, True])
def test_invalid_slit_width(width):
    with pytest.raises(ValueError):
        make_diffraction(slit_width=width)


@pytest.mark.parametrize("wavelength", [0.0, -1.0, math.inf, math.nan, True])
def test_invalid_wavelength(wavelength):
    with pytest.raises(ValueError):
        make_diffraction(wavelength=wavelength)


@pytest.mark.parametrize("amplitude", [-1.0, math.inf, math.nan, True])
def test_invalid_amplitude(amplitude):
    with pytest.raises(ValueError):
        make_diffraction(amplitude=amplitude)


@pytest.mark.parametrize(
    "angle",
    [math.pi, -math.pi, math.inf, math.nan, True],
)
def test_invalid_observation_angle(angle):
    diffraction = make_diffraction()

    with pytest.raises(ValueError):
        diffraction.intensity(angle)


@pytest.mark.parametrize("order", [0, -1, 1.5, True, "1"])
def test_invalid_diffraction_order(order):
    diffraction = make_diffraction()

    with pytest.raises(ValueError):
        diffraction.minimum_angle(order)


def test_zero_amplitude_relative_intensity():
    diffraction = make_diffraction(amplitude=0.0)

    assert diffraction.relative_intensity(0.2) == pytest.approx(0.0)


def test_diffraction_model_is_immutable():
    diffraction = make_diffraction()

    with pytest.raises(AttributeError):
        diffraction.wavelength = 600e-9
