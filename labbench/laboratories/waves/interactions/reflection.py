
"""Reflection and transmission of a transverse wave at a string boundary."""

import math
from dataclasses import dataclass
from labbench.core.validation import validate_finite


@dataclass(frozen=True, slots=True)
class WaveBoundary:
    """Wave interaction at a boundary between two string media.

    Assumes:
    - Normal incidence.
    - Ideal, lossless boundary.
    - Same transverse displacement convention on both sides.
    - Positive characteristic impedances.
    """

    impedance_1: float
    impedance_2: float
    incident_amplitude: float

    def __post_init__(self) -> None:
        impedance_1 = validate_finite(
            "Impedance 1", self.impedance_1, minimum=0, strictly_greater=True
        )
        impedance_2 = validate_finite(
            "Impedance 2", self.impedance_2, minimum=0, strictly_greater=True
        )
        amplitude = validate_finite(
            "Incident amplitude", self.incident_amplitude, minimum=0
        )

        object.__setattr__(self, "impedance_1", impedance_1)
        object.__setattr__(self, "impedance_2", impedance_2)
        object.__setattr__(self, "incident_amplitude", amplitude)

    @property
    def reflection_coefficient(self) -> float:
        """Amplitude reflection coefficient."""
        return (
            self.impedance_2 - self.impedance_1
        ) / (
            self.impedance_2 + self.impedance_1
        )

    @property
    def transmission_coefficient(self) -> float:
        """Displacement-amplitude transmission coefficient."""
        return (
            2.0 * self.impedance_1
        ) / (
            self.impedance_1 + self.impedance_2
        )

    @property
    def reflected_amplitude(self) -> float:
        """Signed amplitude of the reflected wave."""
        return (
            self.reflection_coefficient * self.incident_amplitude
        )

    @property
    def transmitted_amplitude(self) -> float:
        """Amplitude of the transmitted displacement wave."""
        return (
            self.transmission_coefficient * self.incident_amplitude
        )

    @property
    def reflected_energy_fraction(self) -> float:
        """Fraction of incident energy reflected."""
        coefficient = self.reflection_coefficient
        return coefficient**2

    @property
    def transmitted_energy_fraction(self) -> float:
        """Fraction of incident energy transmitted."""
        return (
            4.0 * self.impedance_1 * self.impedance_2
        ) / (
            self.impedance_1 + self.impedance_2
        )**2

    @property
    def energy_balance(self) -> float:
        """Sum of reflected and transmitted energy fractions."""
        return (
            self.reflected_energy_fraction
            + self.transmitted_energy_fraction
        )
