
import math

import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult

from labbench.laboratories.waves.optics.optical_interference_simulation import (
    OpticalInterferenceConfig,
    OpticalInterferenceSimulation,
)


def make_config(**overrides):
    parameters = {
        "amplitude_1": 1.0,
        "amplitude_2": 1.0,
        "wavelength": 500e-9,
        "path_difference": 0.0,
        "phase_offset": 0.0,
    }
    parameters.update(overrides)
    return OpticalInterferenceConfig(**parameters)


def test_simulation_name():
    simulation = OpticalInterferenceSimulation(make_config())

    assert simulation.name == "Optical Interference"


def test_simulation_inputs():
    config = make_config()
    simulation = OpticalInterferenceSimulation(config)

    assert simulation.inputs["amplitude_1"] == config.amplitude_1
    assert simulation.inputs["amplitude_2"] == config.amplitude_2
    assert simulation.inputs["wavelength"] == config.wavelength
    assert simulation.inputs["path_difference"] == config.path_difference
    assert simulation.inputs["phase_offset"] == config.phase_offset


def test_simulation_inputs_are_read_only():
    simulation = OpticalInterferenceSimulation(make_config())

    with pytest.raises(TypeError):
        simulation.inputs["wavelength"] = 1.0


def test_simulation_execution():
    simulation = OpticalInterferenceSimulation(make_config())
    results = simulation.execute()

    assert results["phase_difference"] == 0.0
    assert results["resultant_amplitude"] == pytest.approx(2.0)
    assert results["intensity"] == pytest.approx(4.0)
    assert results["maximum_intensity"] == pytest.approx(4.0)
    assert results["minimum_intensity"] == pytest.approx(0.0)
    assert results["relative_intensity"] == pytest.approx(1.0)
    assert results["is_constructive"] is True
    assert results["is_destructive"] is False


def test_simulation_destructive_interference():
    config = make_config(path_difference=250e-9)
    simulation = OpticalInterferenceSimulation(config)

    results = simulation.execute()

    assert results["intensity"] == pytest.approx(0.0)
    assert results["is_destructive"] is True


def test_simulation_returns_expected_keys():
    simulation = OpticalInterferenceSimulation(make_config())

    assert set(simulation.execute()) == {
        "phase_difference",
        "resultant_amplitude",
        "intensity",
        "maximum_intensity",
        "minimum_intensity",
        "relative_intensity",
        "is_constructive",
        "is_destructive",
    }


def test_simulation_implements_protocol():
    simulation = OpticalInterferenceSimulation(make_config())

    assert isinstance(simulation, Simulation)


def test_engine_executes_simulation():
    simulation = OpticalInterferenceSimulation(make_config())

    engine = SimulationEngine()
    result = engine.run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.outputs["intensity"] == pytest.approx(4.0)


def test_invalid_config_type_is_rejected():
    with pytest.raises(TypeError):
        OpticalInterferenceSimulation("invalid")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("amplitude_1", -1.0),
        ("amplitude_1", float("nan")),
        ("amplitude_2", -1.0),
        ("amplitude_2", float("inf")),
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("path_difference", float("nan")),
        ("phase_offset", float("inf")),
        ("amplitude_1", True),
    ],
)
def test_invalid_config_values_are_rejected(field, value):
    parameters = {
        "amplitude_1": 1.0,
        "amplitude_2": 1.0,
        "wavelength": 500e-9,
        "path_difference": 0.0,
        "phase_offset": 0.0,
    }
    parameters[field] = value

    with pytest.raises(ValueError):
        OpticalInterferenceConfig(**parameters)
