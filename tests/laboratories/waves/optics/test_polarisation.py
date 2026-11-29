
import math

import pytest

from labbench.laboratories.waves.optics.polarisation import (
    LinearPolarisation,
)


def make_polarisation(**overrides):
    parameters = {
        "incident_intensity": 100.0,
        "polarisation_angle": 0.0,
        "analyser_angle": 0.0,
        "initially_unpolarised": False,
    }
    parameters.update(overrides)
    return LinearPolarisation(**parameters)


def test_parallel_polarisation_axes():
    model = make_polarisation()

    assert model.transmitted_intensity == pytest.approx(100.0)


def test_perpendicular_polarisation_axes():
    model = make_polarisation(
        analyser_angle=math.pi / 2,
    )

    assert model.transmitted_intensity == pytest.approx(0.0)
    assert model.extinction is True


def test_malus_law_at_45_degrees():
    model = make_polarisation(
        analyser_angle=math.pi / 4,
    )

    assert model.transmitted_intensity == pytest.approx(50.0)


def test_malus_law_at_30_degrees():
    model = make_polarisation(
        analyser_angle=math.pi / 6,
    )

    assert model.transmitted_intensity == pytest.approx(75.0)


def test_relative_angle():
    model = make_polarisation(
        polarisation_angle=math.pi / 6,
        analyser_angle=math.pi / 3,
    )

    assert model.relative_angle == pytest.approx(math.pi / 6)


def test_relative_angle_is_periodic():
    first = make_polarisation(analyser_angle=math.pi / 4)
    second = make_polarisation(analyser_angle=5 * math.pi / 4)

    assert first.transmitted_intensity == pytest.approx(
        second.transmitted_intensity
    )


def test_initially_unpolarised_light():
    model = make_polarisation(
        initially_unpolarised=True,
    )

    assert model.transmitted_intensity == pytest.approx(50.0)


def test_unpolarised_light_is_independent_of_analyser_angle():
    first = make_polarisation(
        analyser_angle=0.0,
        initially_unpolarised=True,
    )
    second = make_polarisation(
        analyser_angle=math.pi / 3,
        initially_unpolarised=True,
    )

    assert first.transmitted_intensity == pytest.approx(
        second.transmitted_intensity
    )


def test_unpolarised_light_does_not_show_extinction():
    model = make_polarisation(
        analyser_angle=math.pi / 2,
        initially_unpolarised=True,
    )

    assert model.extinction is False


def test_transmission_fraction_at_parallel_axes():
    model = make_polarisation()

    assert model.transmission_fraction == pytest.approx(1.0)


def test_transmission_fraction_at_45_degrees():
    model = make_polarisation(analyser_angle=math.pi / 4)

    assert model.transmission_fraction == pytest.approx(0.5)


def test_zero_incident_intensity():
    model = make_polarisation(incident_intensity=0.0)

    assert model.transmitted_intensity == 0.0
    assert model.transmission_fraction == 0.0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("incident_intensity", -1.0),
        ("incident_intensity", float("nan")),
        ("incident_intensity", float("inf")),
        ("incident_intensity", True),
        ("polarisation_angle", float("nan")),
        ("polarisation_angle", float("inf")),
        ("analyser_angle", float("nan")),
        ("analyser_angle", float("-inf")),
        ("initially_unpolarised", 1),
        ("initially_unpolarised", "yes"),
    ],
)
def test_invalid_inputs_are_rejected(field, value):
    parameters = {
        "incident_intensity": 100.0,
        "polarisation_angle": 0.0,
        "analyser_angle": 0.0,
        "initially_unpolarised": False,
    }
    parameters[field] = value

    with pytest.raises(ValueError):
        LinearPolarisation(**parameters)
