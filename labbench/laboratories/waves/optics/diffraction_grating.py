
"""Ideal multi-slit diffraction grating model."""

from dataclasses import dataclass
import math
from labbench.core.validation import validate_finite


def _validate_result(name: str, value: float) -> float:
    """Reject non-finite numerical results."""
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


@dataclass(frozen=True, slots=True)
class DiffractionGrating:
    """Fraunhofer diffraction from an ideal grating of identical slits."""

    slit_separation: float
    wavelength: float
    number_of_slits: int
    amplitude: float = 1.0

    def __post_init__(self) -> None:
        validate_finite(
            "Slit separation",
            self.slit_separation,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Wavelength",
            self.wavelength,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite("Amplitude", self.amplitude, minimum=0)

        if (
            isinstance(self.number_of_slits, bool)
            or not isinstance(self.number_of_slits, int)
            or self.number_of_slits < 2
        ):
            raise ValueError("Number of slits must be an integer of at least 2.")

    def phase_difference(self, angle: float) -> float:
        """Return the phase difference between adjacent slits, in radians."""
        angle = validate_finite("Observation angle", angle)

        result = (
            2.0 * math.pi * self.slit_separation * math.sin(angle) / self.wavelength
        )
        return _validate_result("Phase difference", result)

    def intensity(self, angle: float) -> float:
        """Return grating intensity at an observation angle."""
        phase = self.phase_difference(angle)
        half_phase = phase / 2.0

        denominator = math.sin(half_phase)

        if math.isclose(denominator, 0.0, abs_tol=1e-12):
            factor = float(self.number_of_slits ** 2)
        else:
            numerator = math.sin(
                self.number_of_slits * half_phase
            )
            factor = (numerator / denominator) ** 2

        result = self.amplitude ** 2 * factor
        return _validate_result("Intensity", result)

    def relative_intensity(self, angle: float) -> float:
        """Return intensity normalised to the principal maximum."""
        result = self.intensity(angle) / (
            self.amplitude ** 2 * self.number_of_slits ** 2
        ) if self.amplitude > 0 else 0.0

        return _validate_result("Relative intensity", result)

    def principal_maximum_angle(self, order: int) -> float:
        """Return the angle of an observable principal maximum, in radians."""
        if isinstance(order, bool) or not isinstance(order, int):
            raise ValueError("Diffraction order must be an integer.")

        sine_angle = (
            order * self.wavelength / self.slit_separation
        )

        if abs(sine_angle) > 1.0:
            raise ValueError("This diffraction order is not observable.")

        return math.asin(sine_angle)

    def observable_orders(self) -> tuple[int, ...]:
        """Return all observable principal diffraction orders."""
        maximum_order = math.floor(
            self.slit_separation / self.wavelength
        )

        return tuple(range(-maximum_order, maximum_order + 1))
