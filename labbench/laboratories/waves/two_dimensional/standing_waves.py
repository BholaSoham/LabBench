
"""Standing-wave modes of an ideal rectangular membrane."""

import math

from labbench.core.validation import validate_finite


def _validate_result(name: str, value: float) -> float:
    """Reject non-finite numerical results."""
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


def _validate_mode_number(name: str, value: int) -> int:
    """Require a positive integer mode number."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer.")
    return value


def membrane_wave_speed(
    tension: float,
    surface_density: float,
) -> float:
    """Return transverse wave speed on a uniformly tensioned membrane."""
    tension = validate_finite(
        "Membrane tension", tension, minimum=0, strictly_greater=True
    )
    surface_density = validate_finite(
        "Surface density",
        surface_density,
        minimum=0,
        strictly_greater=True,
    )

    return _validate_result(
        "Membrane wave speed",
        math.sqrt(tension / surface_density),
    )


def modal_wave_numbers(
    length_x: float,
    length_y: float,
    mode_m: int,
    mode_n: int,
) -> tuple[float, float, float]:
    """Return (kx, ky, total modal wave number) in rad/m."""
    length_x = validate_finite(
        "Membrane length x", length_x, minimum=0, strictly_greater=True
    )
    length_y = validate_finite(
        "Membrane length y", length_y, minimum=0, strictly_greater=True
    )
    mode_m = _validate_mode_number("Mode m", mode_m)
    mode_n = _validate_mode_number("Mode n", mode_n)

    kx = mode_m * math.pi / length_x
    ky = mode_n * math.pi / length_y
    total = math.hypot(kx, ky)

    return (
        _validate_result("Modal wave number x", kx),
        _validate_result("Modal wave number y", ky),
        _validate_result("Total modal wave number", total),
    )


def natural_angular_frequency(
    tension: float,
    surface_density: float,
    length_x: float,
    length_y: float,
    mode_m: int,
    mode_n: int,
) -> float:
    """Return the angular natural frequency of a rectangular membrane mode."""
    speed = membrane_wave_speed(tension, surface_density)
    _, _, wave_number = modal_wave_numbers(
        length_x, length_y, mode_m, mode_n
    )

    return _validate_result(
        "Natural angular frequency",
        speed * wave_number,
    )


def natural_frequency(
    tension: float,
    surface_density: float,
    length_x: float,
    length_y: float,
    mode_m: int,
    mode_n: int,
) -> float:
    """Return the natural frequency of a rectangular membrane mode in Hz."""
    omega = natural_angular_frequency(
        tension,
        surface_density,
        length_x,
        length_y,
        mode_m,
        mode_n,
    )
    return _validate_result("Natural frequency", omega / (2.0 * math.pi))


def mode_shape(
    length_x: float,
    length_y: float,
    mode_m: int,
    mode_n: int,
    x: float,
    y: float,
) -> float:
    """
    Return the dimensionless spatial mode shape.

    All four edges are fixed:
        phi(x, y) = sin(m*pi*x/Lx) * sin(n*pi*y/Ly)
    """
    length_x = validate_finite(
        "Membrane length x", length_x, minimum=0, strictly_greater=True
    )
    length_y = validate_finite(
        "Membrane length y", length_y, minimum=0, strictly_greater=True
    )
    mode_m = _validate_mode_number("Mode m", mode_m)
    mode_n = _validate_mode_number("Mode n", mode_n)
    x = validate_finite("X position", x)
    y = validate_finite("Y position", y)

    if not 0.0 <= x <= length_x:
        raise ValueError("X position must lie within the membrane.")
    if not 0.0 <= y <= length_y:
        raise ValueError("Y position must lie within the membrane.")

    shape = (
        math.sin(mode_m * math.pi * x / length_x)
        * math.sin(mode_n * math.pi * y / length_y)
    )
    return _validate_result("Mode shape", shape)


def displacement(
    amplitude: float,
    tension: float,
    surface_density: float,
    length_x: float,
    length_y: float,
    mode_m: int,
    mode_n: int,
    x: float,
    y: float,
    time: float,
    phase: float = 0.0,
) -> float:
    """
    Return the displacement of one ideal membrane normal mode in metres.

    u(x,y,t) = A * phi(x,y) * sin(omega*t + phase)

    Amplitude is the maximum modal amplitude at a spatial antinode.
    """
    amplitude = validate_finite("Amplitude", amplitude, minimum=0)
    time = validate_finite("Time", time, minimum=0)
    phase = validate_finite("Initial phase", phase)

    shape = mode_shape(
        length_x, length_y, mode_m, mode_n, x, y
    )
    omega = natural_angular_frequency(
        tension,
        surface_density,
        length_x,
        length_y,
        mode_m,
        mode_n,
    )

    result = amplitude * shape * math.sin(omega * time + phase)
    return _validate_result("Membrane displacement", result)


def nodal_lines(
    length_x: float,
    length_y: float,
    mode_m: int,
    mode_n: int,
) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """
    Return nodal-line coordinates (x_lines, y_lines), in metres.

    The x lines are parallel to the y axis; the y lines are parallel
    to the x axis. Boundary edges are included.
    """
    length_x = validate_finite(
        "Membrane length x", length_x, minimum=0, strictly_greater=True
    )
    length_y = validate_finite(
        "Membrane length y", length_y, minimum=0, strictly_greater=True
    )
    mode_m = _validate_mode_number("Mode m", mode_m)
    mode_n = _validate_mode_number("Mode n", mode_n)

    x_lines = tuple(
        index * length_x / mode_m
        for index in range(mode_m + 1)
    )
    y_lines = tuple(
        index * length_y / mode_n
        for index in range(mode_n + 1)
    )
    return x_lines, y_lines


def antinode_positions(
    length_x: float,
    length_y: float,
    mode_m: int,
    mode_n: int,
) -> tuple[tuple[float, float], ...]:
    """Return the (x, y) coordinates of modal antinodes in metres."""
    length_x = validate_finite(
        "Membrane length x", length_x, minimum=0, strictly_greater=True
    )
    length_y = validate_finite(
        "Membrane length y", length_y, minimum=0, strictly_greater=True
    )
    mode_m = _validate_mode_number("Mode m", mode_m)
    mode_n = _validate_mode_number("Mode n", mode_n)

    x_positions = tuple(
        (2 * index + 1) * length_x / (2 * mode_m)
        for index in range(mode_m)
    )
    y_positions = tuple(
        (2 * index + 1) * length_y / (2 * mode_n)
        for index in range(mode_n)
    )

    return tuple(
        (x, y)
        for x in x_positions
        for y in y_positions
    )
