
"""Geometry and propagation of ideal 2D plane and circular wavefronts."""

import math

from labbench.core.validation import validate_finite


def _validate_result(name: str, value: float) -> float:
    """Reject non-finite numerical results."""
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


def _validate_direction(direction: int) -> int:
    """Require a propagation direction of +1 or -1."""
    if isinstance(direction, bool) or not isinstance(direction, int):
        raise ValueError("Direction must be an integer: +1 or -1.")
    if direction not in (-1, 1):
        raise ValueError("Direction must be either +1 or -1.")
    return direction


def _validate_wavefront_index(index: int) -> int:
    """Require a non-negative integer wavefront index."""
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        raise ValueError("Wavefront index must be a non-negative integer.")
    return index


def wave_number(wavelength: float) -> float:
    """Return wave number in rad/m."""
    wavelength = validate_finite(
        "Wavelength", wavelength, minimum=0, strictly_greater=True
    )
    return _validate_result("Wave number", 2.0 * math.pi / wavelength)


def phase_velocity(frequency: float, wavelength: float) -> float:
    """Return the magnitude of phase velocity in m/s."""
    frequency = validate_finite(
        "Frequency", frequency, minimum=0, strictly_greater=True
    )
    wavelength = validate_finite(
        "Wavelength", wavelength, minimum=0, strictly_greater=True
    )
    return _validate_result("Phase velocity", frequency * wavelength)


def angular_frequency(frequency: float) -> float:
    """Return angular frequency in rad/s."""
    frequency = validate_finite(
        "Frequency", frequency, minimum=0, strictly_greater=True
    )
    return _validate_result("Angular frequency", 2.0 * math.pi * frequency)


def wavefront_spacing(wavelength: float) -> float:
    """Return perpendicular spacing between successive wavefronts in metres."""
    return validate_finite(
        "Wavelength", wavelength, minimum=0, strictly_greater=True
    )


def plane_wavefront_offset(
    wavelength: float,
    frequency: float,
    time: float,
    wavefront_index: int = 0,
    phase: float = 0.0,
) -> float:
    """
    Return signed perpendicular offset of a plane wavefront from its origin.

    The wavefront is defined by:
        k*s - omega*t + phase = 2*pi*wavefront_index

    Positive offset is measured along the selected propagation normal.
    """
    wavelength = validate_finite(
        "Wavelength", wavelength, minimum=0, strictly_greater=True
    )
    speed = phase_velocity(frequency, wavelength)
    time = validate_finite("Time", time, minimum=0)
    phase = validate_finite("Initial phase", phase)
    wavefront_index = _validate_wavefront_index(wavefront_index)

    offset = (
        speed * time
        + wavefront_index * wavelength
        - phase * wavelength / (2.0 * math.pi)
    )
    return _validate_result("Plane wavefront offset", offset)


def plane_wavefront_point(
    wavelength: float,
    frequency: float,
    time: float,
    propagation_angle: float,
    origin_x: float = 0.0,
    origin_y: float = 0.0,
    wavefront_index: int = 0,
    phase: float = 0.0,
    direction: int = 1,
    tangential_offset: float = 0.0,
) -> tuple[float, float]:
    """
    Return a point on a plane wavefront.

    The propagation angle is measured counterclockwise from +x.
    Tangential offset selects a point along the wavefront line.
    """
    direction = _validate_direction(direction)
    angle = validate_finite("Propagation angle", propagation_angle)
    origin_x = validate_finite("Origin x", origin_x)
    origin_y = validate_finite("Origin y", origin_y)
    tangential_offset = validate_finite(
        "Tangential offset", tangential_offset
    )

    normal_offset = plane_wavefront_offset(
        wavelength,
        frequency,
        time,
        wavefront_index,
        phase,
    )

    nx = direction * math.cos(angle)
    ny = direction * math.sin(angle)

    # A unit tangent perpendicular to the propagation normal.
    tx = -ny
    ty = nx

    x = origin_x + normal_offset * nx + tangential_offset * tx
    y = origin_y + normal_offset * ny + tangential_offset * ty

    return (
        _validate_result("Wavefront point x", x),
        _validate_result("Wavefront point y", y),
    )


def circular_wavefront_radius(
    wavelength: float,
    frequency: float,
    time: float,
    wavefront_index: int = 0,
    phase: float = 0.0,
) -> float:
    """
    Return the radius of an outward circular wavefront in metres.

    Index zero identifies the wavefront whose initial phase corresponds
    to the source origin. A negative radius is physically invalid.
    """
    radius = plane_wavefront_offset(
        wavelength,
        frequency,
        time,
        wavefront_index,
        phase,
    )

    if radius < 0.0:
        raise ValueError(
            "The selected circular wavefront has a negative radius."
        )

    return radius


def circular_wavefront_point(
    wavelength: float,
    frequency: float,
    time: float,
    angle: float,
    origin_x: float = 0.0,
    origin_y: float = 0.0,
    wavefront_index: int = 0,
    phase: float = 0.0,
) -> tuple[float, float]:
    """Return a point on a circular wavefront at the supplied polar angle."""
    angle = validate_finite("Polar angle", angle)
    origin_x = validate_finite("Origin x", origin_x)
    origin_y = validate_finite("Origin y", origin_y)

    radius = circular_wavefront_radius(
        wavelength,
        frequency,
        time,
        wavefront_index,
        phase,
    )

    x = origin_x + radius * math.cos(angle)
    y = origin_y + radius * math.sin(angle)

    return (
        _validate_result("Circular wavefront point x", x),
        _validate_result("Circular wavefront point y", y),
    )


def circular_wavefront_points(
    wavelength: float,
    frequency: float,
    time: float,
    origin_x: float = 0.0,
    origin_y: float = 0.0,
    wavefront_index: int = 0,
    phase: float = 0.0,
    sample_count: int = 64,
) -> tuple[tuple[float, float], ...]:
    """Return evenly spaced points around a circular wavefront."""
    if (
        isinstance(sample_count, bool)
        or not isinstance(sample_count, int)
        or sample_count < 3
    ):
        raise ValueError("Sample count must be an integer of at least 3.")

    return tuple(
        circular_wavefront_point(
            wavelength=wavelength,
            frequency=frequency,
            time=time,
            angle=2.0 * math.pi * index / sample_count,
            origin_x=origin_x,
            origin_y=origin_y,
            wavefront_index=wavefront_index,
            phase=phase,
        )
        for index in range(sample_count)
    )
