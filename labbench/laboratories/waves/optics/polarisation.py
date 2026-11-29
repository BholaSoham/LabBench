
"""Linear polarisation and ideal optical analyser model."""

from dataclasses import dataclass
import math
from labbench.core.validation import validate_finite


def _validate_result(name: str, value: float) -> float:
    """Reject non-finite numerical results."""
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


@dataclass(frozen=True, slots=True)
class LinearPolarisation:
    """Model transmission through an ideal linear polariser/analyser."""

    incident_intensity: float
    polarisation_angle: float
    analyser_angle: float
    initially_unpolarised: bool = False

    def __post_init__(self) -> None:
        validate_finite(
            "Incident intensity",
            self.incident_intensity,
            minimum=0,
        )
        validate_finite("Polarisation angle", self.polarisation_angle)
        validate_finite("Analyser angle", self.analyser_angle)

        if not isinstance(self.initially_unpolarised, bool):
            raise ValueError(
                "Initially unpolarised must be a boolean."
            )

    @property
    def relative_angle(self) -> float:
        """Smallest angular difference between polarisation axes, in radians."""
        difference = self.analyser_angle - self.polarisation_angle
        return abs(math.remainder(difference, math.pi))

    @property
    def transmitted_intensity(self) -> float:
        """Calculate transmitted intensity using Malus's law."""
        if self.initially_unpolarised:
            result = self.incident_intensity / 2.0
        else:
            result = (
                self.incident_intensity
                * math.cos(self.relative_angle) ** 2
            )

        return _validate_result("Transmitted intensity", result)

    @property
    def transmission_fraction(self) -> float:
        """Return transmitted intensity as a fraction of incident intensity."""
        if self.incident_intensity == 0.0:
            return 0.0

        result = self.transmitted_intensity / self.incident_intensity
        return _validate_result("Transmission fraction", result)

    @property
    def extinction(self) -> bool:
        """Whether the ideal analyser completely blocks the polarised light."""
        return (
            not self.initially_unpolarised
            and math.isclose(
                self.transmission_fraction,
                0.0,
                abs_tol=1e-12,
            )
        )
