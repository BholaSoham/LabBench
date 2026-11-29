
"""Simulation adapter for wave refraction."""

from dataclasses import dataclass
from typing import Mapping

from labbench.laboratories.waves.interactions.refraction import WaveRefraction


@dataclass(frozen=True, slots=True)
class WaveRefractionConfig:
    """Configuration for a wave refraction experiment."""

    refractive_index_1: float
    refractive_index_2: float
    incident_angle: float


class WaveRefractionSimulation:
    """Adapt wave refraction to the simulation engine."""

    def __init__(self, config: WaveRefractionConfig) -> None:
        if not isinstance(config, WaveRefractionConfig):
            raise TypeError("Config must be a WaveRefractionConfig.")

        self._config = config

    @property
    def name(self) -> str:
        return "Wave Refraction"

    @property
    def inputs(self) -> Mapping[str, object]:
        return {
            "refractive_index_1": self._config.refractive_index_1,
            "refractive_index_2": self._config.refractive_index_2,
            "incident_angle": self._config.incident_angle,
        }

    def execute(self) -> Mapping[str, object]:
        refraction = WaveRefraction(
            refractive_index_1=self._config.refractive_index_1,
            refractive_index_2=self._config.refractive_index_2,
            incident_angle=self._config.incident_angle,
        )

        return {
            "incident_angle": refraction.incident_angle,
            "incident_angle_degrees": refraction.incidence_angle_degrees,
            "refracted_angle": refraction.refracted_angle,
            "refracted_angle_degrees": refraction.refracted_angle_degrees,
            "critical_angle": refraction.critical_angle,
            "critical_angle_degrees": refraction.critical_angle_degrees,
            "is_total_internal_reflection": (
                refraction.is_total_internal_reflection
            ),
        }
