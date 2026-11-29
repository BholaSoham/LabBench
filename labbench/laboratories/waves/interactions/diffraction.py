
"""Single-slit Fraunhofer diffraction model."""

import math
from dataclasses import dataclass
from labbench.core.validation import validate_finite


@dataclass(frozen=True, slots=True)
class SingleSlitDiffraction:
    """Fraunhofer diffraction through a single rectangular slit."""

    slit_width: float
    wavelength: float
    incident_amplitude: float = 1.0

    def __post_init__(self) -> None:
        slit_width = validate_finite(
            "Slit width", self.slit_width, minimum=0, strictly_greater=True
        )
        wavelength = validate_finite(
            "Wavelength", self.wavelength, minimum=0, strictly_greater=True
        )
        amplitude = validate_finite(
            "Incident amplitude", self.incident_amplitude, minimum=0
        )

        object.__setattr__(self, "slit_width", slit_width)
        object.__setattr__(self, "wavelength", wavelength)
        object.__setattr__(self, "incident_amplitude", amplitude)

    def _validate_angle(self, angle: float) -> float:
        angle = validate_finite("Observation angle", angle)

        if abs(angle) > math.pi / 2:
            raise ValueError("Observation angle must be between -pi/2 and pi/2.")

        return angle

    def diffraction_parameter(self, angle: float) -> float:
        """Return beta = pi * a * sin(theta) / wavelength."""
        angle = self._validate_angle(angle)

        return (
            math.pi
            * self.slit_width
            * math.sin(angle)
            / self.wavelength
        )

    def intensity(self, angle: float) -> float:
        """Return normalized Fraunhofer intensity."""
        beta = self.diffraction_parameter(angle)

        if beta == 0.0:
            return self.incident_amplitude**2

        ratio = math.sin(beta) / beta
        result = self.incident_amplitude**2 * ratio**2

        if not math.isfinite(result):
            raise ValueError("Computed intensity is not finite.")

        return result

    def relative_intensity(self, angle: float) -> float:
        """Return intensity relative to the central maximum."""
        return self.intensity(angle) / self.incident_amplitude**2 if self.incident_amplitude else 0.0

    def minimum_angle(self, order: int) -> float:
        """Return the positive angular position of a diffraction minimum."""
        if isinstance(order, bool) or not isinstance(order, int):
            raise ValueError("Diffraction order must be a positive integer.")

        if order < 1:
            raise ValueError("Diffraction order must be a positive integer.")

        sine_angle = order * self.wavelength / self.slit_width

        if sine_angle > 1.0:
            raise ValueError(
                "The requested diffraction minimum is outside the observable angular range."
            )

        return math.asin(sine_angle)

    def minimum_angles(self, maximum_order: int) -> tuple[float, ...]:
        """Return all positive minima up to the requested order."""
        if isinstance(maximum_order, bool) or not isinstance(maximum_order, int):
            raise ValueError("Maximum order must be a positive integer.")

        if maximum_order < 1:
            raise ValueError("Maximum order must be a positive integer.")

        return tuple(
            self.minimum_angle(order)
            for order in range(1, maximum_order + 1)
            if order * self.wavelength / self.slit_width <= 1.0
        )
