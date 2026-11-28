
import math

import pytest

from labbench.core.simulation.engine import Simulation
from labbench.core.simulation.engine import SimulationEngine
from labbench.core.simulation.results import SimulationResult

from labbench.laboratories.waves.one_dimensional.standing_simulation import (
    StandingWaveConfig,
    StandingWaveSimulation,
)


def make_config():
    return StandingWaveConfig(
        length=2.0,
        wave_speed=10.0,
        amplitude=1.0,
        mode=1,
        position=1.0,
        time=0.0,
    )


def test_simulation_name():
    simulation = StandingWaveSimulation(make_config())

    assert simulation.name == "One-Dimensional Standing Wave"


def test_simulation_inputs():
    config = make_config()
    simulation = StandingWaveSimulation(config)

    assert simulation.inputs == {
        "length": 2.0,
        "wave_speed": 10.0,
        "amplitude": 1.0,
        "mode": 1,
        "position": 1.0,
        "time": 0.0,
    }


def test_simulation_execution():
    simulation = StandingWaveSimulation(make_config())

    result = simulation.execute()

    assert result["wavelength"] == pytest.approx(4.0)
    assert result["frequency"] == pytest.approx(2.5)
    assert result["angular_frequency"] == pytest.approx(5.0 * math.pi)
    assert result["wave_number"] == pytest.approx(math.pi / 2)
    assert result["displacement"] == pytest.approx(1.0)
    assert result["node_positions"] == pytest.approx((0.0, 2.0))
    assert result["antinode_positions"] == pytest.approx((1.0,))
    assert result["maximum_amplitude"] == pytest.approx(1.0)


def test_simulation_returns_expected_keys():
    simulation = StandingWaveSimulation(make_config())

    result = simulation.execute()

    assert set(result) == {
        "wavelength",
        "frequency",
        "angular_frequency",
        "wave_number",
        "displacement",
        "node_positions",
        "antinode_positions",
        "maximum_amplitude",
    }


def test_simulation_rejects_invalid_config_type():
    with pytest.raises(TypeError):
        StandingWaveSimulation({})


def test_simulation_implements_protocol():
    simulation = StandingWaveSimulation(make_config())

    assert isinstance(simulation, Simulation)


def test_engine_runs_standing_wave_simulation():
    simulation = StandingWaveSimulation(make_config())

    result = SimulationEngine().run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.outputs["frequency"] == pytest.approx(2.5)
    assert result.outputs["displacement"] == pytest.approx(1.0)
