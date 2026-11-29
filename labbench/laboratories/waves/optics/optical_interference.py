
"""Optical interference between two coherent monochromatic waves."""

from dataclasses import dataclass
import math
from labbench.core.validation import validate_finite


def _validate_result(name: str, value: float) -> float:
    """Reject non-finite numerical results."""
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


@dataclass(frozen=True, slots=True)
class OpticalInterference:
    """Calculate interference intensity for two coherent optical waves."""

    amplitude_1: float
    amplitude_2: float
    wavelength: float
    path_difference: float
    phase_offset: float = 0.0

    def __post_init__(self) -> None:
        validate_finite("Amplitude 1", self.amplitude_1, minimum=0)
        validate_finite("Amplitude 2", self.amplitude_2, minimum=0)

        validate_finite(
            "Wavelength",
            self.wavelength,
            minimum=0,
            strictly_greater=True,
        )

        validate_finite("Path difference", self.path_difference)
        validate_finite("Phase offset", self.phase_offset)

    @property
    def phase_difference(self) -> float:
        """Total phase difference between the two waves, in radians."""
        result = (
            2.0 * math.pi * self.path_difference / self.wavelength
            + self.phase_offset
        )
        return _validate_result("Phase difference", result)

    @property
    def resultant_amplitude(self) -> float:
        """Magnitude of the resultant wave amplitude."""
        phase = self.phase_difference

        squared_amplitude = (
            self.amplitude_1 ** 2
            + self.amplitude_2 ** 2
            + 2.0
            * self.amplitude_1
            * self.amplitude_2
            * math.cos(phase)
        )

        # Protect against tiny negative floating-point round-off.
        result = math.sqrt(max(0.0, squared_amplitude))
        return _validate_result("Resultant amplitude", result)

    @property
    def intensity(self) -> float:
        """Intensity proportional to the squared resultant amplitude."""
        result = self.resultant_amplitude ** 2
        return _validate_result("Intensity", result)

    @property
    def maximum_intensity(self) -> float:
        """Maximum possible intensity for the two wave amplitudes."""
        result = (self.amplitude_1 + self.amplitude_2) ** 2
        return _validate_result("Maximum intensity", result)

    @property
    def minimum_intensity(self) -> float:
        """Minimum possible intensity for the two wave amplitudes."""
        result = (self.amplitude_1 - self.amplitude_2) ** 2
        return _validate_result("Minimum intensity", result)

    @property
    def relative_intensity(self) -> float:
        """Intensity normalised to the maximum possible intensity."""
        maximum = self.maximum_intensity

        if maximum == 0.0:
            return 0.0

        result = self.intensity / maximum
        return _validate_result("Relative intensity", result)

    @property
    def is_constructive(self) -> bool:
        """Whether the waves are in phase."""
        return math.isclose(
            math.remainder(self.phase_difference, 2.0 * math.pi),
            0.0,
            abs_tol=1e-12,
        )

    @property
    def is_destructive(self) -> bool:
        """Whether the waves are in opposite phase."""
        return math.isclose(
            abs(math.remainder(self.phase_difference, 2.0 * math.pi)),
            math.pi,
            abs_tol=1e-12,
        )
