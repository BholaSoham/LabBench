
import math
import pytest
from labbench.laboratories.waves.optics.diffraction_grating import (
    DiffractionGrating,
)


def make_grating(**overrides):
    parameters = {
        "slit_separation": 2e-6,
        "wavelength": 500e-9,
        "number_of_slits": 5,
        "amplitude": 1.0,
    }
    parameters.update(overrides)
    return DiffractionGrating(**parameters)


def test_grating_creation():
    grating = make_grating()
    assert grating.number_of_slits == 5


def test_phase_difference_at_zero_angle():
    grating = make_grating()
    assert grating.phase_difference(0.0) == 0.0


def test_phase_difference():
    grating = make_grating()
    angle = math.asin(0.125)

    expected = (
        2 * math.pi
        * grating.slit_separation
        * math.sin(angle)
        / grating.wavelength
    )

    assert grating.phase_difference(angle) == pytest.approx(expected)


def test_central_maximum_intensity():
    grating = make_grating()
    assert grating.intensity(0.0) == pytest.approx(25.0)


def test_intensity_scales_with_amplitude_squared():
    grating = make_grating(amplitude=2.0)
    assert grating.intensity(0.0) == pytest.approx(100.0)


def test_relative_intensity_at_principal_maximum():
    grating = make_grating()
    assert grating.relative_intensity(0.0) == pytest.approx(1.0)


def test_relative_intensity_is_bounded():
    grating = make_grating()

    for angle in (-0.5, -0.2, 0.0, 0.2, 0.5):
        assert 0.0 <= grating.relative_intensity(angle) <= 1.0 + 1e-12


def test_principal_maximum_zero_order():
    grating = make_grating()
    assert grating.principal_maximum_angle(0) == 0.0


def test_first_order_maximum():
    grating = make_grating()
    expected = math.asin(
        grating.wavelength / grating.slit_separation
    )

    assert grating.principal_maximum_angle(1) == pytest.approx(expected)


def test_negative_order_maximum_is_symmetric():
    grating = make_grating()

    positive = grating.principal_maximum_angle(1)
    negative = grating.principal_maximum_angle(-1)

    assert negative == pytest.approx(-positive)


def test_principal_maximum_has_maximum_intensity():
    grating = make_grating()
    angle = grating.principal_maximum_angle(1)

    assert grating.intensity(angle) == pytest.approx(25.0)


def test_observable_orders():
    grating = make_grating()

    assert grating.observable_orders() == (-4, -3, -2, -1, 0, 1, 2, 3, 4)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("slit_separation", 0.0),
        ("slit_separation", -1.0),
        ("slit_separation", float("nan")),
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("wavelength", float("inf")),
        ("amplitude", -1.0),
        ("amplitude", float("nan")),
        ("amplitude", True),
        ("number_of_slits", 1),
        ("number_of_slits", 0),
        ("number_of_slits", 2.5),
        ("number_of_slits", True),
    ],
)
def test_invalid_configuration(field, value):
    parameters = {
        "slit_separation": 2e-6,
        "wavelength": 500e-9,
        "number_of_slits": 5,
        "amplitude": 1.0,
    }
    parameters[field] = value

    with pytest.raises(ValueError):
        DiffractionGrating(**parameters)


def test_non_finite_observation_angle_is_rejected():
    grating = make_grating()

    with pytest.raises(ValueError):
        grating.intensity(float("nan"))


def test_unobservable_order_is_rejected():
    grating = make_grating()

    with pytest.raises(ValueError):
        grating.principal_maximum_angle(5)


def test_non_integer_order_is_rejected():
    grating = make_grating()

    with pytest.raises(ValueError):
        grating.principal_maximum_angle(1.5)


def test_boolean_order_is_rejected():
    grating = make_grating()

    with pytest.raises(ValueError):
        grating.principal_maximum_angle(True)


def test_zero_amplitude_has_zero_intensity():
    grating = make_grating(amplitude=0.0)

    assert grating.intensity(0.0) == 0.0
    assert grating.relative_intensity(0.0) == 0.0
