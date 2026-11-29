
"""Simulation adapter for single-slit Fraunhofer diffraction."""

from dataclasses import dataclass
from typing import Mapping

from labbench.laboratories.waves.interactions.diffraction import (
    SingleSlitDiffraction,
)


@dataclass(frozen=True, slots=True)
class SingleSlitDiffractionConfig:
    """Configuration for a single-slit diffraction experiment."""

    slit_width: float
    wavelength: float
    incident_amplitude: float
    observation_angle: float
    maximum_order: int


class SingleSlitDiffractionSimulation:
    """Adapt single-slit diffraction to the simulation engine."""

    def __init__(self, config: SingleSlitDiffractionConfig) -> None:
        if not isinstance(config, SingleSlitDiffractionConfig):
            raise TypeError(
                "Config must be a SingleSlitDiffractionConfig."
            )

        self._config = config

    @property
    def name(self) -> str:
        return "Single-Slit Fraunhofer Diffraction"

    @property
    def inputs(self) -> Mapping[str, object]:
        return {
            "slit_width": self._config.slit_width,
            "wavelength": self._config.wavelength,
            "incident_amplitude": self._config.incident_amplitude,
            "observation_angle": self._config.observation_angle,
            "maximum_order": self._config.maximum_order,
        }

    def execute(self) -> Mapping[str, object]:
        diffraction = SingleSlitDiffraction(
            slit_width=self._config.slit_width,
            wavelength=self._config.wavelength,
            incident_amplitude=self._config.incident_amplitude,
        )

        return {
            "diffraction_parameter": diffraction.diffraction_parameter(
                self._config.observation_angle
            ),
            "intensity": diffraction.intensity(
                self._config.observation_angle
            ),
            "relative_intensity": diffraction.relative_intensity(
                self._config.observation_angle
            ),
            "minimum_angles": diffraction.minimum_angles(
                self._config.maximum_order
            ),
        }
