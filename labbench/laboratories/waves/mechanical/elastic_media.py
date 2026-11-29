
"""One-dimensional longitudinal harmonic waves in an ideal elastic rod."""

import math
from labbench.core.validation import validate_finite


def _finite_result(name: str, value: float) -> float:
    """Reject non-finite results produced by numerical calculations."""
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


def wave_speed(density: float, youngs_modulus: float) -> float:
    """Calculate longitudinal wave speed in an ideal elastic rod (m/s)."""
    density = validate_finite(
        "Density", density, minimum=0, strictly_greater=True
    )
    youngs_modulus = validate_finite(
        "Young's modulus",
        youngs_modulus,
        minimum=0,
        strictly_greater=True,
    )

    return _finite_result(
        "Wave speed", math.sqrt(youngs_modulus / density)
    )


def wavelength(density: float, youngs_modulus: float, frequency: float) -> float:
    """Calculate wavelength from material wave speed and frequency (m)."""
    frequency = validate_finite(
        "Frequency", frequency, minimum=0, strictly_greater=True
    )
    speed = wave_speed(density, youngs_modulus)

    return _finite_result("Wavelength", speed / frequency)


def wave_number(wavelength_value: float) -> float:
    """Calculate angular wave number (rad/m)."""
    wavelength_value = validate_finite(
        "Wavelength",
        wavelength_value,
        minimum=0,
        strictly_greater=True,
    )
    return _finite_result(
        "Wave number", 2.0 * math.pi / wavelength_value
    )


def angular_frequency(frequency: float) -> float:
    """Calculate angular frequency (rad/s)."""
    frequency = validate_finite(
        "Frequency", frequency, minimum=0, strictly_greater=True
    )
    return _finite_result("Angular frequency", 2.0 * math.pi * frequency)


def displacement(amplitude: float, density: float, youngs_modulus: float, frequency: float, position: float, time: float, phase: float = 0.0, direction: int = 1) -> float:
    """Calculate longitudinal particle displacement (m)."""
    state = _wave_state(
        amplitude, density, youngs_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Particle displacement",
        amplitude * math.sin(state["phase_angle"]),
    )


def particle_velocity(amplitude: float, density: float, youngs_modulus: float, frequency: float, position: float, time: float, phase: float = 0.0, direction: int = 1) -> float:
    """Calculate longitudinal particle velocity (m/s)."""
    state = _wave_state(
        amplitude, density, youngs_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Particle velocity",
        -state["angular_frequency"] * amplitude
        * math.cos(state["phase_angle"]),
    )


def particle_acceleration(amplitude: float, density: float, youngs_modulus: float, frequency: float, position: float, time: float, phase: float = 0.0, direction: int = 1) -> float:
    """Calculate longitudinal particle acceleration (m/s²)."""
    state = _wave_state(
        amplitude, density, youngs_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Particle acceleration",
        -(state["angular_frequency"] ** 2)
        * amplitude * math.sin(state["phase_angle"]),
    )


def strain(amplitude: float, density: float, youngs_modulus: float, frequency: float, position: float, time: float, phase: float = 0.0, direction: int = 1) -> float:
    """Calculate longitudinal strain (dimensionless)."""
    state = _wave_state(
        amplitude, density, youngs_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Strain",
        direction * state["wave_number"] * amplitude
        * math.cos(state["phase_angle"]),
    )


def stress(amplitude: float, density: float, youngs_modulus: float, frequency: float, position: float, time: float, phase: float = 0.0, direction: int = 1) -> float:
    """Calculate longitudinal stress using the linear elastic relation (Pa)."""
    elastic_strain = strain(
        amplitude, density, youngs_modulus, frequency,
        position, time, phase, direction,
    )
    return _finite_result(
        "Stress", youngs_modulus * elastic_strain
    )


def energy_density(amplitude: float, density: float, youngs_modulus: float, frequency: float, position: float, time: float, phase: float = 0.0, direction: int = 1 ) -> dict[str, float]:
    """Calculate instantaneous kinetic, elastic and total energy density (J/m³)."""
    speed = validate_finite(
        "Density", density, minimum=0, strictly_greater=True
    )
    youngs_modulus = validate_finite(
        "Young's modulus",
        youngs_modulus,
        minimum=0,
        strictly_greater=True,
    )

    velocity = particle_velocity(
        amplitude, speed, youngs_modulus, frequency,
        position, time, phase, direction,
    )
    elastic_strain = strain(
        amplitude, speed, youngs_modulus, frequency,
        position, time, phase, direction,
    )

    kinetic = _finite_result(
        "Kinetic energy density", 0.5 * speed * velocity**2
    )
    potential = _finite_result(
        "Elastic potential energy density",
        0.5 * youngs_modulus * elastic_strain**2,
    )

    return {
        "kinetic": kinetic,
        "elastic_potential": potential,
        "total": _finite_result(
            "Total energy density", kinetic + potential
        ),
    }


def _wave_state(amplitude: float, density: float, youngs_modulus: float, frequency: float, position: float, time: float, phase: float, direction: int) -> dict[str, float]:
    """Validate inputs and calculate common wave quantities."""
    amplitude = validate_finite("Amplitude", amplitude, minimum=0)
    position = validate_finite("Position", position)
    time = validate_finite("Time", time, minimum=0)
    phase = validate_finite("Initial phase", phase)

    if isinstance(direction, bool) or not isinstance(direction, int):
        raise ValueError("Direction must be an integer: +1 or -1.")
    if direction not in (-1, 1):
        raise ValueError("Direction must be either +1 or -1.")

    speed = wave_speed(density, youngs_modulus)
    frequency = validate_finite(
        "Frequency", frequency, minimum=0, strictly_greater=True
    )
    wave_length = _finite_result("Wavelength", speed / frequency)
    k = wave_number(wave_length)
    omega = angular_frequency(frequency)

    phase_angle = _finite_result(
        "Wave phase",
        direction * k * position - omega * time + phase,
    )

    return {
        "wave_speed": speed,
        "wavelength": wave_length,
        "wave_number": k,
        "angular_frequency": omega,
        "phase_angle": phase_angle,
    }
