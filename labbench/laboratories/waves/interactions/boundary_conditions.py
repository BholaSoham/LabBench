
"""Ideal boundary conditions for transverse waves on a string."""

from dataclasses import dataclass

from labbench.core.validation import validate_finite


@dataclass(frozen=True, slots=True)
class StringBoundaryCondition:
    """Calculate ideal reflection at a fixed, free, or absorbing boundary.

    The reflection coefficient is defined for transverse displacement:
        fixed:     -1
        free:      +1
        absorbing:  0

    Incident amplitude is a non-negative displacement amplitude.
    """

    incident_amplitude: float
    boundary_type: str

    def __post_init__(self) -> None:
        validate_finite(
            "Incident amplitude",
            self.incident_amplitude,
            minimum=0,
        )

        if not isinstance(self.boundary_type, str):
            raise TypeError("Boundary type must be a string.")

        if self.boundary_type not in {"fixed", "free", "absorbing"}:
            raise ValueError(
                "Boundary type must be 'fixed', 'free', or 'absorbing'."
            )

    @property
    def reflection_coefficient(self) -> float:
        """Return the displacement-amplitude reflection coefficient."""
        coefficients = {
            "fixed": -1.0,
            "free": 1.0,
            "absorbing": 0.0,
        }
        return coefficients[self.boundary_type]

    @property
    def reflected_amplitude(self) -> float:
        """Return signed reflected displacement amplitude."""
        return self.reflection_coefficient * self.incident_amplitude

    @property
    def reflected_energy_fraction(self) -> float:
        """Return the fraction of incident energy reflected."""
        return self.reflection_coefficient**2

    @property
    def absorbed_energy_fraction(self) -> float:
        """Return the fraction of incident energy not reflected."""
        return 1.0 - self.reflected_energy_fraction

    @property
    def boundary_displacement_amplitude(self) -> float:
        """Return the total displacement amplitude at the boundary.

        This is the sum of incident and reflected amplitudes at the
        boundary, using the chosen phase reference.
        """
        return self.incident_amplitude + self.reflected_amplitude
