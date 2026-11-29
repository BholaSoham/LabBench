
"""Refraction of waves at a boundary between two media."""

import math
from dataclasses import dataclass
from labbench.core.validation import validate_finite


@dataclass(frozen=True, slots=True)
class WaveRefraction:
    """Model wave refraction using Snell's law."""

    refractive_index_1: float
    refractive_index_2: float
    incident_angle: float

    def __post_init__(self) -> None:
        n1 = validate_finite(
            "Refractive index 1",
            self.refractive_index_1,
            minimum=0,
            strictly_greater=True,
        )
        n2 = validate_finite(
            "Refractive index 2",
            self.refractive_index_2,
            minimum=0,
            strictly_greater=True,
        )
        angle = validate_finite(
            "Incident angle", self.incident_angle, minimum=0
        )

        if angle >= math.pi / 2:
            raise ValueError("Incident angle must be less than pi/2 radians.")

        object.__setattr__(self, "refractive_index_1", n1)
        object.__setattr__(self, "refractive_index_2", n2)
        object.__setattr__(self, "incident_angle", angle)

    @property
    def critical_angle(self) -> float | None:
        """Return critical angle in radians, if total internal reflection is possible."""
        if self.refractive_index_1 <= self.refractive_index_2:
            return None

        return math.asin(
            self.refractive_index_2 / self.refractive_index_1
        )

    @property
    def is_total_internal_reflection(self) -> bool:
        """Whether the incident angle causes total internal reflection."""
        critical = self.critical_angle

        return critical is not None and self.incident_angle > critical

    @property
    def refracted_angle(self) -> float | None:
        """Return refracted angle in radians, or None during total internal reflection."""
        if self.is_total_internal_reflection:
            return None

        sine_angle = (
            self.refractive_index_1
            * math.sin(self.incident_angle)
            / self.refractive_index_2
        )

        # Protect against tiny floating-point excursions beyond [-1, 1].
        sine_angle = min(1.0, max(-1.0, sine_angle))

        return math.asin(sine_angle)

    @property
    def incidence_angle_degrees(self) -> float:
        """Return incident angle in degrees."""
        return math.degrees(self.incident_angle)

    @property
    def refracted_angle_degrees(self) -> float | None:
        """Return refracted angle in degrees, or None during total internal reflection."""
        angle = self.refracted_angle
        return None if angle is None else math.degrees(angle)

    @property
    def critical_angle_degrees(self) -> float | None:
        """Return critical angle in degrees, if defined."""
        angle = self.critical_angle
        return None if angle is None else math.degrees(angle)
