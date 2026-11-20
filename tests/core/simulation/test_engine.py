import pytest
from labbench.core.simulation.engine import(
    Simulation, SimulationEngine
)
from labbench.core.simulation.results import SimulationResult

class FakeSimulation:
    """A minimal simulation used to test the Simulation protocol."""

    @property
    def name(self) -> str:
        return "Fake Simulation"

    @property
    def inputs(self) -> dict[str, object]:
        return {"value": 10}

    def execute(self) -> dict[str, object]:
        return {"result": 20}


class IncompleteSimulation:
    """An object that does not satisfy the Simulation protocol."""

    @property
    def name(self) -> str:
        return "Incomplete Simulation"


def test_valid_simulation_satisfies_protocol():
    simulation = FakeSimulation()

    assert isinstance(simulation, Simulation)


def test_incomplete_simulation_does_not_satisfy_protocol():
    simulation = IncompleteSimulation()

    assert not isinstance(simulation, Simulation)


def test_simulation_protocol_exposes_expected_values():
    simulation = FakeSimulation()

    assert simulation.name == "Fake Simulation"
    assert simulation.inputs == {"value": 10}
    assert simulation.execute() == {"result": 20}

def test_engine_returns_simulation_result():
    engine = SimulationEngine()
    simulation = FakeSimulation()
    result = engine.run(simulation)
    assert isinstance(result, SimulationResult)
    assert result.simulation_name == "Fake Simulation"
    assert result.inputs == {"value": 10}
    assert result.outputs == {"result": 20}
    assert result.execution_time_seconds >= 0.0    

def test_engine_rejects_objects_that_does_not_satisfy_protocol():
    engine = SimulationEngine()
    with pytest.raises(TypeError, match="Simulation protocol"):
        engine.run(object())
    
def test_engine_rejects_non_mapping_outputs():
    class InvalidOutputSimulation:
        name = "Invalid Output"
        inputs = {"value": 10}
        def execute(self):
            return "not a mapping"
    engine = SimulationEngine()
    with pytest.raises(TypeError, match="must return a mapping."):
        engine.run(InvalidOutputSimulation())


def test_engine_propagates_simulation_errors():
    class BrokenSimulation:
        name = "Broken Simulation"
        inputs = {"value": 10}
        def execute(self):
            raise ValueError("Physics calculation failed")
    engine = SimulationEngine()
    with pytest.raises(ValueError, match="Physics calculation failed"):
        engine.run(BrokenSimulation())


def test_engine_rejects_empty_simulation_name():
    class EmptyNameSimulation:
        name = ""
        inputs = {}
        def execute(self):
            return {}
    engine = SimulationEngine()
    with pytest.raises(TypeError, match="non-empty string"):
        engine.run(EmptyNameSimulation())


def test_engine_rejects_non_string_simulation_name():
    class InvalidNameSimulation:
        name = 123
        inputs = {}
        def execute(self):
            return {}
    engine = SimulationEngine()
    with pytest.raises(TypeError, match="non-empty string"):
        engine.run(InvalidNameSimulation())
