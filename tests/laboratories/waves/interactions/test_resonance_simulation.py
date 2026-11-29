
import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult
from labbench.laboratories.waves.interactions.resonance_simulation import (
    DrivenOscillatorConfig,
    DrivenOscillatorSimulation,
)


def make_config(**overrides):
    values = {
        "mass": 1.0,
        "spring_constant": 100.0,
        "damping_coefficient": 2.0,
        "driving_force_amplitude": 10.0,
        "driving_angular_frequency": 10.0,
    }
    values.update(overrides)
    return DrivenOscillatorConfig(**values)


def test_config_accepts_valid_values():
    assert make_config().mass == 1.0


def test_config_rejects_invalid_values():
    with pytest.raises(ValueError):
        make_config(mass=0.0)


def test_simulation_rejects_invalid_config_type():
    with pytest.raises(TypeError):
        DrivenOscillatorSimulation("invalid")


def test_simulation_satisfies_protocol():
    assert isinstance(DrivenOscillatorSimulation(make_config()), Simulation)


def test_simulation_name():
    assert (
        DrivenOscillatorSimulation(make_config()).name
        == "Driven Oscillator Resonance"
    )


def test_inputs_are_read_only():
    simulation = DrivenOscillatorSimulation(make_config())
    with pytest.raises(TypeError):
        simulation.inputs["mass"] = 5.0


def test_execute_returns_expected_outputs():
    outputs = DrivenOscillatorSimulation(make_config()).execute()

    assert outputs["natural_angular_frequency"] == pytest.approx(10.0)
    assert outputs["damping_ratio"] == pytest.approx(0.1)
    assert outputs["damping_regime"] == "underdamped"
    assert outputs["response_amplitude"] == pytest.approx(0.5)
    assert outputs["phase_lag"] == pytest.approx(1.5707963267948966)
    assert outputs["static_displacement"] == pytest.approx(0.1)


def test_execute_outputs_are_read_only():
    outputs = DrivenOscillatorSimulation(make_config()).execute()
    with pytest.raises(TypeError):
        outputs["response_amplitude"] = 100.0


def test_engine_runs_resonance_simulation():
    engine = SimulationEngine()
    result = engine.run(DrivenOscillatorSimulation(make_config()))

    assert isinstance(result, SimulationResult)
    assert result.simulation_name == "Driven Oscillator Resonance"


def test_engine_result_contains_inputs_and_outputs():
    engine = SimulationEngine()
    result = engine.run(DrivenOscillatorSimulation(make_config()))

    assert result.inputs["mass"] == 1.0
    assert result.outputs["response_amplitude"] == pytest.approx(0.5)


def test_engine_handles_absent_displacement_resonance_peak():
    config = make_config(damping_coefficient=15.0)
    engine = SimulationEngine()
    result = engine.run(DrivenOscillatorSimulation(config))

    assert result.outputs["displacement_resonance_frequency"] is None
