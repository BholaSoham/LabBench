import pytest
from dataclasses import FrozenInstanceError

from labbench.core.simulation.results import (
    SimulationResult
)

def test_simulation_result_stores_correct_calues():
    inputs = {
        "initial_speed": 20.0,
        "launch_angle_deg": 45.0
    }
    outputs = {
        "flight_time": 2.5,
        "maximum_height": 10.0
    }
    result = SimulationResult(
        simulation_name="Projectile",
        inputs=inputs,
        outputs=outputs,
        execution_time_seconds=0.002
    )
    assert result.simulation_name == "Projectile"
    assert result.inputs["initial_speed"] == 20.0
    assert result.outputs["flight_time"] == 2.5
    assert result.execution_time_seconds == 0.002

def test_simulation_result_does_not_allow_field_reassignment():
    result = SimulationResult(
        simulation_name="Projectile",
        inputs={"speed": 20.0},
        outputs={"range": 30.0},
        execution_time_seconds=0.002,
    )
    with pytest.raises(FrozenInstanceError):
        result.simulation_name = "Waves"



def test_simulation_result_inputs_are_read_only():
    result = SimulationResult(
        simulation_name="Projectile",
        inputs={"speed": 20.0},
        outputs={"range": 30.0},
        execution_time_seconds=0.002,
    )
    with pytest.raises(TypeError):
        result.inputs["speed"] = 50.0


def test_simulation_result_outputs_are_read_only():
    result = SimulationResult(
        simulation_name="Projectile",
        inputs={"speed": 20.0},
        outputs={"range": 30.0},
        execution_time_seconds=0.002,
    )
    with pytest.raises(TypeError):
        result.outputs["range"] = 100.0

def test_simulation_result_is_independent_of_original_dictionaries():
    inputs = {"speed": 20.0}
    outputs = {"range": 30.0}

    result = SimulationResult(
        simulation_name="Projectile",
        inputs=inputs,
        outputs=outputs,
        execution_time_seconds=0.002,
    )
    
    inputs["speed"] = 50.0
    outputs["range"] = 100.0
    assert result.inputs["speed"] == 20.0
    assert result.outputs["range"] == 30.0