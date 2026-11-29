
"""Tests for plane harmonic acoustic pressure waves."""

import math
import pytest
from labbench.laboratories.waves.mechanical import acoustic_pressure


DENSITY = 1000.0
BULK_MODULUS = 2.25e9
FREQUENCY = 150.0
PRESSURE_AMPLITUDE = 3000.0
SPEED = 1500.0
IMPEDANCE = 1.5e6
WAVELENGTH = 10.0


def test_sound_speed():
    assert acoustic_pressure.sound_speed(
        DENSITY, BULK_MODULUS
    ) == pytest.approx(SPEED)


def test_acoustic_impedance():
    assert acoustic_pressure.acoustic_impedance(
        DENSITY, BULK_MODULUS
    ) == pytest.approx(IMPEDANCE)


def test_wavelength():
    assert acoustic_pressure.wavelength(
        DENSITY, BULK_MODULUS, FREQUENCY
    ) == pytest.approx(WAVELENGTH)


def test_wave_number():
    assert acoustic_pressure.wave_number(WAVELENGTH) == pytest.approx(
        2 * math.pi / WAVELENGTH
    )


def test_angular_frequency():
    assert acoustic_pressure.angular_frequency(FREQUENCY) == pytest.approx(
        2 * math.pi * FREQUENCY
    )


def test_pressure_variation_at_zero_phase():
    assert acoustic_pressure.pressure_variation(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
        FREQUENCY, 0.0, 0.0,
    ) == pytest.approx(0.0, abs=1e-10)


def test_pressure_variation_at_quarter_cycle():
    result = acoustic_pressure.pressure_variation(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
        FREQUENCY, 0.0, 1 / (4 * FREQUENCY),
    )
    assert result == pytest.approx(-PRESSURE_AMPLITUDE)


def test_particle_velocity_is_in_phase_with_pressure():
    pressure = acoustic_pressure.pressure_variation(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
        FREQUENCY, 0.0, 1 / (4 * FREQUENCY),
    )
    velocity = acoustic_pressure.particle_velocity(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
        FREQUENCY, 0.0, 1 / (4 * FREQUENCY),
    )
    assert velocity == pytest.approx(pressure / IMPEDANCE)


def test_particle_displacement_amplitude():
    result = acoustic_pressure.particle_displacement(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
        FREQUENCY, 0.0, 0.0,
    )
    expected = PRESSURE_AMPLITUDE / (
        IMPEDANCE * 2 * math.pi * FREQUENCY
    )
    assert result == pytest.approx(expected)


def test_particle_acceleration_at_zero_phase():
    result = acoustic_pressure.particle_acceleration(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
        FREQUENCY, 0.0, 0.0,
    )
    expected = -2 * math.pi * FREQUENCY * PRESSURE_AMPLITUDE / IMPEDANCE
    assert result == pytest.approx(expected)


def test_instantaneous_intensity_is_pressure_times_velocity():
    args = (
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
        FREQUENCY, 0.0, 1 / (4 * FREQUENCY),
    )
    pressure = acoustic_pressure.pressure_variation(*args)
    velocity = acoustic_pressure.particle_velocity(*args)

    assert acoustic_pressure.instantaneous_intensity(
        *args
    ) == pytest.approx(pressure * velocity)


def test_average_intensity():
    result = acoustic_pressure.average_intensity(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS
    )
    assert result == pytest.approx(
        PRESSURE_AMPLITUDE**2 / (2 * IMPEDANCE)
    )


def test_average_intensity_is_nonnegative():
    assert acoustic_pressure.average_intensity(
        0.0, DENSITY, BULK_MODULUS
    ) == 0.0


def test_negative_direction_reverses_particle_velocity():
    positive = acoustic_pressure.particle_velocity(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
        FREQUENCY, 0.0, 0.0, direction=1,
    )
    negative = acoustic_pressure.particle_velocity(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
        FREQUENCY, 0.0, 0.0, direction=-1,
    )
    assert negative == pytest.approx(-positive)


@pytest.mark.parametrize(
    "density, modulus",
    [
        (0, BULK_MODULUS),
        (-1, BULK_MODULUS),
        (DENSITY, 0),
        (DENSITY, -1),
        (True, BULK_MODULUS),
        (DENSITY, float("inf")),
    ],
)
def test_invalid_fluid_properties(density, modulus):
    with pytest.raises(ValueError):
        acoustic_pressure.sound_speed(density, modulus)


@pytest.mark.parametrize("frequency", [0, -1, float("nan"), True])
def test_invalid_frequency(frequency):
    with pytest.raises(ValueError):
        acoustic_pressure.wavelength(
            DENSITY, BULK_MODULUS, frequency
        )


@pytest.mark.parametrize("direction", [0, 2, -2, True, 1.0])
def test_invalid_direction(direction):
    with pytest.raises(ValueError):
        acoustic_pressure.pressure_variation(
            PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
            FREQUENCY, 0.0, 0.0, direction=direction,
        )


@pytest.mark.parametrize("time", [-1, float("nan"), float("inf")])
def test_invalid_time(time):
    with pytest.raises(ValueError):
        acoustic_pressure.pressure_variation(
            PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS,
            FREQUENCY, 0.0, time,
        )


def test_zero_pressure_amplitude_produces_zero_wave_state():
    for function in (
        acoustic_pressure.pressure_variation,
        acoustic_pressure.particle_displacement,
        acoustic_pressure.particle_velocity,
        acoustic_pressure.particle_acceleration,
        acoustic_pressure.instantaneous_intensity,
    ):
        assert function(
            0.0, DENSITY, BULK_MODULUS,
            FREQUENCY, 1.0, 0.5,
        ) == pytest.approx(0.0)
