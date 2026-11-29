
"""Simulation adapter for optical interference experiments."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.core.simulation.engine import Simulation
from labbench.core.validation import validate_finite

from labbench.laboratories.waves.optics.optical_interference import (
    OpticalInterference,
)


@dataclass(frozen=True, slots=True)
class OpticalInterferenceConfig:
    """Configuration for a two-wave optical interference experiment."""

    amplitude_1: float
    amplitude_2: float
    wavelength: float
    path_difference: float
    phase_offset: float = 0.0

    def __post_init__(self) -> None:
        validate_finite("Amplitude 1", self.amplitude_1, minimum=0)
        validate_finite("Amplitude 2", self.amplitude_2, minimum=0)

        validate_finite(
            "Wavelength",
            self.wavelength,
            minimum=0,
            strictly_greater=True,
        )

        validate_finite("Path difference", self.path_difference)
        validate_finite("Phase offset", self.phase_offset)


class OpticalInterferenceSimulation:
    """Adapt optical interference to the LabBench simulation interface."""

    def __init__(self, config: OpticalInterferenceConfig) -> None:
        if not isinstance(config, OpticalInterferenceConfig):
            raise TypeError("config must be an OpticalInterferenceConfig.")

        self._config = config

    @property
    def name(self) -> str:
        return "Optical Interference"

    @property
    def inputs(self) -> Mapping[str, object]:
        return MappingProxyType({
            "amplitude_1": self._config.amplitude_1,
            "amplitude_2": self._config.amplitude_2,
            "wavelength": self._config.wavelength,
            "path_difference": self._config.path_difference,
            "phase_offset": self._config.phase_offset,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config

        model = OpticalInterference(
            amplitude_1=config.amplitude_1,
            amplitude_2=config.amplitude_2,
            wavelength=config.wavelength,
            path_difference=config.path_difference,
            phase_offset=config.phase_offset,
        )

        return MappingProxyType({
            "phase_difference": model.phase_difference,
            "resultant_amplitude": model.resultant_amplitude,
            "intensity": model.intensity,
            "maximum_intensity": model.maximum_intensity,
            "minimum_intensity": model.minimum_intensity,
            "relative_intensity": model.relative_intensity,
            "is_constructive": model.is_constructive,
            "is_destructive": model.is_destructive,
        })
