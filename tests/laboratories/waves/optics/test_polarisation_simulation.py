
import math

import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult

from labbench.laboratories.waves.optics.polarisation_simulation import (
    PolarisationConfig,
    PolarisationSimulation,
)


def make_config(**overrides):
    parameters = {
        "incident_intensity": 100.0,
        "polarisation_angle": 0.0,
        "analyser_angle": 0.0,
        "initially_unpolarised": False,
    }
    parameters.update(overrides)
    return PolarisationConfig(**parameters)


def test_simulation_name():
    simulation = PolarisationSimulation(make_config())

    assert simulation.name == "Linear Polarisation"


def test_simulation_inputs():
    config = make_config()
    simulation = PolarisationSimulation(config)

    assert simulation.inputs["incident_intensity"] == 100.0
    assert simulation.inputs["polarisation_angle"] == 0.0
    assert simulation.inputs["analyser_angle"] == 0.0
    assert simulation.inputs["initially_unpolarised"] is False


def test_simulation_inputs_are_read_only():
    simulation = PolarisationSimulation(make_config())

    with pytest.raises(TypeError):
        simulation.inputs["incident_intensity"] = 50.0


def test_simulation_execution():
    simulation = PolarisationSimulation(make_config())
    results = simulation.execute()

    assert results["relative_angle"] == 0.0
    assert results["transmitted_intensity"] == pytest.approx(100.0)
    assert results["transmission_fraction"] == pytest.approx(1.0)
    assert results["extinction"] is False


def test_simulation_at_45_degrees():
    simulation = PolarisationSimulation(
        make_config(analyser_angle=math.pi / 4)
    )

    results = simulation.execute()

    assert results["transmitted_intensity"] == pytest.approx(50.0)
    assert results["transmission_fraction"] == pytest.approx(0.5)


def test_simulation_at_perpendicular_axes():
    simulation = PolarisationSimulation(
        make_config(analyser_angle=math.pi / 2)
    )

    results = simulation.execute()

    assert results["transmitted_intensity"] == pytest.approx(0.0)
    assert results["extinction"] is True


def test_simulation_for_unpolarised_light():
    simulation = PolarisationSimulation(
        make_config(initially_unpolarised=True)
    )

    results = simulation.execute()

    assert results["transmitted_intensity"] == pytest.approx(50.0)
    assert results["transmission_fraction"] == pytest.approx(0.5)
    assert results["extinction"] is False


def test_simulation_returns_expected_keys():
    simulation = PolarisationSimulation(make_config())

    assert set(simulation.execute()) == {
        "relative_angle",
        "transmitted_intensity",
        "transmission_fraction",
        "extinction",
    }


def test_simulation_implements_protocol():
    simulation = PolarisationSimulation(make_config())

    assert isinstance(simulation, Simulation)


def test_engine_executes_simulation():
    simulation = PolarisationSimulation(make_config())

    engine = SimulationEngine()
    result = engine.run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.outputs["transmitted_intensity"] == pytest.approx(100.0)


def test_invalid_config_type_is_rejected():
    with pytest.raises(TypeError):
        PolarisationSimulation("invalid")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("incident_intensity", -1.0),
        ("incident_intensity", float("nan")),
        ("incident_intensity", float("inf")),
        ("incident_intensity", True),
        ("polarisation_angle", float("nan")),
        ("analyser_angle", float("inf")),
        ("initially_unpolarised", 1),
        ("initially_unpolarised", "yes"),
    ],
)
def test_invalid_config_values_are_rejected(field, value):
    parameters = {
        "incident_intensity": 100.0,
        "polarisation_angle": 0.0,
        "analyser_angle": 0.0,
        "initially_unpolarised": False,
    }
    parameters[field] = value

    with pytest.raises(ValueError):
        PolarisationConfig(**parameters)