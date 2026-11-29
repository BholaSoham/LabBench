
import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult
from labbench.laboratories.waves.interactions.boundary_conditions_simulation import (
    StringBoundaryConditionConfig,
    StringBoundaryConditionSimulation,
)


def make_config(**overrides):
    values = {
        "incident_amplitude": 2.0,
        "boundary_type": "fixed",
    }
    values.update(overrides)
    return StringBoundaryConditionConfig(**values)


def test_config_accepts_valid_values():
    assert make_config().boundary_type == "fixed"


def test_config_rejects_invalid_boundary():
    with pytest.raises(ValueError):
        make_config(boundary_type="rigid")


def test_config_rejects_negative_amplitude():
    with pytest.raises(ValueError):
        make_config(incident_amplitude=-1.0)


def test_simulation_rejects_invalid_config_type():
    with pytest.raises(TypeError):
        StringBoundaryConditionSimulation("invalid")


def test_simulation_satisfies_protocol():
    assert isinstance(
        StringBoundaryConditionSimulation(make_config()),
        Simulation,
    )


def test_simulation_name():
    assert (
        StringBoundaryConditionSimulation(make_config()).name
        == "String Boundary Conditions"
    )


def test_inputs_are_read_only():
    simulation = StringBoundaryConditionSimulation(make_config())
    with pytest.raises(TypeError):
        simulation.inputs["boundary_type"] = "free"


def test_execute_returns_fixed_boundary_outputs():
    outputs = StringBoundaryConditionSimulation(make_config()).execute()

    assert outputs["reflection_coefficient"] == -1.0
    assert outputs["reflected_amplitude"] == -2.0
    assert outputs["reflected_energy_fraction"] == 1.0
    assert outputs["absorbed_energy_fraction"] == 0.0
    assert outputs["boundary_displacement_amplitude"] == pytest.approx(0.0)


def test_execute_returns_free_boundary_outputs():
    outputs = StringBoundaryConditionSimulation(
        make_config(boundary_type="free")
    ).execute()

    assert outputs["reflection_coefficient"] == 1.0
    assert outputs["reflected_amplitude"] == 2.0
    assert outputs["boundary_displacement_amplitude"] == 4.0


def test_execute_returns_absorbing_boundary_outputs():
    outputs = StringBoundaryConditionSimulation(
        make_config(boundary_type="absorbing")
    ).execute()

    assert outputs["reflection_coefficient"] == 0.0
    assert outputs["reflected_amplitude"] == 0.0
    assert outputs["reflected_energy_fraction"] == 0.0
    assert outputs["absorbed_energy_fraction"] == 1.0


def test_execute_outputs_are_read_only():
    outputs = StringBoundaryConditionSimulation(make_config()).execute()
    with pytest.raises(TypeError):
        outputs["reflected_amplitude"] = 100.0


def test_engine_runs_boundary_simulation():
    engine = SimulationEngine()
    result = engine.run(StringBoundaryConditionSimulation(make_config()))

    assert isinstance(result, SimulationResult)
    assert result.simulation_name == "String Boundary Conditions"


def test_engine_result_contains_inputs_and_outputs():
    engine = SimulationEngine()
    result = engine.run(StringBoundaryConditionSimulation(make_config()))

    assert result.inputs["boundary_type"] == "fixed"
    assert result.outputs["reflected_amplitude"] == -2.0
