
"""Tests for the 2D standing-wave simulation adapter."""

import math

import pytest

from labbench.core.simulation.engine import Simulation
from labbench.core.simulation.engine import SimulationEngine
from labbench.laboratories.waves.two_dimensional.standing_waves_simulation import (
    StandingWaveConfig,
    StandingWaveSimulation,
)


def make_config(**overrides):
    values = {
        "tension": 100.0,
        "surface_density": 4.0,
        "length_x": 2.0,
        "length_y": 2.0,
        "mode_m": 1,
        "mode_n": 1,
        "amplitude": 0.5,
        "x": 1.0,
        "y": 1.0,
        "time": 0.0,
        "phase": math.pi / 2,
    }
    values.update(overrides)
    return StandingWaveConfig(**values)


def test_config_is_valid():
    config = make_config()
    assert config.mode_m == 1
    assert config.mode_n == 1


def test_config_is_immutable():
    config = make_config()
    with pytest.raises(AttributeError):
        config.amplitude = 2.0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("tension", 0.0),
        ("tension", -1.0),
        ("tension", math.inf),
        ("surface_density", 0.0),
        ("surface_density", -1.0),
        ("surface_density", math.nan),
        ("length_x", 0.0),
        ("length_x", -1.0),
        ("length_y", math.inf),
        ("amplitude", -1.0),
        ("amplitude", math.nan),
        ("x", math.nan),
        ("y", math.inf),
        ("time", -1.0),
        ("time", math.inf),
        ("phase", math.nan),
    ],
)
def test_config_rejects_invalid_values(field, value):
    with pytest.raises((ValueError, TypeError)):
        make_config(**{field: value})


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("mode_m", 0),
        ("mode_m", -1),
        ("mode_m", True),
        ("mode_m", 1.5),
        ("mode_n", 0),
        ("mode_n", -2),
        ("mode_n", False),
        ("mode_n", 2.5),
    ],
)
def test_config_rejects_invalid_mode_numbers(field, value):
    with pytest.raises(ValueError):
        make_config(**{field: value})


def test_config_rejects_unsupported_boundary_condition():
    with pytest.raises(ValueError):
        make_config(boundary_condition="free")


@pytest.mark.parametrize(
    ("x", "y"),
    [(-0.1, 1.0), (2.1, 1.0), (1.0, -0.1), (1.0, 2.1)],
)
def test_config_rejects_position_outside_membrane(x, y):
    with pytest.raises(ValueError):
        make_config(x=x, y=y)


def test_simulation_satisfies_protocol():
    simulation = StandingWaveSimulation(make_config())
    assert isinstance(simulation, Simulation)


def test_simulation_rejects_wrong_config_type():
    with pytest.raises(TypeError):
        StandingWaveSimulation({"mode_m": 1})


def test_simulation_name():
    simulation = StandingWaveSimulation(make_config())
    assert simulation.name == "Two-Dimensional Standing Waves"


def test_simulation_inputs_are_read_only():
    simulation = StandingWaveSimulation(make_config())

    with pytest.raises(TypeError):
        simulation.inputs["amplitude"] = 10.0


def test_simulation_outputs_modal_properties():
    result = StandingWaveSimulation(make_config()).execute()

    assert result["wave_speed"] == pytest.approx(5.0)
    assert result["wave_number_x"] == pytest.approx(math.pi / 2)
    assert result["wave_number_y"] == pytest.approx(math.pi / 2)
    assert result["modal_wave_number"] == pytest.approx(
        math.pi / math.sqrt(2)
    )
    assert result["angular_frequency"] == pytest.approx(
        5.0 * math.pi / math.sqrt(2)
    )
    assert result["natural_frequency"] == pytest.approx(
        5.0 / (2.0 * math.sqrt(2))
    )


def test_simulation_outputs_displacement():
    result = StandingWaveSimulation(make_config()).execute()
    assert result["displacement"] == pytest.approx(0.5)


def test_simulation_outputs_mode_shape():
    result = StandingWaveSimulation(make_config()).execute()
    assert result["mode_shape"] == pytest.approx(1.0)


def test_simulation_outputs_nodal_lines_and_antinodes():
    result = StandingWaveSimulation(
        make_config(mode_m=2, mode_n=1)
    ).execute()

    assert result["nodal_lines_x"] == pytest.approx((0.0, 1.0, 2.0))
    assert result["nodal_lines_y"] == pytest.approx((0.0, 2.0))

    antinodes = result["antinodes"]
    assert len(antinodes) == 2
    assert antinodes[0] == pytest.approx((0.5, 1.0))
    assert antinodes[1] == pytest.approx((1.5, 1.0))


def test_simulation_reports_boundary_condition():
    result = StandingWaveSimulation(make_config()).execute()
    assert result["boundary_condition"] == "fixed"


def test_simulation_outputs_are_read_only():
    result = StandingWaveSimulation(make_config()).execute()

    with pytest.raises(TypeError):
        result["displacement"] = 100.0


def test_engine_executes_standing_wave_simulation():
    simulation = StandingWaveSimulation(make_config())
    engine = SimulationEngine()
    result = engine.run(simulation)

    assert result is not None
    assert result.outputs["natural_frequency"] == pytest.approx(
        5.0 / (2.0 * math.sqrt(2))
    )
    assert result.outputs["displacement"] == pytest.approx(0.5)
