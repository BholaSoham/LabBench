"""
Structured  results returned by LabBench simulations.
"""
from dataclasses import dataclass
from types import MappingProxyType
from collections.abc import Mapping

@dataclass(frozen=True, slots=True)
class SimulationResult:
    """Represent the output of a completed simulation.

    Attributes:
        simulation_name: Name identifying the executed simulation.
        inputs: Configuration values used during execution.
        outputs: Calculated results produced by the simulation.
        execution_time_seconds: Time spent executing the simulation.
    """
    simulation_name:str
    inputs:Mapping[str,object]
    outputs:Mapping[str,object]
    execution_time_seconds:float

    def __post_init__(self) -> None:
        """Create read-only copies of the input and output mappings."""
        object.__setattr__(
            self,"inputs", MappingProxyType(dict(self.inputs))
        )
        object.__setattr__(
            self, "outputs", MappingProxyType(dict(self.outputs))
        )
