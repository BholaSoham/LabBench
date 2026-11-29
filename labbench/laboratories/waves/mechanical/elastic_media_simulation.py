
"""Simulation adapter for longitudinal waves in elastic media."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from labbench.core.validation import validate_finite
from labbench.laboratories.waves.mechanical import elastic_media


@dataclass(frozen=True, slots=True)
class ElasticMediaConfig:
    """Configuration for a longitudinal harmonic wave in an elastic rod."""

    amplitude: float
    density: float
    youngs_modulus: float
    frequency: float
    position: float = 0.0
    time: float = 0.0
    phase: float = 0.0
    direction: int = 1

    def __post_init__(self) -> None:
        validate_finite("Amplitude", self.amplitude, minimum=0)
        validate_finite(
            "Density", self.density, minimum=0, strictly_greater=True
        )
        validate_finite(
            "Young's modulus",
            self.youngs_modulus,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Frequency", self.frequency, minimum=0, strictly_greater=True
        )
        validate_finite("Position", self.position)
        validate_finite("Time", self.time, minimum=0)
        validate_finite("Initial phase", self.phase)

        if isinstance(self.direction, bool) or not isinstance(
            self.direction, int
        ):
            raise ValueError("Direction must be an integer: +1 or -1.")
        if self.direction not in (-1, 1):
            raise ValueError("Direction must be either +1 or -1.")


class ElasticMediaSimulation:
    """Adapt an elastic-media wave experiment to the LabBench interface."""

    def __init__(self, config: ElasticMediaConfig):
        if not isinstance(config, ElasticMediaConfig):
            raise TypeError("config must be an ElasticMediaConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Longitudinal Wave in Elastic Media"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "amplitude": config.amplitude,
            "density": config.density,
            "youngs_modulus": config.youngs_modulus,
            "frequency": config.frequency,
            "position": config.position,
            "time": config.time,
            "phase": config.phase,
            "direction": config.direction,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config
        args = (
            config.amplitude,
            config.density,
            config.youngs_modulus,
            config.frequency,
            config.position,
            config.time,
            config.phase,
            config.direction,
        )

        speed = elastic_media.wave_speed(
            config.density, config.youngs_modulus
        )
        wave_length = elastic_media.wavelength(
            config.density, config.youngs_modulus, config.frequency
        )

        return MappingProxyType({
            "wave_speed": speed,
            "wavelength": wave_length,
            "wave_number": elastic_media.wave_number(wave_length),
            "angular_frequency": elastic_media.angular_frequency(
                config.frequency
            ),
            "displacement": elastic_media.displacement(*args),
            "particle_velocity": elastic_media.particle_velocity(*args),
            "particle_acceleration": elastic_media.particle_acceleration(
                *args
            ),
            "strain": elastic_media.strain(*args),
            "stress": elastic_media.stress(*args),
            "energy_density": MappingProxyType(
                elastic_media.energy_density(*args)
            ),
        })
