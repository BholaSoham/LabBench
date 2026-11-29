
"""Simulation adapter for thin-film interference experiments."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.core.simulation.engine import Simulation
from labbench.core.validation import validate_finite

from labbench.laboratories.waves.optics.thin_film_interference import (
    ThinFilmInterference,
)


@dataclass(frozen=True, slots=True)
class ThinFilmInterferenceConfig:
    """Configuration for a thin-film interference experiment."""

    wavelength: float
    film_thickness: float
    film_refractive_index: float
    incident_angle: float = 0.0
    surrounding_refractive_index: float = 1.0
    substrate_refractive_index: float = 1.5
    incident_intensity: float = 1.0

    def __post_init__(self) -> None:
        for name, value in (
            ("Wavelength", self.wavelength),
            ("Film thickness", self.film_thickness),
            ("Film refractive index", self.film_refractive_index),
            ("Surrounding refractive index", self.surrounding_refractive_index),
            ("Substrate refractive index", self.substrate_refractive_index),
        ):
            validate_finite(name, value, minimum=0, strictly_greater=True)

        validate_finite("Incident angle", self.incident_angle)
        validate_finite("Incident intensity", self.incident_intensity, minimum=0)

        import math

        if not 0.0 <= self.incident_angle < math.pi / 2:
            raise ValueError("Incident angle must be in [0, pi/2).")


class ThinFilmInterferenceSimulation:
    """Adapt thin-film interference to the LabBench simulation interface."""

    def __init__(self, config: ThinFilmInterferenceConfig) -> None:
        if not isinstance(config, ThinFilmInterferenceConfig):
            raise TypeError(
                "config must be a ThinFilmInterferenceConfig."
            )

        self._config = config

    @property
    def name(self) -> str:
        return "Thin-Film Interference"

    @property
    def inputs(self) -> Mapping[str, object]:
        return MappingProxyType({
            "wavelength": self._config.wavelength,
            "film_thickness": self._config.film_thickness,
            "film_refractive_index": self._config.film_refractive_index,
            "incident_angle": self._config.incident_angle,
            "surrounding_refractive_index": (
                self._config.surrounding_refractive_index
            ),
            "substrate_refractive_index": (
                self._config.substrate_refractive_index
            ),
            "incident_intensity": self._config.incident_intensity,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config

        model = ThinFilmInterference(
            wavelength=config.wavelength,
            film_thickness=config.film_thickness,
            film_refractive_index=config.film_refractive_index,
            incident_angle=config.incident_angle,
            surrounding_refractive_index=config.surrounding_refractive_index,
            substrate_refractive_index=config.substrate_refractive_index,
            incident_intensity=config.incident_intensity,
        )

        return MappingProxyType({
            "refraction_angle": model.refraction_angle,
            "optical_path_difference": model.optical_path_difference,
            "phase_difference": model.phase_difference,
            "reflected_relative_intensity": (
                model.reflected_relative_intensity
            ),
            "transmitted_relative_intensity": (
                model.transmitted_relative_intensity
            ),
            "reflected_intensity": model.reflected_intensity,
            "transmitted_intensity": model.transmitted_intensity,
        })
