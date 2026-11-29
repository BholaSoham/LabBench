
import math

import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult

from labbench.laboratories.waves.interactions.refraction_simulation import (
    WaveRefractionConfig,
    WaveRefractionSimulation,
)


def make_config(n1=1.0, n2=1.5, angle=math.pi / 6):
    return WaveRefractionConfig(
        refractive_index_1=n1,
        refractive_index_2=n2,
        incident_angle=angle,
    )


def test_simulation_name():
    assert WaveRefractionSimulation(make_config()).name == "Wave Refraction"


def test_simulation_inputs():
    config = make_config()
    assert WaveRefractionSimulation(config).inputs == {
        "refractive_index_1": 1.0,
        "refractive_index_2": 1.5,
        "incident_angle": math.pi / 6,
    }


def test_simulation_execution():
    result = WaveRefractionSimulation(make_config()).execute()

    assert result["incident_angle"] == pytest.approx(math.pi / 6)
    assert result["incident_angle_degrees"] == pytest.approx(30.0)
    assert result["refracted_angle"] == pytest.approx(
        math.asin(1 / 3)
    )
    assert result["is_total_internal_reflection"] is False


def test_simulation_total_internal_reflection():
    result = WaveRefractionSimulation(
        make_config(1.5, 1.0, math.radians(50))
    ).execute()

    assert result["is_total_internal_reflection"] is True
    assert result["refracted_angle"] is None
    assert result["critical_angle"] == pytest.approx(
        math.asin(1 / 1.5)
    )


def test_simulation_returns_expected_keys():
    result = WaveRefractionSimulation(make_config()).execute()

    assert set(result) == {
        "incident_angle",
        "incident_angle_degrees",
        "refracted_angle",
        "refracted_angle_degrees",
        "critical_angle",
        "critical_angle_degrees",
        "is_total_internal_reflection",
    }


def test_simulation_rejects_invalid_config():
    with pytest.raises(TypeError):
        WaveRefractionSimulation({})


def test_simulation_implements_protocol():
    assert isinstance(WaveRefractionSimulation(make_config()), Simulation)


def test_engine_runs_refraction_simulation():
    simulation = WaveRefractionSimulation(make_config())
    result = SimulationEngine().run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.outputs["is_total_internal_reflection"] is False
