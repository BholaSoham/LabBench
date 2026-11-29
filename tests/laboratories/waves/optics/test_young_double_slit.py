
import math

import pytest

from labbench.laboratories.waves.optics.young_double_slit import YoungDoubleSlit


def make_experiment(
    separation=0.5e-3,
    wavelength=500e-9,
    distance=2.0,
    amplitude=1.0,
):
    return YoungDoubleSlit(
        slit_separation=separation,
        wavelength=wavelength,
        screen_distance=distance,
        amplitude=amplitude,
    )


def test_fringe_spacing():
    experiment = make_experiment()

    assert experiment.fringe_spacing == pytest.approx(2e-3)


def test_angular_fringe_spacing():
    experiment = make_experiment()

    assert experiment.angular_fringe_spacing == pytest.approx(1e-3)


def test_path_difference():
    experiment = make_experiment()

    assert experiment.path_difference(math.pi / 6) == pytest.approx(
        0.25e-3
    )


def test_phase_difference():
    experiment = make_experiment()

    assert experiment.phase_difference(0.0) == pytest.approx(0.0)


def test_central_maximum_intensity():
    experiment = make_experiment()

    assert experiment.intensity_at_angle(0.0) == pytest.approx(4.0)


def test_maximum_intensity_with_amplitude():
    experiment = make_experiment(amplitude=2.0)

    assert experiment.intensity_at_angle(0.0) == pytest.approx(16.0)


def test_destructive_interference():
    experiment = make_experiment()

    angle = math.asin(
        experiment.wavelength / (2 * experiment.slit_separation)
    )

    assert experiment.intensity_at_angle(angle) == pytest.approx(0.0, abs=1e-12)


def test_screen_position_intensity():
    experiment = make_experiment()

    assert experiment.intensity_at_screen_position(0.0) == pytest.approx(4.0)


def test_first_maximum_position():
    experiment = make_experiment()

    assert experiment.maximum_position(1) == pytest.approx(2e-3)


def test_first_negative_maximum_position():
    experiment = make_experiment()

    assert experiment.maximum_position(-1) == pytest.approx(-2e-3)


def test_first_minimum_position():
    experiment = make_experiment()

    assert experiment.minimum_position(0) == pytest.approx(1e-3)


def test_maximum_positions():
    experiment = make_experiment()

    assert experiment.maximum_positions(-1, 1) == pytest.approx(
        (-2e-3, 0.0, 2e-3)
    )


def test_minimum_positions():
    experiment = make_experiment()

    assert experiment.minimum_positions(-1, 1) == pytest.approx(
        (-1e-3, 1e-3, 3e-3)
    )


@pytest.mark.parametrize("value", [0.0, -1.0, math.inf, math.nan, True])
def test_invalid_slit_separation(value):
    with pytest.raises(ValueError):
        make_experiment(separation=value)


@pytest.mark.parametrize("value", [0.0, -1.0, math.inf, math.nan, True])
def test_invalid_wavelength(value):
    with pytest.raises(ValueError):
        make_experiment(wavelength=value)


@pytest.mark.parametrize("value", [0.0, -1.0, math.inf, math.nan, True])
def test_invalid_screen_distance(value):
    with pytest.raises(ValueError):
        make_experiment(distance=value)


@pytest.mark.parametrize("value", [-1.0, math.inf, math.nan, True])
def test_invalid_amplitude(value):
    with pytest.raises(ValueError):
        make_experiment(amplitude=value)


@pytest.mark.parametrize("angle", [math.pi, -math.pi, math.inf, math.nan, True])
def test_invalid_angle(angle):
    experiment = make_experiment()

    with pytest.raises(ValueError):
        experiment.intensity_at_angle(angle)


@pytest.mark.parametrize("order", [1.5, True, "1"])
def test_invalid_maximum_order(order):
    experiment = make_experiment()

    with pytest.raises(ValueError):
        experiment.maximum_position(order)


@pytest.mark.parametrize("order", [1.5, True, "1"])
def test_invalid_minimum_order(order):
    experiment = make_experiment()

    with pytest.raises(ValueError):
        experiment.minimum_position(order)


def test_invalid_order_range():
    experiment = make_experiment()

    with pytest.raises(ValueError):
        experiment.maximum_positions(2, 1)


def test_model_is_immutable():
    experiment = make_experiment()

    with pytest.raises(AttributeError):
        experiment.wavelength = 600e-9
