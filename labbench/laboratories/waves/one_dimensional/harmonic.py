
"""One-dimensional harmonic transverse waves on an ideal string."""

import math
from labbench.core.validation import validate_finite


def _validate_finite_result(name: str, value: float) -> float:
    """Reject non-finite results produced by numerical calculations."""
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


def wave_number(wavelength: float) -> float:
    """Calculate the angular wave number in rad/m."""
    wavelength = validate_finite(
        "Wavelength",
        wavelength,
        minimum=0, 
        strictly_greater=True
    )

    result = 2.0 * math.pi / wavelength
    return _validate_finite_result("Wave number", result)


def angular_frequency(frequency: float) -> float:
    """Calculate angular frequency in rad/s."""

    frequency = validate_finite(
        "Frequency", 
        frequency, 
        minimum=0, 
        strictly_greater=True
    )

    result = 2.0 * math.pi * frequency
    return _validate_finite_result("Angular frequency", result)


def phase_velocity(frequency: float, wavelength: float) -> float:
    """Calculate the magnitude of phase velocity in m/s."""

    frequency = validate_finite(
        "Frequency", 
        frequency, 
        minimum=0, 
        strictly_greater=True
    )
    wavelength = validate_finite(
        "Wavelength", 
        wavelength, 
        minimum=0, 
        strictly_greater=True
    )

    result = frequency * wavelength
    return _validate_finite_result("Phase velocity", result)


def transverse_displacement(amplitude: float, wavelength: float, frequency: float, position: float, time: float, phase: float = 0.0, direction: int = 1) -> float:
    """
    Calculate transverse displacement of an ideal string.

    Direction:
        +1: Propagation along the positive x-axis.
        -1: Propagation along the negative x-axis.

    Returns:
        Transverse displacement in metres.
    """

    amplitude = validate_finite("Amplitude", amplitude, minimum=0)
    wavelength = validate_finite(
        "Wavelength", 
        wavelength, 
        minimum=0, 
        strictly_greater=True
    )
    frequency = validate_finite(
        "Frequency", 
        frequency, 
        minimum=0, 
        strictly_greater=True
    )
    position = validate_finite("Position", position)
    time = validate_finite("Time", time, minimum=0)
    phase = validate_finite("Initial phase", phase)

    if isinstance(direction, bool) or not isinstance(direction, int):
        raise ValueError("Direction must be an integer: +1 or -1.")

    if direction not in (-1, 1):
        raise ValueError("Direction must be either +1 or -1.")

    k = wave_number(wavelength)
    omega = angular_frequency(frequency)
    spatial_phase = direction * k * position
    temporal_phase = omega * time

    phase_angle = _validate_finite_result(
        "Wave phase",
        spatial_phase - temporal_phase + phase,
    )

    displacement = amplitude * math.sin(phase_angle)

    return _validate_finite_result("Transverse displacement", displacement)
