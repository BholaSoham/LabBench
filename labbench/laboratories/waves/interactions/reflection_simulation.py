
"""Simulation adapter for wave reflection and transmission."""

from dataclasses import dataclass
from typing import Mapping
from labbench.laboratories.waves.interactions.reflection import WaveBoundary


@dataclass(frozen=True, slots=True)
class WaveBoundaryConfig:
    """Configuration for a wave-boundary experiment."""

    impedance_1: float
    impedance_2: float
    incident_amplitude: float


class WaveBoundarySimulation:
    """Adapt a wave-boundary experiment to the simulation engine."""

    def __init__(self, config: WaveBoundaryConfig) -> None:
        if not isinstance(config, WaveBoundaryConfig):
            raise TypeError("Config must be a WaveBoundaryConfig.")

        self._config = config

    @property
    def name(self) -> str:
        return "Wave Reflection and Transmission"

    @property
    def inputs(self) -> Mapping[str, object]:
        return {
            "impedance_1": self._config.impedance_1,
            "impedance_2": self._config.impedance_2,
            "incident_amplitude": self._config.incident_amplitude,
        }

    def execute(self) -> Mapping[str, object]:
        boundary = WaveBoundary(
            impedance_1=self._config.impedance_1,
            impedance_2=self._config.impedance_2,
            incident_amplitude=self._config.incident_amplitude,
        )

        return {
            "reflection_coefficient": boundary.reflection_coefficient,
            "transmission_coefficient": boundary.transmission_coefficient,
            "reflected_amplitude": boundary.reflected_amplitude,
            "transmitted_amplitude": boundary.transmitted_amplitude,
            "reflected_energy_fraction": boundary.reflected_energy_fraction,
            "transmitted_energy_fraction": boundary.transmitted_energy_fraction,
            "energy_balance": boundary.energy_balance,
        }
