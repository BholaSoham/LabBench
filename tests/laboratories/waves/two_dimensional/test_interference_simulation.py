"""Tests for the 2D multiple-source interference adapter."""

import math

import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.laboratories.waves.two_dimensional.interference import WaveSource
from labbench.laboratories.waves.two_dimensional.interference_simulation import (
    InterferenceConfig,
    InterferenceSimulation,
)


def make_source(**overrides):
    values = {
        "wave_type": "plane",
        "amplitude": 1.0,
        "wavelength": 2.0,
        "frequency": 1.0,
    }
    values.update(overrides)
    return WaveSource(**values)


def make_config(**overrides):
    values = {
        "sources": (
            make_source(phase=math.pi / 2),
            make_source(phase=math.pi / 2),
        ),
        "x": 0.0,
        "y": 0.0,
        "time": 0.0,
    }
    values.update(overrides)
    return InterferenceConfig(**values)


def test_config_accepts_two_sources():
    config = make_config()
    assert len(config.sources) == 2


def test_config_accepts_multiple_sources():
    config = make_config(
        sources=(
            make_source(),
            make_source(amplitude=2.0),
            make_source(amplitude=3.0),
        )
    )
    assert len(config.sources) == 3


def test_config_converts_source_list_to_tuple():
    sources = [
        make_source(),
        make_source(phase=0.5),
    ]
    config = make_config(sources=sources)

    assert isinstance(config.sources, tuple)
    assert len(config.sources) == 2


def test_config_is_immutable():
    config = make_config()

    with pytest.raises(AttributeError):
        config.x = 5.0


def test_config_rejects_non_sequence_sources():
    with pytest.raises(TypeError):
        make_config(sources="invalid")


def test_config_rejects_fewer_than_two_sources():
    with pytest.raises(ValueError):
        make_config(sources=(make_source(),))


def test_config_rejects_invalid_source_type():
    with pytest.raises(TypeError):
        make_config(sources=(make_source(), object()))


def test_config_rejects_different_frequencies():
    with pytest.raises(ValueError):
        make_config(
            sources=(
                make_source(frequency=1.0),
                make_source(frequency=2.0),
            )
        )


def test_config_rejects_different_wavelengths():
    with pytest.raises(ValueError):
        make_config(
            sources=(
                make_source(wavelength=2.0),
                make_source(wavelength=3.0),
            )
        )


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("x", math.nan),
        ("x", math.inf),
        ("y", math.nan),
        ("y", -math.inf),
        ("time", -1.0),
        ("time", math.inf),
    ],
)
def test_config_rejects_invalid_observation_values(field, value):
    with pytest.raises((ValueError, TypeError)):
        make_config(**{field: value})


def test_config_rejects_observation_at_circular_source():
    sources = (
        make_source(wave_type="circular", source_x=0.0, source_y=0.0),
        make_source(),
    )

    with pytest.raises(ValueError):
        make_config(sources=sources, x=0.0, y=0.0)


def test_simulation_rejects_wrong_config_type():
    with pytest.raises(TypeError):
        InterferenceSimulation({"sources": ()})


def test_simulation_satisfies_protocol():
    simulation = InterferenceSimulation(make_config())
    assert isinstance(simulation, Simulation)


def test_simulation_name():
    simulation = InterferenceSimulation(make_config())
    assert simulation.name == "Two-Dimensional Multiple-Source Interference"


def test_simulation_inputs_are_read_only():
    simulation = InterferenceSimulation(make_config())

    with pytest.raises(TypeError):
        simulation.inputs["x"] = 5.0


def test_simulation_inputs_include_source_count():
    simulation = InterferenceSimulation(make_config())

    assert simulation.inputs["source_count"] == 2
    assert len(simulation.inputs["sources"]) == 2


def test_simulation_executes_constructive_interference():
    simulation = InterferenceSimulation(make_config())
    result = simulation.execute()

    assert result["source_count"] == 2
    assert result["resultant_displacement"] == pytest.approx(2.0)
    assert result["resultant_amplitude"] == pytest.approx(2.0)
    assert result["relative_intensity"] == pytest.approx(4.0)
    assert result["interference_type"] == "constructive"


def test_simulation_executes_destructive_interference():
    simulation = InterferenceSimulation(
        make_config(
            sources=(
                make_source(phase=math.pi / 2),
                make_source(phase=-math.pi / 2),
            )
        )
    )
    result = simulation.execute()

    assert result["resultant_displacement"] == pytest.approx(0.0)
    assert result["resultant_amplitude"] == pytest.approx(0.0, abs=1e-12)
    assert result["relative_intensity"] == pytest.approx(0.0, abs=1e-12)
    assert result["interference_type"] == "destructive"


def test_simulation_executes_partial_interference():
    simulation = InterferenceSimulation(
        make_config(
            sources=(
                make_source(phase=0.0),
                make_source(phase=math.pi / 2),
            )
        )
    )
    result = simulation.execute()

    assert result["resultant_displacement"] == pytest.approx(1.0)
    assert result["resultant_amplitude"] == pytest.approx(math.sqrt(2.0))
    assert result["relative_intensity"] == pytest.approx(2.0)
    assert result["interference_type"] == "partial"


def test_simulation_returns_individual_source_data():
    simulation = InterferenceSimulation(make_config())
    result = simulation.execute()

    assert len(result["source_contributions"]) == 2
    assert len(result["individual_displacements"]) == 2
    assert len(result["individual_phases"]) == 2
    assert len(result["individual_amplitudes"]) == 2


def test_simulation_returns_read_only_results():
    simulation = InterferenceSimulation(make_config())
    result = simulation.execute()

    with pytest.raises(TypeError):
        result["resultant_amplitude"] = 100.0


def test_engine_executes_interference_simulation():
    simulation = InterferenceSimulation(make_config())
    engine = SimulationEngine()
    result = engine.run(simulation)

    assert result is not None
    assert result.outputs["resultant_amplitude"] == pytest.approx(2.0)
    assert result.outputs["interference_type"] == "constructive"


def test_engine_executes_three_source_interference():
    simulation = InterferenceSimulation(
        make_config(
            sources=(
                make_source(amplitude=1.0, phase=math.pi / 2),
                make_source(amplitude=2.0, phase=math.pi / 2),
                make_source(amplitude=3.0, phase=math.pi / 2),
            )
        )
    )
    engine = SimulationEngine()
    result = engine.run(simulation)

    assert result is not None
    assert result.outputs["source_count"] == 3
    assert result.outputs["resultant_amplitude"] == pytest.approx(6.0)
    assert result.outputs["relative_intensity"] == pytest.approx(36.0)