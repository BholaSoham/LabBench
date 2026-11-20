"""Simulation execution contracts for LabBench"""
from collections.abc import Mapping
from time import perf_counter
from typing import Protocol, runtime_checkable

from labbench.core.simulation.results import SimulationResult


@runtime_checkable
class Simulation(Protocol):
    """Define the interface required by executable simulations"""

    @property
    def name(self) -> str:
        """Return the simulation's identifying name."""
        ...
    
    @property
    def inputs(self) -> Mapping[str,object]:
        """Return the configuration used by the simulation"""
        ...
    
    def execute(self) -> Mapping[str,object]:
        """Execute the simulation and return its calculated outputs."""
        ...

class SimulationEngine:
    """Execute simulations and package their results."""

    def run(self, simulation:Simulation) -> SimulationResult:
        """Run a simulation and return its structured result."""
        if not isinstance(simulation,Simulation):
            raise TypeError(
                "simulation must satisfy the Simulation protocol."
            )
        simulation_name = simulation.name
        simulation_inputs = simulation.inputs
        if not isinstance(simulation_inputs, Mapping):
            raise TypeError("simulation.inputs must be a mapping.")
        if not isinstance(simulation_name, str) or not simulation_name.strip():
            raise TypeError("simulation.name must be a non-empty string.")
        start_time = perf_counter()
        outputs = simulation.execute()
        end_time = perf_counter()
        if not isinstance(outputs, Mapping):
            raise TypeError("simulation.execute() must return a mapping.")
        execution_time = end_time - start_time
        return SimulationResult(
            simulation_name=simulation_name,
            inputs=simulation_inputs,
            outputs=outputs,
            execution_time_seconds=execution_time
        )
