
import math

import pytest

from labbench.laboratories.waves.optics.thin_film_interference import (
    ThinFilmInterference,
)


def make_film(**overrides):
    parameters = {
        "wavelength": 500e-9,
        "film_thickness": 125e-9,
        "film_refractive_index": 1.5,
        "incident_angle": 0.0,
        "surrounding_refractive_index": 1.0,
        "substrate_refractive_index": 1.0,
        "incident_intensity": 1.0,
    }
    parameters.update(overrides)
    return ThinFilmInterference(**parameters)


def test_normal_incidence_refraction_angle():
    film = make_film()
    assert film.refraction_angle == pytest.approx(0.0)


def test_normal_incidence_optical_path_difference():
    film = make_film()
    assert film.optical_path_difference == pytest.approx(
        2 * 1.5 * 125e-9
    )


def test_snells_law_refraction_angle():
    film = make_film(incident_angle=math.pi / 6)
    expected = math.asin(math.sin(math.pi / 6) / 1.5)

    assert film.refraction_angle == pytest.approx(expected)


def test_phase_difference_without_relative_phase_reversal():
    film = make_film(
        film_refractive_index=1.5,
        substrate_refractive_index=1.0,
    )

    assert film.phase_difference == pytest.approx(2.5 * math.pi)


def test_phase_difference_with_one_phase_reversal():
    film = make_film(
        film_refractive_index=1.5,
        substrate_refractive_index=2.0,
    )

    assert film.phase_difference == pytest.approx(1.5 * math.pi)


def test_reflected_and_transmitted_fractions_sum_to_one():
    film = make_film()

    assert (
        film.reflected_relative_intensity
        + film.transmitted_relative_intensity
    ) == pytest.approx(1.0)


def test_relative_intensities_are_bounded():
    film = make_film()

    assert 0.0 <= film.reflected_relative_intensity <= 1.0
    assert 0.0 <= film.transmitted_relative_intensity <= 1.0


def test_absolute_intensities_sum_to_incident_intensity():
    film = make_film(incident_intensity=100.0)

    assert film.reflected_intensity + film.transmitted_intensity == pytest.approx(
        100.0
    )


def test_zero_incident_intensity():
    film = make_film(incident_intensity=0.0)

    assert film.reflected_intensity == 0.0
    assert film.transmitted_intensity == 0.0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("wavelength", float("nan")),
        ("film_thickness", -1.0),
        ("film_thickness", float("inf")),
        ("film_refractive_index", 0.0),
        ("film_refractive_index", -1.0),
        ("surrounding_refractive_index", 0.0),
        ("substrate_refractive_index", float("nan")),
        ("incident_angle", math.pi / 2),
        ("incident_angle", -0.1),
        ("incident_intensity", -1.0),
        ("incident_intensity", float("inf")),
    ],
)
def test_invalid_inputs_are_rejected(field, value):
    parameters = {
        "wavelength": 500e-9,
        "film_thickness": 125e-9,
        "film_refractive_index": 1.5,
        "incident_angle": 0.0,
        "surrounding_refractive_index": 1.0,
        "substrate_refractive_index": 1.0,
        "incident_intensity": 1.0,
    }
    parameters[field] = value

    with pytest.raises(ValueError):
        ThinFilmInterference(**parameters)
