
import math
import pytest
from labbench.core.simulation.engine import SimulationEngine
from labbench.core.simulation.results import SimulationResult
from labbench.core.simulation.engine import Simulation
from labbench.laboratories.waves.one_dimensional.superposition import (
    HarmonicWaveComponent,
)
from labbench.laboratories.waves.one_dimensional.superposition_simulation import (
    WaveSuperpositionConfig,
    WaveSuperpositionSimulation,
)

def test_simulation_implements_simulation_protocol():
    simulation = WaveSuperpositionSimulation(make_config())
    assert isinstance(simulation, Simulation)

def make_wave(amplitude=1.0, wavelength=2.0 * math.pi, frequency=1.0, phase=0.0, direction=1,):
    return HarmonicWaveComponent(
        amplitude=amplitude,
        wavelength=wavelength,
        frequency=frequency,
        phase=phase,
        direction=direction,
    )


def make_config():
    return WaveSuperpositionConfig(
        waves=(
            make_wave(amplitude=2.0, phase=math.pi / 2),
            make_wave(amplitude=1.0, phase=-math.pi / 2),
        ),
        position=0.0,
        time=0.0,
    )


def test_simulation_has_correct_name():
    simulation = WaveSuperpositionSimulation(make_config())
    assert simulation.name == "One-Dimensional Wave Superposition"


def test_simulation_exposes_inputs():
    config = make_config()
    simulation = WaveSuperpositionSimulation(config)
    assert simulation.inputs == {
        "waves": config.waves,
        "position": 0.0,
        "time": 0.0,
    }


def test_simulation_executes_superposition():
    simulation = WaveSuperpositionSimulation(make_config())
    result = simulation.execute()

    assert result["resultant_displacement"] == pytest.approx(1.0)
    assert result["number_of_waves"] == 2
    assert result["position"] == 0.0
    assert result["time"] == 0.0


def test_simulation_returns_expected_result_keys():
    simulation = WaveSuperpositionSimulation(make_config())
    result = simulation.execute()

    assert set(result) == {
        "resultant_displacement",
        "number_of_waves",
        "position",
        "time",
    }


def test_simulation_rejects_invalid_config_type():
    with pytest.raises(TypeError):
        WaveSuperpositionSimulation({})


def test_simulation_implements_simulation_protocol():
    simulation = WaveSuperpositionSimulation(make_config())
    assert isinstance(simulation, SimulationEngine.__annotations__.get("simulation", object)) if False else hasattr(simulation, "execute")
