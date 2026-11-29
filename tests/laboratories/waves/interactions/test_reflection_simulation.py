
import pytest
from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult
from labbench.laboratories.waves.interactions.reflection_simulation import (
    WaveBoundaryConfig,
    WaveBoundarySimulation,
)


def make_config():
    return WaveBoundaryConfig(
        impedance_1=2.0,
        impedance_2=4.0,
        incident_amplitude=3.0,
    )


def test_simulation_name():
    assert WaveBoundarySimulation(make_config()).name == (
        "Wave Reflection and Transmission"
    )


def test_simulation_inputs():
    config = make_config()

    assert WaveBoundarySimulation(config).inputs == {
        "impedance_1": 2.0,
        "impedance_2": 4.0,
        "incident_amplitude": 3.0,
    }


def test_simulation_execution():
    result = WaveBoundarySimulation(make_config()).execute()

    assert result["reflection_coefficient"] == pytest.approx(1 / 3)
    assert result["transmission_coefficient"] == pytest.approx(2 / 3)
    assert result["reflected_amplitude"] == pytest.approx(1.0)
    assert result["transmitted_amplitude"] == pytest.approx(2.0)
    assert result["reflected_energy_fraction"] == pytest.approx(1 / 9)
    assert result["transmitted_energy_fraction"] == pytest.approx(8 / 9)
    assert result["energy_balance"] == pytest.approx(1.0)


def test_simulation_returns_expected_keys():
    result = WaveBoundarySimulation(make_config()).execute()

    assert set(result) == {
        "reflection_coefficient",
        "transmission_coefficient",
        "reflected_amplitude",
        "transmitted_amplitude",
        "reflected_energy_fraction",
        "transmitted_energy_fraction",
        "energy_balance",
    }


def test_simulation_rejects_invalid_config_type():
    with pytest.raises(TypeError):
        WaveBoundarySimulation({})


def test_simulation_implements_protocol():
    assert isinstance(WaveBoundarySimulation(make_config()), Simulation)


def test_engine_runs_boundary_simulation():
    simulation = WaveBoundarySimulation(make_config())
    result = SimulationEngine().run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.outputs["energy_balance"] == pytest.approx(1.0)
