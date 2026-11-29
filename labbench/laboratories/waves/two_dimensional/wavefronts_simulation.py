
"""Simulation adapter for two-dimensional plane and circular wavefronts."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.core.validation import validate_finite
from labbench.laboratories.waves.two_dimensional import wavefronts


@dataclass(frozen=True, slots=True)
class WavefrontConfig:
    """Configuration for a plane or circular wavefront experiment."""

    wave_type: str
    wavelength: float
    frequency: float
    time: float = 0.0
    wavefront_index: int = 0
    phase: float = 0.0
    origin_x: float = 0.0
    origin_y: float = 0.0
    propagation_angle: float = 0.0
    direction: int = 1
    tangential_offset: float = 0.0
    sample_count: int = 64

    def __post_init__(self) -> None:
        """Validate the wavefront experiment configuration."""
        if self.wave_type not in ("plane", "circular"):
            raise ValueError("Wave type must be 'plane' or 'circular'.")

        validate_finite(
            "Wavelength",
            self.wavelength,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Frequency",
            self.frequency,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite("Time", self.time, minimum=0)
        validate_finite("Initial phase", self.phase)
        validate_finite("Origin x", self.origin_x)
        validate_finite("Origin y", self.origin_y)
        validate_finite("Propagation angle", self.propagation_angle)
        validate_finite("Tangential offset", self.tangential_offset)

        if (
            isinstance(self.wavefront_index, bool)
            or not isinstance(self.wavefront_index, int)
            or self.wavefront_index < 0
        ):
            raise ValueError(
                "Wavefront index must be a non-negative integer."
            )

        if isinstance(self.direction, bool) or not isinstance(
            self.direction, int
        ):
            raise ValueError("Direction must be an integer: +1 or -1.")
        if self.direction not in (-1, 1):
            raise ValueError("Direction must be either +1 or -1.")

        if (
            isinstance(self.sample_count, bool)
            or not isinstance(self.sample_count, int)
            or self.sample_count < 3
        ):
            raise ValueError("Sample count must be an integer of at least 3.")

        if self.wave_type == "circular":
            radius = wavefronts.circular_wavefront_radius(
                self.wavelength,
                self.frequency,
                self.time,
                self.wavefront_index,
                self.phase,
            )
            if radius < 0.0:
                raise ValueError("Circular wavefront radius cannot be negative.")


class WavefrontSimulation:
    """Adapt a 2D wavefront experiment to the LabBench interface."""

    def __init__(self, config: WavefrontConfig) -> None:
        if not isinstance(config, WavefrontConfig):
            raise TypeError("config must be a WavefrontConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Two-Dimensional Wavefronts"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "wave_type": config.wave_type,
            "wavelength": config.wavelength,
            "frequency": config.frequency,
            "time": config.time,
            "wavefront_index": config.wavefront_index,
            "phase": config.phase,
            "origin_x": config.origin_x,
            "origin_y": config.origin_y,
            "propagation_angle": config.propagation_angle,
            "direction": config.direction,
            "tangential_offset": config.tangential_offset,
            "sample_count": config.sample_count,
        })

    def execute(self) -> Mapping[str, object]:
        """Calculate wavefront properties and representative coordinates."""
        config = self._config

        speed = wavefronts.phase_velocity(
            config.frequency,
            config.wavelength,
        )
        k = wavefronts.wave_number(config.wavelength)
        omega = wavefronts.angular_frequency(config.frequency)
        spacing = wavefronts.wavefront_spacing(config.wavelength)

        if config.wave_type == "plane":
            offset = wavefronts.plane_wavefront_offset(
                config.wavelength,
                config.frequency,
                config.time,
                config.wavefront_index,
                config.phase,
            )
            point = wavefronts.plane_wavefront_point(
                wavelength=config.wavelength,
                frequency=config.frequency,
                time=config.time,
                propagation_angle=config.propagation_angle,
                origin_x=config.origin_x,
                origin_y=config.origin_y,
                wavefront_index=config.wavefront_index,
                phase=config.phase,
                direction=config.direction,
                tangential_offset=config.tangential_offset,
            )
            normal_x = config.direction * __import__("math").cos(
                config.propagation_angle
            )
            normal_y = config.direction * __import__("math").sin(
                config.propagation_angle
            )
            radius = None
            points = (point,)
        else:
            radius = wavefronts.circular_wavefront_radius(
                config.wavelength,
                config.frequency,
                config.time,
                config.wavefront_index,
                config.phase,
            )
            points = wavefronts.circular_wavefront_points(
                wavelength=config.wavelength,
                frequency=config.frequency,
                time=config.time,
                origin_x=config.origin_x,
                origin_y=config.origin_y,
                wavefront_index=config.wavefront_index,
                phase=config.phase,
                sample_count=config.sample_count,
            )
            offset = None
            normal_x = None
            normal_y = None

        return MappingProxyType({
            "wave_number": k,
            "angular_frequency": omega,
            "phase_velocity": speed,
            "wavefront_spacing": spacing,
            "wavefront_offset": offset,
            "wavefront_radius": radius,
            "propagation_normal_x": normal_x,
            "propagation_normal_y": normal_y,
            "representative_points": points,
            "wavefront_type": config.wave_type,
        })
