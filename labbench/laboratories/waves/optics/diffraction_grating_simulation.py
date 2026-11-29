
"""Simulation adapter for diffraction grating experiments."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.core.simulation.engine import Simulation
from labbench.core.validation import validate_finite

from labbench.laboratories.waves.optics.diffraction_grating import (
    DiffractionGrating,
)


@dataclass(frozen=True, slots=True)
class DiffractionGratingConfig:
    """Configuration for a diffraction grating experiment."""

    slit_separation: float
    wavelength: float
    number_of_slits: int
    observation_angle: float
    amplitude: float = 1.0

    def __post_init__(self) -> None:
        validate_finite(
            "Slit separation",
            self.slit_separation,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Wavelength",
            self.wavelength,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite("Amplitude", self.amplitude, minimum=0)
        validate_finite("Observation angle", self.observation_angle)

        if (
            isinstance(self.number_of_slits, bool)
            or not isinstance(self.number_of_slits, int)
            or self.number_of_slits < 2
        ):
            raise ValueError("Number of slits must be an integer of at least 2.")


class DiffractionGratingSimulation:
    """Adapt a diffraction grating model to the simulation interface."""

    def __init__(self, config: DiffractionGratingConfig) -> None:
        if not isinstance(config, DiffractionGratingConfig):
            raise TypeError("config must be a DiffractionGratingConfig.")

        self._config = config

    @property
    def name(self) -> str:
        return "Diffraction Grating"

    @property
    def inputs(self) -> Mapping[str, object]:
        return MappingProxyType({
            "slit_separation": self._config.slit_separation,
            "wavelength": self._config.wavelength,
            "number_of_slits": self._config.number_of_slits,
            "observation_angle": self._config.observation_angle,
            "amplitude": self._config.amplitude,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config

        model = DiffractionGrating(
            slit_separation=config.slit_separation,
            wavelength=config.wavelength,
            number_of_slits=config.number_of_slits,
            amplitude=config.amplitude,
        )

        return MappingProxyType({
            "phase_difference": model.phase_difference(
                config.observation_angle
            ),
            "intensity": model.intensity(
                config.observation_angle
            ),
            "relative_intensity": model.relative_intensity(
                config.observation_angle
            ),
            "observable_orders": model.observable_orders(),
        })
