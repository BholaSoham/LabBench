"""Tests for the 2D harmonic wave-field simulation adapter."""

import math
import pytest
from labbench.core.simulation.engine import Simulation
from labbench.core.simulation.engine import SimulationEngine
from labbench.laboratories.waves.two_dimensional.harmonic_fields_simulation import (
    HarmonicFieldConfig,
    HarmonicFieldSimulation,
)


def make_plane_config(**overrides):
    values = {
        "wave_type": "plane",
        "amplitude": 2.0,
        "wavelength": 4.0,
        "frequency": 2.0,
        "x": 0.0,
        "y": 0.0,
        "time": 0.0,
    }
    values.update(overrides)
    return HarmonicFieldConfig(**values)


def make_circular_config(**overrides):
    values = {
        "wave_type": "circular",
        "amplitude": 2.0,
        "wavelength": 4.0,
        "frequency": 2.0,
        "x": 1.0,
        "y": 0.0,
        "time": 0.0,
    }
    values.update(overrides)
    return HarmonicFieldConfig(**values)


def test_plane_config_is_valid():
    config = make_plane_config()
    assert config.wave_type == "plane"


def test_circular_config_is_valid():
    config = make_circular_config()
    assert config.wave_type == "circular"


def test_config_is_immutable():
    config = make_plane_config()
    with pytest.raises(AttributeError):
        config.amplitude = 5.0


@pytest.mark.parametrize("wave_type", ["linear", "spherical", "", None])
def test_config_rejects_invalid_wave_type(wave_type):
    with pytest.raises((ValueError, TypeError)):
        make_plane_config(wave_type=wave_type)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("amplitude", -1.0),
        ("amplitude", math.nan),
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("wavelength", math.inf),
        ("frequency", 0.0),
        ("frequency", -1.0),
        ("frequency", math.nan),
        ("x", math.inf),
        ("y", math.nan),
        ("time", -1.0),
        ("time", math.inf),
        ("phase", math.nan),
        ("propagation_angle", math.inf),
        ("source_x", math.nan),
        ("source_y", math.inf),
        ("reference_radius", 0.0),
        ("reference_radius", -1.0),
    ],
)
def test_config_rejects_invalid_values(field, value):
    with pytest.raises((ValueError, TypeError)):
        make_plane_config(**{field: value})


@pytest.mark.parametrize("direction", [0, 2, -2, True, 1.0])
def test_config_rejects_invalid_direction(direction):
    with pytest.raises(ValueError):
        make_plane_config(direction=direction)


def test_circular_config_rejects_observation_at_source():
    with pytest.raises(ValueError):
        make_circular_config(x=0.0, y=0.0)


def test_simulation_satisfies_protocol():
    simulation = HarmonicFieldSimulation(make_plane_config())
    assert isinstance(simulation, Simulation)


def test_simulation_rejects_wrong_config_type():
    with pytest.raises(TypeError):
        HarmonicFieldSimulation({"amplitude": 1.0})


def test_simulation_name():
    simulation = HarmonicFieldSimulation(make_plane_config())
    assert simulation.name == "Two-Dimensional Harmonic Wave Field"


def test_simulation_inputs_are_read_only():
    simulation = HarmonicFieldSimulation(make_plane_config())
    inputs = simulation.inputs

    with pytest.raises(TypeError):
        inputs["amplitude"] = 5.0


def test_plane_simulation_outputs_wave_properties():
    simulation = HarmonicFieldSimulation(make_plane_config())
    result = simulation.execute()

    assert result["wave_number"] == pytest.approx(math.pi / 2)
    assert result["angular_frequency"] == pytest.approx(4.0 * math.pi)
    assert result["phase_velocity"] == pytest.approx(8.0)
    assert result["wave_vector_x"] == pytest.approx(math.pi / 2)
    assert result["wave_vector_y"] == pytest.approx(0.0, abs=1e-12)
    assert result["wave_vector_magnitude"] == pytest.approx(math.pi / 2)
    assert result["radius_from_source"] is None


def test_plane_simulation_outputs_displacement():
    simulation = HarmonicFieldSimulation(
        make_plane_config(amplitude=3.0, phase=math.pi / 2)
    )
    result = simulation.execute()
    assert result["displacement"] == pytest.approx(3.0)


def test_plane_simulation_respects_propagation_angle():
    simulation = HarmonicFieldSimulation(
        make_plane_config(
            x=1.0,
            y=1.0,
            propagation_angle=math.pi / 2,
        )
    )
    result = simulation.execute()

    assert result["wave_vector_x"] == pytest.approx(0.0, abs=1e-12)
    assert result["wave_vector_y"] == pytest.approx(math.pi / 2)


def test_plane_simulation_respects_negative_direction():
    positive = HarmonicFieldSimulation(
        make_plane_config(direction=1)
    ).execute()
    negative = HarmonicFieldSimulation(
        make_plane_config(direction=-1)
    ).execute()

    assert negative["wave_vector_x"] == pytest.approx(
        -positive["wave_vector_x"]
    )
    assert negative["wave_vector_y"] == pytest.approx(
        -positive["wave_vector_y"]
    )


def test_circular_simulation_outputs_wave_properties():
    simulation = HarmonicFieldSimulation(make_circular_config())
    result = simulation.execute()

    assert result["wave_number"] == pytest.approx(math.pi / 2)
    assert result["angular_frequency"] == pytest.approx(4.0 * math.pi)
    assert result["phase_velocity"] == pytest.approx(8.0)
    assert result["radius_from_source"] == pytest.approx(1.0)
    assert result["wave_vector_x"] == pytest.approx(math.pi / 2)
    assert result["wave_vector_y"] == pytest.approx(0.0, abs=1e-12)


def test_circular_simulation_uses_source_position():
    simulation = HarmonicFieldSimulation(
        make_circular_config(
            x=3.0,
            y=2.0,
            source_x=2.0,
            source_y=2.0,
        )
    )
    result = simulation.execute()

    assert result["radius_from_source"] == pytest.approx(1.0)
    assert result["wave_vector_x"] == pytest.approx(math.pi / 2)
    assert result["wave_vector_y"] == pytest.approx(0.0, abs=1e-12)


def test_circular_simulation_returns_radial_wave_vector():
    simulation = HarmonicFieldSimulation(
        make_circular_config(x=1.0, y=1.0)
    )
    result = simulation.execute()

    expected = (math.pi / 2) / math.sqrt(2)
    assert result["wave_vector_x"] == pytest.approx(expected)
    assert result["wave_vector_y"] == pytest.approx(expected)


def test_circular_simulation_returns_read_only_results():
    simulation = HarmonicFieldSimulation(make_circular_config())
    result = simulation.execute()

    with pytest.raises(TypeError):
        result["displacement"] = 100.0


def test_engine_executes_plane_wave_simulation():
    simulation = HarmonicFieldSimulation(make_plane_config())
    engine = SimulationEngine()
    result = engine.run(simulation)

    assert result is not None
    assert result.outputs["phase_velocity"] == pytest.approx(8.0)


def test_engine_executes_circular_wave_simulation():
    simulation = HarmonicFieldSimulation(make_circular_config())
    engine = SimulationEngine()
    result = engine.run(simulation)

    assert result is not None
    assert result.outputs["radius_from_source"] == pytest.approx(1.0)