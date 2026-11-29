
"""Simulation adapter for linear polarisation experiments."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.core.simulation.engine import Simulation
from labbench.core.validation import validate_finite

from labbench.laboratories.waves.optics.polarisation import (
    LinearPolarisation,
)


@dataclass(frozen=True, slots=True)
class PolarisationConfig:
    """Configuration for a linear polarisation experiment."""

    incident_intensity: float
    polarisation_angle: float
    analyser_angle: float
    initially_unpolarised: bool = False

    def __post_init__(self) -> None:
        validate_finite(
            "Incident intensity",
            self.incident_intensity,
            minimum=0,
        )
        validate_finite("Polarisation angle", self.polarisation_angle)
        validate_finite("Analyser angle", self.analyser_angle)

        if not isinstance(self.initially_unpolarised, bool):
            raise ValueError(
                "Initially unpolarised must be a boolean."
            )


class PolarisationSimulation:
    """Adapt linear polarisation to the LabBench simulation interface."""

    def __init__(self, config: PolarisationConfig) -> None:
        if not isinstance(config, PolarisationConfig):
            raise TypeError("config must be a PolarisationConfig.")

        self._config = config

    @property
    def name(self) -> str:
        return "Linear Polarisation"

    @property
    def inputs(self) -> Mapping[str, object]:
        return MappingProxyType({
            "incident_intensity": self._config.incident_intensity,
            "polarisation_angle": self._config.polarisation_angle,
            "analyser_angle": self._config.analyser_angle,
            "initially_unpolarised": self._config.initially_unpolarised,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config

        model = LinearPolarisation(
            incident_intensity=config.incident_intensity,
            polarisation_angle=config.polarisation_angle,
            analyser_angle=config.analyser_angle,
            initially_unpolarised=config.initially_unpolarised,
        )

        return MappingProxyType({
            "relative_angle": model.relative_angle,
            "transmitted_intensity": model.transmitted_intensity,
            "transmission_fraction": model.transmission_fraction,
            "extinction": model.extinction,
        })
