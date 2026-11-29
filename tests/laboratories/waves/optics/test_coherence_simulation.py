
import math

import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult
from labbench.laboratories.waves.optics.coherence_simulation import (
    OpticalCoherenceConfig,
    OpticalCoherenceSimulation,
)


def make_config(**overrides):
    values = {
        "intensity_1": 1.0,
        "intensity_2": 1.0,
        "degree_of_coherence": 1.0,
        "phase_difference": 0.0,
    }
    values.update(overrides)
    return OpticalCoherenceConfig(**values)


def test_config_accepts_valid_values():
    config = make_config()
    assert config.intensity_1 == 1.0
    assert config.intensity_2 == 1.0
    assert config.degree_of_coherence == 1.0
    assert config.phase_difference == 0.0


def test_config_rejects_invalid_values():
    with pytest.raises(ValueError):
        make_config(degree_of_coherence=1.5)


def test_config_rejects_negative_intensity():
    with pytest.raises(ValueError):
        make_config(intensity_1=-1.0)


def test_config_rejects_non_finite_phase():
    with pytest.raises(ValueError):
        make_config(phase_difference=math.inf)


def test_simulation_rejects_invalid_config_type():
    with pytest.raises(TypeError):
        OpticalCoherenceSimulation(config="invalid")


def test_simulation_satisfies_protocol():
    simulation = OpticalCoherenceSimulation(make_config())
    assert isinstance(simulation, Simulation)


def test_simulation_has_correct_name():
    simulation = OpticalCoherenceSimulation(make_config())
    assert simulation.name == "Optical Coherence"


def test_simulation_exposes_configured_inputs():
    simulation = OpticalCoherenceSimulation(
        make_config(
            intensity_1=3.0,
            intensity_2=2.0,
            degree_of_coherence=0.75,
            phase_difference=0.5,
        )
    )

    assert dict(simulation.inputs) == {
        "intensity_1": 3.0,
        "intensity_2": 2.0,
        "degree_of_coherence": 0.75,
        "phase_difference": 0.5,
    }


def test_simulation_inputs_are_read_only():
    simulation = OpticalCoherenceSimulation(make_config())

    with pytest.raises(TypeError):
        simulation.inputs["intensity_1"] = 5.0


def test_execute_returns_expected_outputs():
    simulation = OpticalCoherenceSimulation(make_config())
    outputs = simulation.execute()

    assert outputs["coherence_state"] == "fully coherent"
    assert outputs["resultant_intensity"] == pytest.approx(4.0)
    assert outputs["maximum_intensity"] == pytest.approx(4.0)
    assert outputs["minimum_intensity"] == pytest.approx(0.0)
    assert outputs["fringe_visibility"] == pytest.approx(1.0)
    assert outputs["relative_intensity"] == pytest.approx(2.0)


def test_execute_returns_read_only_outputs():
    simulation = OpticalCoherenceSimulation(make_config())
    outputs = simulation.execute()

    with pytest.raises(TypeError):
        outputs["resultant_intensity"] = 100.0


def test_execute_handles_partial_coherence():
    simulation = OpticalCoherenceSimulation(
        make_config(degree_of_coherence=0.5)
    )
    outputs = simulation.execute()

    assert outputs["coherence_state"] == "partially coherent"
    assert outputs["resultant_intensity"] == pytest.approx(3.0)
    assert outputs["fringe_visibility"] == pytest.approx(0.5)


def test_execute_handles_incoherent_beams():
    simulation = OpticalCoherenceSimulation(
        make_config(degree_of_coherence=0.0)
    )
    outputs = simulation.execute()

    assert outputs["coherence_state"] == "incoherent"
    assert outputs["resultant_intensity"] == pytest.approx(2.0)
    assert outputs["fringe_visibility"] == pytest.approx(0.0)


def test_engine_runs_optical_coherence_simulation():
    simulation = OpticalCoherenceSimulation(make_config())

    engine = SimulationEngine()
    result = engine.run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.simulation_name == "Optical Coherence"


def test_engine_result_contains_configured_inputs():
    simulation = OpticalCoherenceSimulation(
        make_config(
            intensity_1=4.0,
            intensity_2=1.0,
            degree_of_coherence=0.8,
            phase_difference=math.pi,
        )
    )

    engine = SimulationEngine()
    result = engine.run(simulation)

    assert result.inputs["intensity_1"] == 4.0
    assert result.inputs["intensity_2"] == 1.0
    assert result.inputs["degree_of_coherence"] == 0.8
    assert result.inputs["phase_difference"] == math.pi


def test_engine_result_contains_calculated_outputs():
    simulation = OpticalCoherenceSimulation(make_config())

    engine = SimulationEngine()
    result = engine.run(simulation)

    assert result.outputs["resultant_intensity"] == pytest.approx(4.0)
    assert result.outputs["maximum_intensity"] == pytest.approx(4.0)
    assert result.outputs["minimum_intensity"] == pytest.approx(0.0)
    assert result.outputs["fringe_visibility"] == pytest.approx(1.0)


def test_engine_result_mappings_are_read_only():
    simulation = OpticalCoherenceSimulation(make_config())

    engine = SimulationEngine()
    result = engine.run(simulation)

    with pytest.raises(TypeError):
        result.outputs["resultant_intensity"] = 100.0

    with pytest.raises(TypeError):
        result.inputs["intensity_1"] = 100.0
