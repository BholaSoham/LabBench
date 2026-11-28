"""Simulation adapter for one-dimensional standing waves."""
from dataclasses import dataclass
from typing import Mapping
from labbench.laboratories.waves.one_dimensional.standing import (
    StandingWave,
)

@dataclass(frozen=True, slots=True)
class StandingWaveConfig:
    """Configuration for a standing-wave experiment."""

    length: float
    wave_speed: float
    amplitude: float
    mode: int
    position: float
    time: float

class StandingWaveSimulation:
    """Adapt a standing-wave experiment to the simulation engine."""

    def __init__(self, config: StandingWaveConfig) -> None:
        if not isinstance(config, StandingWaveConfig):
            raise TypeError("Config must be a StandingWaveConfig.")
        self._config = config
    
    @property
    def name(self) -> str:
        return "One-Dimensional Standing Wave"

    @property
    def inputs(self) -> Mapping[str, object]:
        return {
            "length": self._config.length,
            "wave_speed": self._config.wave_speed,
            "amplitude": self._config.amplitude,
            "mode": self._config.mode,
            "position": self._config.position,
            "time": self._config.time,
        }

    def execute(self) -> Mapping[str, object]:
        wave = StandingWave(
            length=self._config.length,
            wave_speed=self._config.wave_speed,
            amplitude=self._config.amplitude,
            mode=self._config.mode,
        )

        return {
            "wavelength": wave.wavelength,
            "frequency": wave.frequency,
            "angular_frequency": wave.angular_frequency,
            "wave_number": wave.wave_number,
            "displacement": wave.displacement(
                position=self._config.position,
                time=self._config.time,
            ),
            "node_positions": wave.node_positions(),
            "antinode_positions": wave.antinode_positions(),
            "maximum_amplitude": wave.maximum_amplitude_at(
                self._config.position
            ),
        }
