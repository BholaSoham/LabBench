
"""Plane harmonic acoustic pressure waves in an ideal fluid."""

import math
from labbench.core.validation import validate_finite


def _finite_result(name: str, value: float) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


def _positive(name: str, value: float) -> float:
    return validate_finite(
        name, value, minimum=0, strictly_greater=True
    )


def sound_speed(density: float, bulk_modulus: float) -> float:
    """Calculate acoustic wave speed in an ideal fluid (m/s)."""
    density = _positive("Density", density)
    bulk_modulus = _positive("Bulk modulus", bulk_modulus)

    return _finite_result(
        "Sound speed", math.sqrt(bulk_modulus / density)
    )


def acoustic_impedance(density: float, bulk_modulus: float) -> float:
    """Calculate characteristic acoustic impedance (Pa·s/m)."""
    density = _positive("Density", density)
    speed = sound_speed(density, bulk_modulus)

    return _finite_result("Acoustic impedance", density * speed)


def wavelength(density: float,bulk_modulus: float,frequency: float) -> float:
    """Calculate acoustic wavelength (m)."""
    frequency = _positive("Frequency", frequency)
    speed = sound_speed(density, bulk_modulus)

    return _finite_result("Wavelength", speed / frequency)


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


def pressure_variation(pressure_amplitude: float,density: float,bulk_modulus: float,frequency: float,position: float,time: float,phase: float = 0.0,direction: int = 1) -> float:
    """Calculate instantaneous acoustic pressure variation (Pa)."""
    state = _wave_state(
        pressure_amplitude, density, bulk_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Pressure variation",
        pressure_amplitude * math.sin(state["phase_angle"]),
    )


def particle_velocity(pressure_amplitude: float,density: float,bulk_modulus: float,frequency: float,position: float,time: float,phase: float = 0.0,direction: int = 1,) -> float:
    """Calculate fluid particle velocity (m/s)."""
    state = _wave_state(
        pressure_amplitude, density, bulk_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Particle velocity",
        direction * pressure_amplitude / state["impedance"]
        * math.sin(state["phase_angle"]),
    )


def particle_displacement(pressure_amplitude: float,density: float,bulk_modulus: float,frequency: float,position: float,time: float,phase: float = 0.0,direction: int = 1,) -> float:
    """Calculate fluid particle displacement (m)."""
    state = _wave_state(
        pressure_amplitude, density, bulk_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Particle displacement",
        direction * pressure_amplitude
        / (state["impedance"] * state["angular_frequency"])
        * math.cos(state["phase_angle"]),
    )


def particle_acceleration(pressure_amplitude: float,density: float,bulk_modulus: float,frequency: float,position: float,time: float,phase: float = 0.0,direction: int = 1,) -> float:
    """Calculate fluid particle acceleration (m/s²)."""
    state = _wave_state(
        pressure_amplitude, density, bulk_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Particle acceleration",
        -direction * state["angular_frequency"]
        * pressure_amplitude / state["impedance"]
        * math.cos(state["phase_angle"]),
    )


def instantaneous_intensity(pressure_amplitude: float,density: float,bulk_modulus: float,frequency: float,position: float,time: float,phase: float = 0.0,direction: int = 1,) -> float:
    """Calculate signed instantaneous acoustic intensity (W/m²)."""
    pressure = pressure_variation(
        pressure_amplitude, density, bulk_modulus, frequency,
        position, time, phase, direction,
    )
    velocity = particle_velocity(
        pressure_amplitude, density, bulk_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Instantaneous intensity", pressure * velocity
    )


def average_intensity(pressure_amplitude: float,density: float,bulk_modulus: float,) -> float:
    """Calculate time-averaged intensity of a sinusoidal plane wave (W/m²)."""
    pressure_amplitude = validate_finite(
        "Pressure amplitude", pressure_amplitude, minimum=0
    )
    impedance = acoustic_impedance(density, bulk_modulus)

    return _finite_result(
        "Average intensity",
        pressure_amplitude**2 / (2.0 * impedance),
    )


def _wave_state(pressure_amplitude: float,density: float,bulk_modulus: float,frequency: float,position: float,time: float,phase: float,direction: int,) -> dict[str, float]:
    """Validate wave inputs and calculate shared acoustic quantities."""
    pressure_amplitude = validate_finite(
        "Pressure amplitude", pressure_amplitude, minimum=0
    )
    position = validate_finite("Position", position)
    time = validate_finite("Time", time, minimum=0)
    phase = validate_finite("Initial phase", phase)

    if isinstance(direction, bool) or not isinstance(direction, int):
        raise ValueError("Direction must be an integer: +1 or -1.")
    if direction not in (-1, 1):
        raise ValueError("Direction must be either +1 or -1.")

    frequency = _positive("Frequency", frequency)
    speed = sound_speed(density, bulk_modulus)
    impedance = acoustic_impedance(density, bulk_modulus)
    wave_length = _finite_result("Wavelength", speed / frequency)
    k = _finite_result("Wave number", 2.0 * math.pi / wave_length)
    omega = _finite_result("Angular frequency", 2.0 * math.pi * frequency)

    phase_angle = _finite_result(
        "Wave phase",
        direction * k * position - omega * time + phase,
    )

    return {
        "sound_speed": speed,
        "impedance": impedance,
        "wavelength": wave_length,
        "wave_number": k,
        "angular_frequency": omega,
        "phase_angle": phase_angle,
    }
