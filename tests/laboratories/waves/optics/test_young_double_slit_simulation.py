
import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult

from labbench.laboratories.waves.optics.young_double_slit_simulation import (
    YoungDoubleSlitConfig,
    YoungDoubleSlitSimulation,
)


def make_config():
    return YoungDoubleSlitConfig(
        slit_separation=0.5e-3,
        wavelength=500e-9,
        screen_distance=2.0,
        amplitude=1.0,
        observation_angle=0.0,
        screen_position=0.0,
        minimum_order=-1,
        maximum_order=1,
    )


def test_simulation_name():
    assert YoungDoubleSlitSimulation(make_config()).name == (
        "Young's Double-Slit Experiment"
    )


def test_simulation_inputs():
    config = make_config()

    assert YoungDoubleSlitSimulation(config).inputs == {
        "slit_separation": 0.5e-3,
        "wavelength": 500e-9,
        "screen_distance": 2.0,
        "amplitude": 1.0,
        "observation_angle": 0.0,
        "screen_position": 0.0,
        "minimum_order": -1,
        "maximum_order": 1,
    }


def test_simulation_execution():
    result = YoungDoubleSlitSimulation(make_config()).execute()

    assert result["fringe_spacing"] == pytest.approx(2e-3)
    assert result["angular_fringe_spacing"] == pytest.approx(1e-3)
    assert result["path_difference"] == pytest.approx(0.0)
    assert result["phase_difference"] == pytest.approx(0.0)
    assert result["intensity_at_angle"] == pytest.approx(4.0)
    assert result["intensity_at_screen_position"] == pytest.approx(4.0)
    assert result["maximum_positions"] == pytest.approx(
        (-2e-3, 0.0, 2e-3)
    )
    assert result["minimum_positions"] == pytest.approx(
        (-1e-3, 1e-3, 3e-3)
    )


def test_simulation_returns_expected_keys():
    result = YoungDoubleSlitSimulation(make_config()).execute()

    assert set(result) == {
        "fringe_spacing",
        "angular_fringe_spacing",
        "path_difference",
        "phase_difference",
        "intensity_at_angle",
        "intensity_at_screen_position",
        "maximum_positions",
        "minimum_positions",
    }


def test_simulation_rejects_invalid_config():
    with pytest.raises(TypeError):
        YoungDoubleSlitSimulation({})


def test_simulation_implements_protocol():
    assert isinstance(YoungDoubleSlitSimulation(make_config()), Simulation)


def test_engine_runs_double_slit_simulation():
    result = SimulationEngine().run(
        YoungDoubleSlitSimulation(make_config())
    )

    assert isinstance(result, SimulationResult)
    assert result.outputs["fringe_spacing"] == pytest.approx(2e-3)
