
import math

import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult

from labbench.laboratories.waves.interactions.diffraction_simulation import (
    SingleSlitDiffractionConfig,
    SingleSlitDiffractionSimulation,
)


def make_config():
    return SingleSlitDiffractionConfig(
        slit_width=2e-6,
        wavelength=500e-9,
        incident_amplitude=1.0,
        observation_angle=0.0,
        maximum_order=2,
    )


def test_simulation_name():
    simulation = SingleSlitDiffractionSimulation(make_config())

    assert simulation.name == "Single-Slit Fraunhofer Diffraction"


def test_simulation_inputs():
    config = make_config()
    simulation = SingleSlitDiffractionSimulation(config)

    assert simulation.inputs == {
        "slit_width": 2e-6,
        "wavelength": 500e-9,
        "incident_amplitude": 1.0,
        "observation_angle": 0.0,
        "maximum_order": 2,
    }


def test_simulation_execution():
    result = SingleSlitDiffractionSimulation(make_config()).execute()

    assert result["diffraction_parameter"] == pytest.approx(0.0)
    assert result["intensity"] == pytest.approx(1.0)
    assert result["relative_intensity"] == pytest.approx(1.0)
    assert result["minimum_angles"] == pytest.approx(
        (math.asin(0.25), math.asin(0.5))
    )


def test_simulation_returns_expected_keys():
    result = SingleSlitDiffractionSimulation(make_config()).execute()

    assert set(result) == {
        "diffraction_parameter",
        "intensity",
        "relative_intensity",
        "minimum_angles",
    }


def test_simulation_rejects_invalid_config():
    with pytest.raises(TypeError):
        SingleSlitDiffractionSimulation({})


def test_simulation_implements_protocol():
    simulation = SingleSlitDiffractionSimulation(make_config())

    assert isinstance(simulation, Simulation)


def test_engine_runs_diffraction_simulation():
    simulation = SingleSlitDiffractionSimulation(make_config())
    result = SimulationEngine().run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.outputs["relative_intensity"] == pytest.approx(1.0)
