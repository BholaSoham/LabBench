
"""Sound-wave properties and propagation in an ideal fluid."""

import math
from labbench.core.validation import validate_finite


REFERENCE_PRESSURE_AIR = 20e-6


def _positive(name: str, value: float) -> float:
    return validate_finite(
        name, value, minimum=0, strictly_greater=True
    )


def _finite_result(name: str, value: float) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


def sound_speed(density: float, bulk_modulus: float) -> float:
    """Calculate sound speed in an ideal fluid (m/s)."""
    density = _positive("Density", density)
    bulk_modulus = _positive("Bulk modulus", bulk_modulus)
    return _finite_result(
        "Sound speed", math.sqrt(bulk_modulus / density)
    )


def period(frequency: float) -> float:
    """Calculate sound-wave period (s)."""
    frequency = _positive("Frequency", frequency)
    return _finite_result("Period", 1.0 / frequency)


def wavelength(
    density: float,
    bulk_modulus: float,
    frequency: float,
) -> float:
    """Calculate sound wavelength (m)."""
    frequency = _positive("Frequency", frequency)
    return _finite_result(
        "Wavelength", sound_speed(density, bulk_modulus) / frequency
    )


def wave_number(wavelength_value: float) -> float:
    """Calculate angular wave number (rad/m)."""
    wavelength_value = _positive("Wavelength", wavelength_value)
    return _finite_result(
        "Wave number", 2.0 * math.pi / wavelength_value
    )


def angular_frequency(frequency: float) -> float:
    """Calculate angular frequency (rad/s)."""
    frequency = _positive("Frequency", frequency)
    return _finite_result(
        "Angular frequency", 2.0 * math.pi * frequency
    )


def acoustic_impedance(density: float, bulk_modulus: float) -> float:
    """Calculate characteristic acoustic impedance (Pa·s/m)."""
    density = _positive("Density", density)
    return _finite_result(
        "Acoustic impedance",
        density * sound_speed(density, bulk_modulus),
    )


def rms_pressure(pressure_amplitude: float) -> float:
    """Calculate RMS pressure for a sinusoidal sound wave (Pa)."""
    pressure_amplitude = validate_finite(
        "Pressure amplitude", pressure_amplitude, minimum=0
    )
    return _finite_result(
        "RMS pressure", pressure_amplitude / math.sqrt(2.0)
    )


def particle_velocity_amplitude(
    pressure_amplitude: float,
    density: float,
    bulk_modulus: float,
) -> float:
    """Calculate peak fluid particle velocity (m/s)."""
    pressure_amplitude = validate_finite(
        "Pressure amplitude", pressure_amplitude, minimum=0
    )
    impedance = acoustic_impedance(density, bulk_modulus)
    return _finite_result(
        "Particle velocity amplitude", pressure_amplitude / impedance
    )


def particle_displacement_amplitude(
    pressure_amplitude: float,
    density: float,
    bulk_modulus: float,
    frequency: float,
) -> float:
    """Calculate peak fluid particle displacement (m)."""
    omega = angular_frequency(frequency)
    velocity = particle_velocity_amplitude(
        pressure_amplitude, density, bulk_modulus
    )
    return _finite_result(
        "Particle displacement amplitude", velocity / omega
    )


def average_intensity(
    pressure_amplitude: float,
    density: float,
    bulk_modulus: float,
) -> float:
    """Calculate average plane-wave intensity (W/m²)."""
    pressure_amplitude = validate_finite(
        "Pressure amplitude", pressure_amplitude, minimum=0
    )
    impedance = acoustic_impedance(density, bulk_modulus)
    return _finite_result(
        "Average intensity",
        pressure_amplitude**2 / (2.0 * impedance),
    )


def acoustic_power(
    intensity: float,
    area: float,
) -> float:
    """Calculate acoustic power crossing an area (W)."""
    intensity = validate_finite("Intensity", intensity, minimum=0)
    area = validate_finite("Area", area, minimum=0)
    return _finite_result("Acoustic power", intensity * area)


def spherical_intensity(power: float, distance: float) -> float:
    """Calculate ideal spherical-wave intensity at distance r (W/m²)."""
    power = validate_finite("Acoustic power", power, minimum=0)
    distance = _positive("Distance", distance)
    return _finite_result(
        "Spherical intensity",
        power / (4.0 * math.pi * distance**2),
    )


def intensity_level(intensity: float, reference_intensity: float = 1e-12) -> float:
    """Calculate sound intensity level in decibels (dB re 1 pW/m²)."""
    intensity = _positive("Intensity", intensity)
    reference_intensity = _positive(
        "Reference intensity", reference_intensity
    )
    return _finite_result(
        "Intensity level",
        10.0 * math.log10(intensity / reference_intensity),
    )


def sound_pressure_level(
    pressure: float,
    reference_pressure: float = REFERENCE_PRESSURE_AIR,
) -> float:
    """Calculate RMS sound-pressure level in decibels."""
    pressure = _positive("RMS pressure", pressure)
    reference_pressure = _positive(
        "Reference pressure", reference_pressure
    )
    return _finite_result(
        "Sound pressure level",
        20.0 * math.log10(pressure / reference_pressure),
    )


def spherical_pressure_amplitude(
    power: float,
    distance: float,
    density: float,
    bulk_modulus: float,
) -> float:
    """Estimate peak pressure amplitude for an ideal spherical wave (Pa)."""
    intensity = spherical_intensity(power, distance)
    impedance = acoustic_impedance(density, bulk_modulus)
    return _finite_result(
        "Spherical pressure amplitude",
        math.sqrt(2.0 * intensity * impedance),
    )
