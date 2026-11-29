
"""Tests for longitudinal waves in ideal elastic media."""

import math
import pytest
from labbench.laboratories.waves.mechanical import elastic_media


DENSITY = 1000.0
YOUNGS_MODULUS = 4.0e9
AMPLITUDE = 0.01
FREQUENCY = 100.0
SPEED = 2000.0
WAVELENGTH = 20.0


def test_wave_speed():
    assert elastic_media.wave_speed(DENSITY, YOUNGS_MODULUS) == SPEED


def test_wavelength():
    assert elastic_media.wavelength(
        DENSITY, YOUNGS_MODULUS, FREQUENCY
    ) == WAVELENGTH


def test_wave_number():
    assert elastic_media.wave_number(WAVELENGTH) == pytest.approx(
        2 * math.pi / WAVELENGTH
    )


def test_angular_frequency():
    assert elastic_media.angular_frequency(FREQUENCY) == pytest.approx(
        2 * math.pi * FREQUENCY
    )


def test_displacement_at_zero_phase():
    assert elastic_media.displacement(
        AMPLITUDE, DENSITY, YOUNGS_MODULUS,
        FREQUENCY, 0.0, 0.0,
    ) == pytest.approx(0.0, abs=1e-12)


def test_displacement_at_quarter_cycle():
    result = elastic_media.displacement(
        AMPLITUDE, DENSITY, YOUNGS_MODULUS,
        FREQUENCY, 0.0, 1 / (4 * FREQUENCY),
    )
    assert result == pytest.approx(-AMPLITUDE)


def test_particle_velocity_at_zero_phase():
    result = elastic_media.particle_velocity(
        AMPLITUDE, DENSITY, YOUNGS_MODULUS,
        FREQUENCY, 0.0, 0.0,
    )
    assert result == pytest.approx(
        -2 * math.pi * FREQUENCY * AMPLITUDE
    )


def test_particle_acceleration_at_zero_phase():
    result = elastic_media.particle_acceleration(
        AMPLITUDE, DENSITY, YOUNGS_MODULUS,
        FREQUENCY, 0.0, 0.0,
    )
    assert result == pytest.approx(0.0, abs=1e-10)


def test_strain_at_zero_phase():
    result = elastic_media.strain(
        AMPLITUDE, DENSITY, YOUNGS_MODULUS,
        FREQUENCY, 0.0, 0.0,
    )
    assert result == pytest.approx(
        (2 * math.pi / WAVELENGTH) * AMPLITUDE
    )


def test_stress_equals_youngs_modulus_times_strain():
    result_strain = elastic_media.strain(
        AMPLITUDE, DENSITY, YOUNGS_MODULUS,
        FREQUENCY, 0.0, 0.0,
    )
    result_stress = elastic_media.stress(
        AMPLITUDE, DENSITY, YOUNGS_MODULUS,
        FREQUENCY, 0.0, 0.0,
    )
    assert result_stress == pytest.approx(
        YOUNGS_MODULUS * result_strain
    )


def test_energy_density_is_nonnegative_and_balanced():
    result = elastic_media.energy_density(
        AMPLITUDE, DENSITY, YOUNGS_MODULUS,
        FREQUENCY, 0.0, 0.0,
    )
    assert result["kinetic"] >= 0
    assert result["elastic_potential"] >= 0
    assert result["total"] == pytest.approx(
        result["kinetic"] + result["elastic_potential"]
    )
    assert result["kinetic"] == pytest.approx(
        result["elastic_potential"]
    )


def test_energy_density_varies_with_phase():
    result = elastic_media.energy_density(
        AMPLITUDE, DENSITY, YOUNGS_MODULUS,
        FREQUENCY, 0.0, 0.0,
    )
    assert result["kinetic"] > 0
    assert result["elastic_potential"] > 0


@pytest.mark.parametrize(
    "density, modulus",
    [
        (0, YOUNGS_MODULUS),
        (-1, YOUNGS_MODULUS),
        (DENSITY, 0),
        (DENSITY, -1),
        (True, YOUNGS_MODULUS),
        (DENSITY, float("inf")),
    ],
)
def test_invalid_material_properties(density, modulus):
    with pytest.raises(ValueError):
        elastic_media.wave_speed(density, modulus)


@pytest.mark.parametrize("frequency", [0, -1, float("nan"), True])
def test_invalid_frequency(frequency):
    with pytest.raises(ValueError):
        elastic_media.wavelength(
            DENSITY, YOUNGS_MODULUS, frequency
        )


@pytest.mark.parametrize("direction", [0, 2, -2, True, 1.0])
def test_invalid_direction(direction):
    with pytest.raises(ValueError):
        elastic_media.displacement(
            AMPLITUDE, DENSITY, YOUNGS_MODULUS,
            FREQUENCY, 0.0, 0.0, direction=direction,
        )


@pytest.mark.parametrize("time", [-1, float("nan"), float("inf")])
def test_invalid_time(time):
    with pytest.raises(ValueError):
        elastic_media.displacement(
            AMPLITUDE, DENSITY, YOUNGS_MODULUS,
            FREQUENCY, 0.0, time,
        )


def test_zero_amplitude_produces_zero_wave_state():
    for function in (
        elastic_media.displacement,
        elastic_media.particle_velocity,
        elastic_media.particle_acceleration,
        elastic_media.strain,
        elastic_media.stress,
    ):
        assert function(
            0.0, DENSITY, YOUNGS_MODULUS,
            FREQUENCY, 1.0, 0.5,
        ) == pytest.approx(0.0)
