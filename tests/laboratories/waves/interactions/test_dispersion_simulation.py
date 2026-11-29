
import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult
from labbench.laboratories.waves.interactions.dispersion_simulation import (
    WaveDispersionConfig,
    WaveDispersionSimulation,
)


def make_config(**overrides):
    values = {
        "wavenumber": 2.0,
        "linear_speed": 3.0,
        "cubic_coefficient": 0.5,
    }
    values.update(overrides)
    return WaveDispersionConfig(**values)


def test_config_accepts_valid_values():
    assert make_config().wavenumber == 2.0


def test_config_rejects_invalid_dispersion_relation():
    with pytest.raises(ValueError):
        make_config(cubic_coefficient=-1.0)


def test_simulation_rejects_invalid_config_type():
    with pytest.raises(TypeError):
        WaveDispersionSimulation("invalid")


def test_simulation_satisfies_protocol():
    assert isinstance(WaveDispersionSimulation(make_config()), Simulation)


def test_simulation_name():
    assert WaveDispersionSimulation(make_config()).name == "Wave Dispersion"


def test_inputs_are_read_only():
    simulation = WaveDispersionSimulation(make_config())
    with pytest.raises(TypeError):
        simulation.inputs["wavenumber"] = 5.0


def test_execute_returns_expected_outputs():
    outputs = WaveDispersionSimulation(make_config()).execute()

    assert outputs["angular_frequency"] == pytest.approx(10.0)
    assert outputs["frequency"] == pytest.approx(10.0 / (2.0 * 3.141592653589793))
    assert outputs["wavelength"] == pytest.approx(3.141592653589793)
    assert outputs["phase_velocity"] == pytest.approx(5.0)
    assert outputs["group_velocity"] == pytest.approx(9.0)
    assert outputs["is_normal_dispersion"] is True
    assert outputs["is_anomalous_dispersion"] is False


def test_execute_outputs_are_read_only():
    outputs = WaveDispersionSimulation(make_config()).execute()
    with pytest.raises(TypeError):
        outputs["phase_velocity"] = 100.0


def test_engine_runs_dispersion_simulation():
    engine = SimulationEngine()
    result = engine.run(WaveDispersionSimulation(make_config()))

    assert isinstance(result, SimulationResult)
    assert result.simulation_name == "Wave Dispersion"


def test_engine_result_contains_inputs_and_outputs():
    engine = SimulationEngine()
    result = engine.run(WaveDispersionSimulation(make_config()))

    assert result.inputs["wavenumber"] == 2.0
    assert result.outputs["phase_velocity"] == pytest.approx(5.0)
