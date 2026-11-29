
"""Optical coherence and two-beam interference calculations."""

import math
from dataclasses import dataclass

from labbench.core.validation import validate_finite


@dataclass(frozen=True, slots=True)
class OpticalCoherence:
    """Calculate interference for two partially coherent optical beams.

    The degree of coherence is the magnitude of the complex degree of
    coherence, ranging from 0 (incoherent) to 1 (fully coherent).
    The supplied phase_difference is the relative phase in radians.
    """

    intensity_1: float
    intensity_2: float
    degree_of_coherence: float
    phase_difference: float = 0.0

    def __post_init__(self) -> None:
        """Validate all optical parameters."""
        validate_finite("Intensity 1", self.intensity_1, minimum=0)
        validate_finite("Intensity 2", self.intensity_2, minimum=0)

        coherence = validate_finite(
            "Degree of coherence",
            self.degree_of_coherence,
            minimum=0,
        )
        if coherence > 1:
            raise ValueError("Degree of coherence cannot exceed 1.")

        validate_finite("Phase difference", self.phase_difference)

    @property
    def coherence_state(self) -> str:
        """Return the coherence category."""
        if self.degree_of_coherence == 0:
            return "incoherent"
        if self.degree_of_coherence == 1:
            return "fully coherent"
        return "partially coherent"

    @property
    def maximum_intensity(self) -> float:
        """Return the maximum possible resultant intensity."""
        interference_term = (
            2.0
            * self.degree_of_coherence
            * math.sqrt(self.intensity_1 * self.intensity_2)
        )
        return self.intensity_1 + self.intensity_2 + interference_term

    @property
    def minimum_intensity(self) -> float:
        """Return the minimum possible resultant intensity."""
        interference_term = (
            2.0
            * self.degree_of_coherence
            * math.sqrt(self.intensity_1 * self.intensity_2)
        )
        return self.intensity_1 + self.intensity_2 - interference_term

    @property
    def resultant_intensity(self) -> float:
        """Calculate intensity at the configured phase difference."""
        interference_term = (
            2.0
            * self.degree_of_coherence
            * math.sqrt(self.intensity_1 * self.intensity_2)
            * math.cos(self.phase_difference)
        )

        intensity = self.intensity_1 + self.intensity_2 + interference_term

        # Suppress tiny negative floating-point errors at theoretical zero.
        return max(0.0, intensity)

    @property
    def fringe_visibility(self) -> float:
        """Calculate fringe visibility (Michelson contrast)."""
        total_intensity = self.intensity_1 + self.intensity_2

        if total_intensity == 0:
            return 0.0

        return (
            2.0
            * self.degree_of_coherence
            * math.sqrt(self.intensity_1 * self.intensity_2)
            / total_intensity
        )

    @property
    def relative_intensity(self) -> float:
        """Return resultant intensity relative to the incoherent sum."""
        total_intensity = self.intensity_1 + self.intensity_2

        if total_intensity == 0:
            return 0.0

        return self.resultant_intensity / total_intensity
