
"""Thin-film interference under coherent monochromatic illumination."""

from dataclasses import dataclass
import math

from labbench.core.validation import validate_finite


def _validate_result(name: str, value: float) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


@dataclass(frozen=True, slots=True)
class ThinFilmInterference:
    """Ideal thin-film interference between two reflected rays."""

    wavelength: float
    film_thickness: float
    film_refractive_index: float
    incident_angle: float = 0.0
    surrounding_refractive_index: float = 1.0
    substrate_refractive_index: float = 1.5
    incident_intensity: float = 1.0

    def __post_init__(self) -> None:
        for name, value in (
            ("Wavelength", self.wavelength),
            ("Film thickness", self.film_thickness),
            ("Film refractive index", self.film_refractive_index),
            ("Surrounding refractive index", self.surrounding_refractive_index),
            ("Substrate refractive index", self.substrate_refractive_index),
        ):
            validate_finite(name, value, minimum=0, strictly_greater=True)

        validate_finite("Incident angle", self.incident_angle)
        validate_finite("Incident intensity", self.incident_intensity, minimum=0)

        if not 0.0 <= self.incident_angle < math.pi / 2:
            raise ValueError("Incident angle must be in [0, pi/2).")

    @property
    def refraction_angle(self) -> float:
        """Angle inside the film, calculated using Snell's law."""
        sine_angle = (
            self.surrounding_refractive_index
            * math.sin(self.incident_angle)
            / self.film_refractive_index
        )

        if abs(sine_angle) > 1.0:
            raise ValueError("No propagating refracted ray exists in the film.")

        return math.asin(sine_angle)

    @property
    def optical_path_difference(self) -> float:
        """Optical path difference between reflected rays, in metres."""
        result = (
            2.0
            * self.film_refractive_index
            * self.film_thickness
            * math.cos(self.refraction_angle)
        )
        return _validate_result("Optical path difference", result)

    @property
    def phase_difference(self) -> float:
        """Total phase difference, including interface phase reversals."""
        phase = (
            2.0
            * math.pi
            * self.optical_path_difference
            / self.wavelength
        )

        reflection_at_first = (
            self.surrounding_refractive_index
            < self.film_refractive_index
        )
        reflection_at_second = (
            self.film_refractive_index
            < self.substrate_refractive_index
        )

        if reflection_at_first != reflection_at_second:
            phase += math.pi

        return _validate_result("Phase difference", phase)

    @property
    def reflected_relative_intensity(self) -> float:
        """Ideal equal-amplitude two-ray reflected intensity fraction."""
        result = math.cos(self.phase_difference / 2.0) ** 2
        return _validate_result("Reflected relative intensity", result)

    @property
    def transmitted_relative_intensity(self) -> float:
        """Complementary transmitted fraction in the ideal lossless model."""
        result = 1.0 - self.reflected_relative_intensity
        return _validate_result("Transmitted relative intensity", result)

    @property
    def reflected_intensity(self) -> float:
        return _validate_result(
            "Reflected intensity",
            self.incident_intensity * self.reflected_relative_intensity,
        )

    @property
    def transmitted_intensity(self) -> float:
        return _validate_result(
            "Transmitted intensity",
            self.incident_intensity * self.transmitted_relative_intensity,
        )
