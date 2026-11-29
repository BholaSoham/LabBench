"""Two-dimensional plane and circular harmonic wave fields."""

import math
from labbench.core.validation import validate_finite


def _validate_result(name: str, value: float) -> float:
    """Reject non-finite numerical results."""
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


def wave_number(wavelength: float) -> float:
    """Return angular wave number in rad/m."""
    wavelength = validate_finite(
        "Wavelength", wavelength, minimum=0, strictly_greater=True
    )
    return _validate_result("Wave number", 2.0 * math.pi / wavelength)


def angular_frequency(frequency: float) -> float:
    """Return angular frequency in rad/s."""
    frequency = validate_finite(
        "Frequency", frequency, minimum=0, strictly_greater=True
    )
    return _validate_result("Angular frequency", 2.0 * math.pi * frequency)


def phase_velocity(frequency: float, wavelength: float) -> float:
    """Return phase velocity magnitude in m/s."""
    frequency = validate_finite(
        "Frequency", frequency, minimum=0, strictly_greater=True
    )
    wavelength = validate_finite(
        "Wavelength", wavelength, minimum=0, strictly_greater=True
    )
    return _validate_result("Phase velocity", frequency * wavelength)


def wave_vector_components(
    wavelength: float,
    propagation_angle: float,
    direction: int = 1,
) -> tuple[float, float]:
    """
    Return (kx, ky) in rad/m.

    The propagation angle is measured counterclockwise from +x.
    Direction +1 means propagation along the specified angle.
    Direction -1 means propagation in the opposite direction.
    """
    k = wave_number(wavelength)
    angle = validate_finite("Propagation angle", propagation_angle)

    if isinstance(direction, bool) or not isinstance(direction, int):
        raise ValueError("Direction must be an integer: +1 or -1.")
    if direction not in (-1, 1):
        raise ValueError("Direction must be either +1 or -1.")

    kx = direction * k * math.cos(angle)
    ky = direction * k * math.sin(angle)

    return (
        _validate_result("Wave-vector x component", kx),
        _validate_result("Wave-vector y component", ky),
    )


def plane_wave_phase(
    wavelength: float,
    frequency: float,
    x: float,
    y: float,
    time: float,
    propagation_angle: float = 0.0,
    phase: float = 0.0,
    direction: int = 1,
) -> float:
    """Calculate the instantaneous phase of a 2D plane wave in radians."""
    x = validate_finite("X position", x)
    y = validate_finite("Y position", y)
    time = validate_finite("Time", time, minimum=0)
    phase = validate_finite("Initial phase", phase)

    kx, ky = wave_vector_components(
        wavelength, propagation_angle, direction
    )
    omega = angular_frequency(frequency)

    result = kx * x + ky * y - omega * time + phase
    return _validate_result("Plane wave phase", result)


def plane_wave_displacement(
    amplitude: float,
    wavelength: float,
    frequency: float,
    x: float,
    y: float,
    time: float,
    propagation_angle: float = 0.0,
    phase: float = 0.0,
    direction: int = 1,
) -> float:
    """
    Calculate scalar displacement of an ideal 2D plane harmonic wave.

    The displacement is:
        u(x, y, t) = A sin(kx*x + ky*y - omega*t + phase)

    Amplitude is constant throughout the ideal plane wave field.
    """
    amplitude = validate_finite("Amplitude", amplitude, minimum=0)

    angle = plane_wave_phase(
        wavelength=wavelength,
        frequency=frequency,
        x=x,
        y=y,
        time=time,
        propagation_angle=propagation_angle,
        phase=phase,
        direction=direction,
    )

    return _validate_result(
        "Plane wave displacement", amplitude * math.sin(angle)
    )


def circular_wave_phase(
    wavelength: float,
    frequency: float,
    x: float,
    y: float,
    time: float,
    source_x: float = 0.0,
    source_y: float = 0.0,
    phase: float = 0.0,
    direction: int = 1,
) -> float:
    """Calculate phase of a circular wave centred on a point source."""
    x = validate_finite("X position", x)
    y = validate_finite("Y position", y)
    source_x = validate_finite("Source X position", source_x)
    source_y = validate_finite("Source Y position", source_y)
    time = validate_finite("Time", time, minimum=0)
    phase = validate_finite("Initial phase", phase)

    if isinstance(direction, bool) or not isinstance(direction, int):
        raise ValueError("Direction must be an integer: +1 or -1.")
    if direction not in (-1, 1):
        raise ValueError("Direction must be either +1 or -1.")

    radius = math.hypot(x - source_x, y - source_y)
    if radius == 0.0:
        raise ValueError("Circular wave phase is undefined at the source.")

    k = wave_number(wavelength)
    omega = angular_frequency(frequency)

    result = direction * k * radius - omega * time + phase
    return _validate_result("Circular wave phase", result)


def circular_wave_displacement(
    amplitude: float,
    wavelength: float,
    frequency: float,
    x: float,
    y: float,
    time: float,
    source_x: float = 0.0,
    source_y: float = 0.0,
    phase: float = 0.0,
    direction: int = 1,
    reference_radius: float = 1.0,
) -> float:
    """
    Calculate displacement of an ideal cylindrical/circular harmonic wave.

    Amplitude is specified at reference_radius and follows:
        A(r) = A_reference * sqrt(reference_radius / r)

    This is an ideal far-field cylindrical spreading approximation.
    The source point itself is excluded.
    """
    amplitude = validate_finite("Amplitude", amplitude, minimum=0)
    reference_radius = validate_finite(
        "Reference radius", reference_radius,
        minimum=0, strictly_greater=True
    )

    x = validate_finite("X position", x)
    y = validate_finite("Y position", y)
    source_x = validate_finite("Source X position", source_x)
    source_y = validate_finite("Source Y position", source_y)

    radius = math.hypot(x - source_x, y - source_y)
    if radius == 0.0:
        raise ValueError("Circular wave displacement is undefined at the source.")

    angle = circular_wave_phase(
        wavelength=wavelength,
        frequency=frequency,
        x=x,
        y=y,
        time=time,
        source_x=source_x,
        source_y=source_y,
        phase=phase,
        direction=direction,
    )

    radial_amplitude = amplitude * math.sqrt(reference_radius / radius)

    return _validate_result(
        "Circular wave displacement",
        radial_amplitude * math.sin(angle),
    )