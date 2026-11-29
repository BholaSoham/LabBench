
"""Linear-plus-cubic dispersion relation for one-dimensional waves."""

from dataclasses import dataclass

from labbench.core.validation import validate_finite


@dataclass(frozen=True, slots=True)
class WaveDispersion:
    """Evaluate a phenomenological linear-plus-cubic dispersion relation.

    omega(k) = c*k + beta*k**3

    c has units m/s, beta has units m^3/s, and k has units rad/m.
    The model is valid for configurations where the resulting angular
    frequency is positive.
    """

    wavenumber: float
    linear_speed: float
    cubic_coefficient: float

    def __post_init__(self) -> None:
        validate_finite(
            "Wavenumber",
            self.wavenumber,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Linear wave speed",
            self.linear_speed,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite("Cubic coefficient", self.cubic_coefficient)

        if self.angular_frequency <= 0:
            raise ValueError(
                "The configured dispersion relation must produce "
                "a positive angular frequency."
            )

    @property
    def angular_frequency(self) -> float:
        """Return angular frequency omega(k), in rad/s."""
        return (
            self.linear_speed * self.wavenumber
            + self.cubic_coefficient * self.wavenumber**3
        )

    @property
    def frequency(self) -> float:
        """Return ordinary frequency in hertz."""
        import math

        return self.angular_frequency / (2.0 * math.pi)

    @property
    def wavelength(self) -> float:
        """Return wavelength in metres."""
        import math

        return 2.0 * math.pi / self.wavenumber

    @property
    def phase_velocity(self) -> float:
        """Return phase velocity omega/k, in m/s."""
        return self.angular_frequency / self.wavenumber

    @property
    def group_velocity(self) -> float:
        """Return group velocity d(omega)/dk, in m/s."""
        return (
            self.linear_speed
            + 3.0 * self.cubic_coefficient * self.wavenumber**2
        )

    @property
    def is_normal_dispersion(self) -> bool:
        """Return whether group velocity exceeds phase velocity."""
        return self.group_velocity > self.phase_velocity

    @property
    def is_anomalous_dispersion(self) -> bool:
        """Return whether group velocity is below phase velocity."""
        return self.group_velocity < self.phase_velocity
