"""Simulation adapter for one-dimensional  wave super-position."""

from dataclasses import dataclass
from typing import Mapping
from labbench.laboratories.waves.one_dimensional.superposition import (
    HarmonicWaveComponent, superposed_displacement
)

@dataclass(frozen=True, slots=True)
class WaveSuperpositionConfig:
    """Configuration for a one-dimensional wave superposition experiment."""

    waves: tuple[HarmonicWaveComponent, ...]
    position: float
    time: float

class WaveSuperpositionSimulation:
    """Adapt a wave superposition experiment to the simulation engine."""

    def __init__(self, config:WaveSuperpositionConfig) -> None:
        if not isinstance(config, WaveSuperpositionConfig):
            raise TypeError("Config must be a WaveSuperpositionConfig.")
        self._config = config
    
    @property
    def name(self) -> str:
        return "One-Dimensional Wave Superposition"

    @property
    def inputs(self) -> Mapping[str, object]:
        return {
            "waves": self._config.waves,
            "position": self._config.position,
            "time": self._config.time,
        }

    def execute(self) -> Mapping[str, object]:
        displacement = superposed_displacement(
            waves=self._config.waves,
            position=self._config.position,
            time=self._config.time,
        )

        return {
            "resultant_displacement": displacement,
            "number_of_waves": len(self._config.waves),
            "position": self._config.position,
            "time": self._config.time,
        }
