"""Simulation adapter for two-dimensional harmonic wave fields."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
import math
from labbench.core.validation import validate_finite
from labbench.laboratories.waves.two_dimensional import harmonic_fields


@dataclass(frozen=True, slots=True)
class HarmonicFieldConfig:
    """Configuration for a 2D plane or circular harmonic wave."""

    wave_type: str
    amplitude: float
    wavelength: float
    frequency: float
    x: float = 0.0
    y: float = 0.0
    time: float = 0.0
    phase: float = 0.0
    propagation_angle: float = 0.0
    direction: int = 1
    source_x: float = 0.0
    source_y: float = 0.0
    reference_radius: float = 1.0

    def __post_init__(self) -> None:
        """Validate experiment configuration."""
        if self.wave_type not in ("plane", "circular"):
            raise ValueError("Wave type must be 'plane' or 'circular'.")

        validate_finite("Amplitude", self.amplitude, minimum=0)
        validate_finite(
            "Wavelength", self.wavelength,
            minimum=0, strictly_greater=True
        )
        validate_finite(
            "Frequency", self.frequency,
            minimum=0, strictly_greater=True
        )
        validate_finite("X position", self.x)
        validate_finite("Y position", self.y)
        validate_finite("Time", self.time, minimum=0)
        validate_finite("Initial phase", self.phase)
        validate_finite("Propagation angle", self.propagation_angle)
        validate_finite("Source X position", self.source_x)
        validate_finite("Source Y position", self.source_y)
        validate_finite(
            "Reference radius", self.reference_radius,
            minimum=0, strictly_greater=True
        )

        if isinstance(self.direction, bool) or not isinstance(
            self.direction, int
        ):
            raise ValueError("Direction must be an integer: +1 or -1.")
        if self.direction not in (-1, 1):
            raise ValueError("Direction must be either +1 or -1.")

        if self.wave_type == "circular":
            if self.x == self.source_x and self.y == self.source_y:
                raise ValueError("Observation point cannot be at the source.")


class HarmonicFieldSimulation:
    """Adapt a 2D harmonic wave field to the LabBench interface."""

    def __init__(self, config: HarmonicFieldConfig) -> None:
        if not isinstance(config, HarmonicFieldConfig):
            raise TypeError("config must be a HarmonicFieldConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Two-Dimensional Harmonic Wave Field"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "wave_type": config.wave_type,
            "amplitude": config.amplitude,
            "wavelength": config.wavelength,
            "frequency": config.frequency,
            "x": config.x,
            "y": config.y,
            "time": config.time,
            "phase": config.phase,
            "propagation_angle": config.propagation_angle,
            "direction": config.direction,
            "source_x": config.source_x,
            "source_y": config.source_y,
            "reference_radius": config.reference_radius,
        })

    def execute(self) -> Mapping[str, object]:
        """Calculate the configured 2D wave-field state."""
        config = self._config

        k = harmonic_fields.wave_number(config.wavelength)
        omega = harmonic_fields.angular_frequency(config.frequency)
        speed = harmonic_fields.phase_velocity(
            config.frequency, config.wavelength
        )

        if config.wave_type == "plane":
            kx, ky = harmonic_fields.wave_vector_components(
                config.wavelength,
                config.propagation_angle,
                config.direction,
            )
            phase = harmonic_fields.plane_wave_phase(
                wavelength=config.wavelength,
                frequency=config.frequency,
                x=config.x,
                y=config.y,
                time=config.time,
                propagation_angle=config.propagation_angle,
                phase=config.phase,
                direction=config.direction,
            )
            displacement = harmonic_fields.plane_wave_displacement(
                amplitude=config.amplitude,
                wavelength=config.wavelength,
                frequency=config.frequency,
                x=config.x,
                y=config.y,
                time=config.time,
                propagation_angle=config.propagation_angle,
                phase=config.phase,
                direction=config.direction,
            )
            radius = None
            local_kx = kx
            local_ky = ky

        else:
            dx = config.x - config.source_x
            dy = config.y - config.source_y
            radius = math.hypot(dx, dy)

            phase = harmonic_fields.circular_wave_phase(
                wavelength=config.wavelength,
                frequency=config.frequency,
                x=config.x,
                y=config.y,
                time=config.time,
                source_x=config.source_x,
                source_y=config.source_y,
                phase=config.phase,
                direction=config.direction,
            )
            displacement = harmonic_fields.circular_wave_displacement(
                amplitude=config.amplitude,
                wavelength=config.wavelength,
                frequency=config.frequency,
                x=config.x,
                y=config.y,
                time=config.time,
                source_x=config.source_x,
                source_y=config.source_y,
                phase=config.phase,
                direction=config.direction,
                reference_radius=config.reference_radius,
            )

            local_kx = config.direction * k * dx / radius
            local_ky = config.direction * k * dy / radius

        return MappingProxyType({
            "wave_number": k,
            "angular_frequency": omega,
            "phase_velocity": speed,
            "phase": phase,
            "displacement": displacement,
            "wave_vector_x": local_kx,
            "wave_vector_y": local_ky,
            "wave_vector_magnitude": k,
            "radius_from_source": radius,
        })