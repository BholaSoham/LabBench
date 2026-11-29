
"""Tests for the 2D wavefront simulation adapter."""

import math

import pytest

from labbench.core.simulation.engine import Simulation
from labbench.core.simulation.engine import SimulationEngine
from labbench.laboratories.waves.two_dimensional.wavefronts_simulation import (
    WavefrontConfig,
    WavefrontSimulation,
)


def make_plane_config(**overrides):
    values = {
        "wave_type": "plane",
        "wavelength": 2.0,
        "frequency": 1.0,
        "time": 0.5,
    }
    values.update(overrides)
    return WavefrontConfig(**values)


def make_circular_config(**overrides):
    values = {
        "wave_type": "circular",
        "wavelength": 2.0,
        "frequency": 1.0,
        "time": 0.5,
    }
    values.update(overrides)
    return WavefrontConfig(**values)


def test_plane_config_is_valid():
    assert make_plane_config().wave_type == "plane"


def test_circular_config_is_valid():
    assert make_circular_config().wave_type == "circular"


def test_config_is_immutable():
    config = make_plane_config()
    with pytest.raises(AttributeError):
        config.frequency = 5.0


@pytest.mark.parametrize("wave_type", ["linear", "spherical", "", None])
def test_config_rejects_invalid_wave_type(wave_type):
    with pytest.raises((ValueError, TypeError)):
        make_plane_config(wave_type=wave_type)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("wavelength", math.inf),
        ("frequency", 0.0),
        ("frequency", -1.0),
        ("frequency", math.nan),
        ("time", -1.0),
        ("time", math.inf),
        ("phase", math.nan),
        ("origin_x", math.inf),
        ("origin_y", math.nan),
        ("propagation_angle", math.inf),
        ("tangential_offset", math.nan),
    ],
)
def test_config_rejects_invalid_values(field, value):
    with pytest.raises((ValueError, TypeError)):
        make_plane_config(**{field: value})


@pytest.mark.parametrize("index", [-1, True, 1.5])
def test_config_rejects_invalid_wavefront_index(index):
    with pytest.raises(ValueError):
        make_plane_config(wavefront_index=index)


@pytest.mark.parametrize("direction", [0, 2, -2, True, 1.0])
def test_config_rejects_invalid_direction(direction):
    with pytest.raises(ValueError):
        make_plane_config(direction=direction)


@pytest.mark.parametrize("count", [0, 1, 2, -1, True, 3.5])
def test_config_rejects_invalid_sample_count(count):
    with pytest.raises(ValueError):
        make_circular_config(sample_count=count)


def test_circular_config_rejects_negative_radius():
    with pytest.raises(ValueError):
        make_circular_config(
            time=0.0,
            phase=math.pi,
        )


def test_simulation_satisfies_protocol():
    assert isinstance(
        WavefrontSimulation(make_plane_config()),
        Simulation,
    )


def test_simulation_rejects_wrong_config_type():
    with pytest.raises(TypeError):
        WavefrontSimulation({"wave_type": "plane"})


def test_simulation_name():
    assert (
        WavefrontSimulation(make_plane_config()).name
        == "Two-Dimensional Wavefronts"
    )


def test_simulation_inputs_are_read_only():
    simulation = WavefrontSimulation(make_plane_config())

    with pytest.raises(TypeError):
        simulation.inputs["frequency"] = 5.0


def test_plane_simulation_outputs_wave_properties():
    result = WavefrontSimulation(make_plane_config()).execute()

    assert result["wave_number"] == pytest.approx(math.pi)
    assert result["angular_frequency"] == pytest.approx(2.0 * math.pi)
    assert result["phase_velocity"] == pytest.approx(2.0)
    assert result["wavefront_spacing"] == pytest.approx(2.0)


def test_plane_simulation_outputs_front_position():
    result = WavefrontSimulation(make_plane_config()).execute()

    assert result["wavefront_offset"] == pytest.approx(1.0)
    assert result["wavefront_radius"] is None


def test_plane_simulation_respects_propagation_angle():
    result = WavefrontSimulation(
        make_plane_config(propagation_angle=math.pi / 2)
    ).execute()

    assert result["propagation_normal_x"] == pytest.approx(
        0.0, abs=1e-12
    )
    assert result["propagation_normal_y"] == pytest.approx(1.0)


def test_plane_simulation_returns_representative_point():
    result = WavefrontSimulation(make_plane_config()).execute()

    assert len(result["representative_points"]) == 1
    assert result["representative_points"][0] == pytest.approx((1.0, 0.0))


def test_plane_simulation_respects_origin():
    result = WavefrontSimulation(
        make_plane_config(origin_x=3.0, origin_y=4.0)
    ).execute()

    assert result["representative_points"][0] == pytest.approx((4.0, 4.0))


def test_plane_simulation_respects_negative_direction():
    result = WavefrontSimulation(
        make_plane_config(direction=-1)
    ).execute()

    assert result["propagation_normal_x"] == pytest.approx(-1.0)
    assert result["propagation_normal_y"] == pytest.approx(0.0)
    assert result["representative_points"][0] == pytest.approx((-1.0, 0.0))


def test_circular_simulation_outputs_radius():
    result = WavefrontSimulation(make_circular_config()).execute()

    assert result["wavefront_radius"] == pytest.approx(1.0)
    assert result["wavefront_offset"] is None


def test_circular_simulation_returns_sampled_points():
    result = WavefrontSimulation(
        make_circular_config(sample_count=24)
    ).execute()

    assert len(result["representative_points"]) == 24


def test_circular_simulation_points_are_on_wavefront():
    result = WavefrontSimulation(
        make_circular_config(
            origin_x=2.0,
            origin_y=3.0,
            sample_count=12,
        )
    ).execute()

    for x, y in result["representative_points"]:
        assert math.hypot(x - 2.0, y - 3.0) == pytest.approx(1.0)


def test_circular_simulation_respects_wavefront_index():
    result = WavefrontSimulation(
        make_circular_config(wavefront_index=2)
    ).execute()

    assert result["wavefront_radius"] == pytest.approx(5.0)


def test_simulation_outputs_are_read_only():
    result = WavefrontSimulation(make_plane_config()).execute()

    with pytest.raises(TypeError):
        result["wavefront_offset"] = 100.0


def test_engine_executes_plane_wavefront_simulation():
    simulation = WavefrontSimulation(make_plane_config())
    engine = SimulationEngine()
    result = engine.run(simulation)

    assert result is not None
    assert result.outputs["wavefront_offset"] == pytest.approx(1.0)


def test_engine_executes_circular_wavefront_simulation():
    simulation = WavefrontSimulation(make_circular_config())
    engine = SimulationEngine()
    result = engine.run(simulation)

    assert result is not None
    assert result.outputs["wavefront_radius"] == pytest.approx(1.0)
