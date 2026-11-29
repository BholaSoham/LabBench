
"""Tests for sound-wave properties and propagation."""

import math

import pytest

from labbench.laboratories.waves.mechanical import sound


DENSITY = 1.2
BULK_MODULUS = 141178.8
FREQUENCY = 400.0
PRESSURE_AMPLITUDE = 2.0
SPEED = 343.0
IMPEDANCE = 411.6
WAVELENGTH = 343.0 / 400.0


def test_sound_speed():
    assert sound.sound_speed(
        DENSITY, BULK_MODULUS
    ) == pytest.approx(SPEED)


def test_period():
    assert sound.period(FREQUENCY) == pytest.approx(1 / FREQUENCY)


def test_wavelength():
    assert sound.wavelength(
        DENSITY, BULK_MODULUS, FREQUENCY
    ) == pytest.approx(WAVELENGTH)


def test_wave_number():
    assert sound.wave_number(WAVELENGTH) == pytest.approx(
        2 * math.pi / WAVELENGTH
    )


def test_angular_frequency():
    assert sound.angular_frequency(FREQUENCY) == pytest.approx(
        2 * math.pi * FREQUENCY
    )


def test_acoustic_impedance():
    assert sound.acoustic_impedance(
        DENSITY, BULK_MODULUS
    ) == pytest.approx(IMPEDANCE)


def test_rms_pressure():
    assert sound.rms_pressure(PRESSURE_AMPLITUDE) == pytest.approx(
        PRESSURE_AMPLITUDE / math.sqrt(2)
    )


def test_particle_velocity_amplitude():
    assert sound.particle_velocity_amplitude(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS
    ) == pytest.approx(PRESSURE_AMPLITUDE / IMPEDANCE)


def test_particle_displacement_amplitude():
    expected = PRESSURE_AMPLITUDE / (
        IMPEDANCE * 2 * math.pi * FREQUENCY
    )
    assert sound.particle_displacement_amplitude(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS, FREQUENCY
    ) == pytest.approx(expected)


def test_average_intensity():
    assert sound.average_intensity(
        PRESSURE_AMPLITUDE, DENSITY, BULK_MODULUS
    ) == pytest.approx(PRESSURE_AMPLITUDE**2 / (2 * IMPEDANCE))


def test_acoustic_power():
    assert sound.acoustic_power(2.0, 3.0) == pytest.approx(6.0)


def test_spherical_intensity():
    result = sound.spherical_intensity(12.0, 2.0)
    assert result == pytest.approx(12.0 / (16.0 * math.pi))


def test_spherical_intensity_inverse_square_law():
    near = sound.spherical_intensity(12.0, 2.0)
    far = sound.spherical_intensity(12.0, 4.0)
    assert near / far == pytest.approx(4.0)


def test_intensity_level():
    assert sound.intensity_level(1e-12) == pytest.approx(0.0)


def test_sound_pressure_level():
    assert sound.sound_pressure_level(20e-6) == pytest.approx(0.0)


def test_spherical_pressure_amplitude():
    power = 10.0
    distance = 2.0
    intensity = power / (4 * math.pi * distance**2)
    expected = math.sqrt(2 * intensity * IMPEDANCE)

    assert sound.spherical_pressure_amplitude(
        power, distance, DENSITY, BULK_MODULUS
    ) == pytest.approx(expected)


def test_zero_pressure_gives_zero_intensity():
    assert sound.average_intensity(
        0.0, DENSITY, BULK_MODULUS
    ) == 0.0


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
def test_invalid_medium_properties(density, modulus):
    with pytest.raises(ValueError):
        sound.sound_speed(density, modulus)


@pytest.mark.parametrize("frequency", [0, -1, float("nan"), True])
def test_invalid_frequency(frequency):
    with pytest.raises(ValueError):
        sound.period(frequency)


@pytest.mark.parametrize("amplitude", [-1, float("nan"), float("inf"), True])
def test_invalid_pressure_amplitude(amplitude):
    with pytest.raises(ValueError):
        sound.rms_pressure(amplitude)


@pytest.mark.parametrize("distance", [0, -1, float("nan"), float("inf")])
def test_invalid_spherical_distance(distance):
    with pytest.raises(ValueError):
        sound.spherical_intensity(1.0, distance)


@pytest.mark.parametrize(
    "intensity, reference",
    [
        (0, 1e-12),
        (-1, 1e-12),
        (1e-12, 0),
        (1e-12, -1),
        (float("nan"), 1e-12),
    ],
)
def test_invalid_intensity_level_inputs(intensity, reference):
    with pytest.raises(ValueError):
        sound.intensity_level(intensity, reference)


@pytest.mark.parametrize(
    "pressure, reference",
    [
        (0, 20e-6),
        (-1, 20e-6),
        (20e-6, 0),
        (20e-6, -1),
        (float("nan"), 20e-6),
    ],
)
def test_invalid_sound_pressure_level_inputs(pressure, reference):
    with pytest.raises(ValueError):
        sound.sound_pressure_level(pressure, reference)
