
"""Simulation adapter for Young's double-slit experiment."""

from dataclasses import dataclass
from typing import Mapping

from labbench.laboratories.waves.optics.young_double_slit import (
    YoungDoubleSlit,
)


@dataclass(frozen=True, slots=True)
class YoungDoubleSlitConfig:
    """Configuration for Young's double-slit experiment."""

    slit_separation: float
    wavelength: float
    screen_distance: float
    amplitude: float
    observation_angle: float
    screen_position: float
    minimum_order: int
    maximum_order: int


class YoungDoubleSlitSimulation:
    """Adapt Young's double-slit experiment to the simulation engine."""

    def __init__(self, config: YoungDoubleSlitConfig) -> None:
        if not isinstance(config, YoungDoubleSlitConfig):
            raise TypeError("Config must be a YoungDoubleSlitConfig.")

        self._config = config

    @property
    def name(self) -> str:
        return "Young's Double-Slit Experiment"

    @property
    def inputs(self) -> Mapping[str, object]:
        return {
            "slit_separation": self._config.slit_separation,
            "wavelength": self._config.wavelength,
            "screen_distance": self._config.screen_distance,
            "amplitude": self._config.amplitude,
            "observation_angle": self._config.observation_angle,
            "screen_position": self._config.screen_position,
            "minimum_order": self._config.minimum_order,
            "maximum_order": self._config.maximum_order,
        }

    def execute(self) -> Mapping[str, object]:
        experiment = YoungDoubleSlit(
            slit_separation=self._config.slit_separation,
            wavelength=self._config.wavelength,
            screen_distance=self._config.screen_distance,
            amplitude=self._config.amplitude,
        )

        return {
            "fringe_spacing": experiment.fringe_spacing,
            "angular_fringe_spacing": experiment.angular_fringe_spacing,
            "path_difference": experiment.path_difference(
                self._config.observation_angle
            ),
            "phase_difference": experiment.phase_difference(
                self._config.observation_angle
            ),
            "intensity_at_angle": experiment.intensity_at_angle(
                self._config.observation_angle
            ),
            "intensity_at_screen_position": (
                experiment.intensity_at_screen_position(
                    self._config.screen_position
                )
            ),
            "maximum_positions": experiment.maximum_positions(
                self._config.minimum_order,
                self._config.maximum_order,
            ),
            "minimum_positions": experiment.minimum_positions(
                self._config.minimum_order,
                self._config.maximum_order,
            ),
        }
