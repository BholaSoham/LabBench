
"""Simulation adapter for ideal string boundary conditions."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.laboratories.waves.interactions.boundary_conditions import (
    StringBoundaryCondition,
)


@dataclass(frozen=True, slots=True)
class StringBoundaryConditionConfig:
    """Configuration for an ideal string boundary experiment."""

    incident_amplitude: float
    boundary_type: str

    def __post_init__(self) -> None:
        StringBoundaryCondition(
            incident_amplitude=self.incident_amplitude,
            boundary_type=self.boundary_type,
        )


class StringBoundaryConditionSimulation:
    """Adapt string boundary calculations to the LabBench engine."""

    def __init__(self, config: StringBoundaryConditionConfig):
        if not isinstance(config, StringBoundaryConditionConfig):
            raise TypeError(
                "config must be a StringBoundaryConditionConfig."
            )
        self._config = config

    @property
    def name(self) -> str:
        return "String Boundary Conditions"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "incident_amplitude": config.incident_amplitude,
            "boundary_type": config.boundary_type,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config
        model = StringBoundaryCondition(
            incident_amplitude=config.incident_amplitude,
            boundary_type=config.boundary_type,
        )

        return MappingProxyType({
            "reflection_coefficient": model.reflection_coefficient,
            "reflected_amplitude": model.reflected_amplitude,
            "reflected_energy_fraction": model.reflected_energy_fraction,
            "absorbed_energy_fraction": model.absorbed_energy_fraction,
            "boundary_displacement_amplitude":
                model.boundary_displacement_amplitude,
        })
