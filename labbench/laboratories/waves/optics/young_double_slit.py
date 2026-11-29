"""Young's Double Slit interference model."""

import math
from dataclasses import dataclass
from labbench.core.validation import validate_finite

@dataclass(frozen=True, slots=True)
class YoungDoubleSlit:
    """Ideal double-slit interference experiment."""

    slit_separation: float
    wavelength: float
    screen_distance: float
    amplitude: float = 1.0

    def __post_init__(self) -> None:
        separation = validate_finite("Slit separation", self.slit_separation, minimum=0, strictly_greater=True)
        wavelength = validate_finite("Wavelength", self.wavelength, minimum=0, strictly_greater=True,)
        distance = validate_finite("Screen distance", self.screen_distance, minimum=0, strictly_greater=True,)
        amplitude = validate_finite("Amplitude", self.amplitude, minimum=0)

        object.__setattr__(self, "slit_separation", separation)
        object.__setattr__(self, "wavelength", wavelength)
        object.__setattr__(self, "screen_distance", distance)
        object.__setattr__(self, "amplitude", amplitude)

    @property
    def fringe_spacing(self) -> float:
        """Return approximate fringe spacing on the screen."""
        return (
            self.wavelength
            * self.screen_distance
            / self.slit_separation
        )

    @property
    def angular_fringe_spacing(self) -> float:
        """Return small-angle angular fringe spacing in radians."""
        return self.wavelength / self.slit_separation

    def path_difference(self, angle: float) -> float:
        """Calculate path difference between the two slits."""
        angle = validate_finite("Observation angle", angle)

        if abs(angle) > math.pi / 2:
            raise ValueError("Observation angle must be within +/- pi/2.")

        return self.slit_separation * math.sin(angle)

    def phase_difference(self, angle: float) -> float:
        """Calculate phase difference between the two waves."""
        return (
            2.0 * math.pi * self.path_difference(angle) / self.wavelength
        )
    def intensity_at_angle(self, angle: float) -> float:
        """Calculate interference intensity at an observation angle."""
        phase = self.phase_difference(angle)

        result = (
            4.0 * self.amplitude**2 * math.cos(phase / 2.0) ** 2
        )

        if not math.isfinite(result):
            raise ValueError("Computed intensity is not finite.")

        return result

    def intensity_at_screen_position(self, position: float) -> float:
        """Calculate intensity using the small-angle screen approximation."""
        position = validate_finite("Screen position", position)
        angle = math.atan(position / self.screen_distance)
        return self.intensity_at_angle(angle)

    def maximum_position(self, order: int) -> float:
        """Return approximate screen position of a constructive maximum."""
        self._validate_order(order)
        return order * self.fringe_spacing

    def minimum_position(self, order: int) -> float:
        """Return approximate screen position of a destructive minimum."""
        self._validate_order(order)
        return (order + 0.5) * self.fringe_spacing

    @staticmethod
    def _validate_order(order: int) -> None:
        if isinstance(order, bool) or not isinstance(order, int):
            raise ValueError("Interference order must be an integer.")

    def maximum_positions(self, minimum_order: int, maximum_order: int) -> tuple[float, ...]:
        """Return approximate maximum positions for an inclusive order range."""
        self._validate_order(minimum_order)
        self._validate_order(maximum_order)
        if minimum_order > maximum_order:
            raise ValueError("Minimum order cannot exceed maximum order.")

        return tuple(
            order * self.fringe_spacing
            for order in range(minimum_order, maximum_order + 1)
        )

    def minimum_positions(self, minimum_order: int, maximum_order: int) -> tuple[float, ...]:
        """Return approximate minimum positions for an inclusive order range."""
        self._validate_order(minimum_order)
        self._validate_order(maximum_order)
        if minimum_order > maximum_order:
            raise ValueError("Minimum order cannot exceed maximum order.")
        return tuple(
            (order + 0.5) * self.fringe_spacing
            for order in range(minimum_order, maximum_order + 1)
        )
