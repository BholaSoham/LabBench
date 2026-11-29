
"""Steady-state resonance of a damped, driven harmonic oscillator."""

import math
from dataclasses import dataclass

from labbench.core.validation import validate_finite


@dataclass(frozen=True, slots=True)
class DrivenOscillator:
    """Calculate the steady-state response of a damped driven oscillator.

    The equation of motion is:
        m*x'' + b*x' + k*x = F0*cos(omega*t)

    SI units are used throughout.
    """

    mass: float
    spring_constant: float
    damping_coefficient: float
    driving_force_amplitude: float
    driving_angular_frequency: float

    def __post_init__(self) -> None:
        validate_finite("Mass", self.mass, minimum=0, strictly_greater=True)
        validate_finite(
            "Spring constant",
            self.spring_constant,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Damping coefficient",
            self.damping_coefficient,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Driving force amplitude",
            self.driving_force_amplitude,
            minimum=0,
        )
        validate_finite(
            "Driving angular frequency",
            self.driving_angular_frequency,
            minimum=0,
        )

    @property
    def natural_angular_frequency(self) -> float:
        """Return undamped natural angular frequency in rad/s."""
        return math.sqrt(self.spring_constant / self.mass)

    @property
    def damping_ratio(self) -> float:
        """Return the dimensionless damping ratio."""
        return self.damping_coefficient / (
            2.0 * math.sqrt(self.mass * self.spring_constant)
        )

    @property
    def damping_regime(self) -> str:
        """Classify the free oscillator's damping regime."""
        ratio = self.damping_ratio
        if math.isclose(ratio, 1.0, rel_tol=1e-12, abs_tol=1e-12):
            return "critically damped"
        if ratio < 1.0:
            return "underdamped"
        return "overdamped"

    @property
    def damped_natural_angular_frequency(self) -> float | None:
        """Return damped natural angular frequency when underdamped."""
        ratio = self.damping_ratio
        if ratio >= 1.0:
            return None

        return self.natural_angular_frequency * math.sqrt(1.0 - ratio**2)

    @property
    def response_amplitude(self) -> float:
        """Return steady-state displacement amplitude in metres."""
        omega = self.driving_angular_frequency
        stiffness_term = (
            self.spring_constant - self.mass * omega**2
        )
        damping_term = self.damping_coefficient * omega

        denominator = math.hypot(stiffness_term, damping_term)

        if denominator == 0.0:
            return 0.0

        return self.driving_force_amplitude / denominator

    @property
    def phase_lag(self) -> float:
        """Return displacement phase lag behind the driving force in radians."""
        omega = self.driving_angular_frequency

        return math.atan2(
            self.damping_coefficient * omega,
            self.spring_constant - self.mass * omega**2,
        )

    @property
    def displacement_resonance_frequency(self) -> float | None:
        """Return the frequency of maximum displacement amplitude.

        For a damped oscillator this peak exists at a positive frequency
        only when damping_ratio < 1/sqrt(2).
        """
        ratio = self.damping_ratio
        if ratio >= 1.0 / math.sqrt(2.0):
            return None

        omega_0 = self.natural_angular_frequency
        return omega_0 * math.sqrt(1.0 - 2.0 * ratio**2)

    @property
    def static_displacement(self) -> float:
        """Return the static displacement F0/k."""
        return self.driving_force_amplitude / self.spring_constant
