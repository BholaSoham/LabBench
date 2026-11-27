import pytest
from dataclasses import FrozenInstanceError
from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult
from labbench.laboratories.waves.one_dimensional.simulation import (
    HarmonicWaveConfig,
    HarmonicWaveSimulation,
)


def test_harmonic_wave_simulation_satisfies_protocol():
    simulation = HarmonicWaveSimulation(
        HarmonicWaveConfig(2.0, 4.0, 1.0)
    )

    assert isinstance(simulation, Simulation)


def test_engine_executes_harmonic_wave_simulation():
    simulation = HarmonicWaveSimulation(
        HarmonicWaveConfig(
            amplitude=2.0,
            wavelength=4.0,
            frequency=1.0,
            position=1.0,
            time=0.0,
        )
    )

    result = SimulationEngine().run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.simulation_name == "One-Dimensional Harmonic Wave"

    assert result.outputs["wave_number"] == pytest.approx(
        2.0 * 3.141592653589793 / 4.0
    )
    assert result.outputs["angular_frequency"] == pytest.approx(
        2.0 * 3.141592653589793
    )
    assert result.outputs["phase_velocity"] == pytest.approx(4.0)
    assert result.outputs["transverse_displacement"] == pytest.approx(2.0)


def test_harmonic_wave_config_is_immutable():
    config = HarmonicWaveConfig(2.0, 4.0, 1.0)

    with pytest.raises(FrozenInstanceError):
        config.amplitude = 5.0


def test_harmonic_wave_inputs_are_read_only():
    simulation = HarmonicWaveSimulation(
        HarmonicWaveConfig(2.0, 4.0, 1.0)
    )

    with pytest.raises(TypeError):
        simulation.inputs["amplitude"] = 5.0


def test_harmonic_wave_rejects_invalid_config_type():
    with pytest.raises(TypeError):
        HarmonicWaveSimulation({"amplitude": 2.0})


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("amplitude", -1.0),
        ("amplitude", float("nan")),
        ("amplitude", float("inf")),
        ("amplitude", True),
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("frequency", 0.0),
        ("frequency", -1.0),
        ("frequency", float("nan")),
        ("position", float("inf")),
        ("time", -1.0),
        ("phase", float("nan")),
        ("direction", 0),
        ("direction", 2),
        ("direction", True),
        ("direction", 1.0),
    ],
)
def test_harmonic_wave_config_rejects_invalid_values(field, value):
    parameters = {
        "amplitude": 2.0,
        "wavelength": 4.0,
        "frequency": 1.0,
    }

    parameters[field] = value

    with pytest.raises(ValueError):
        HarmonicWaveConfig(**parameters)


def test_harmonic_wave_accepts_negative_position():
    config = HarmonicWaveConfig(
        amplitude=2.0,
        wavelength=4.0,
        frequency=1.0,
        position=-1.0,
    )

    assert config.position == -1.0
