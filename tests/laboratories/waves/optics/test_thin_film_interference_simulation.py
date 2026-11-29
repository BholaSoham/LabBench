
import math

import pytest

from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult

from labbench.laboratories.waves.optics.thin_film_interference_simulation import (
    ThinFilmInterferenceConfig,
    ThinFilmInterferenceSimulation,
)


def make_config(**overrides):
    parameters = {
        "wavelength": 500e-9,
        "film_thickness": 125e-9,
        "film_refractive_index": 1.5,
        "incident_angle": 0.0,
        "surrounding_refractive_index": 1.0,
        "substrate_refractive_index": 1.0,
        "incident_intensity": 1.0,
    }
    parameters.update(overrides)
    return ThinFilmInterferenceConfig(**parameters)


def test_simulation_name():
    simulation = ThinFilmInterferenceSimulation(make_config())

    assert simulation.name == "Thin-Film Interference"


def test_simulation_inputs():
    config = make_config()
    simulation = ThinFilmInterferenceSimulation(config)

    assert simulation.inputs["wavelength"] == config.wavelength
    assert simulation.inputs["film_thickness"] == config.film_thickness
    assert simulation.inputs["film_refractive_index"] == config.film_refractive_index
    assert simulation.inputs["incident_angle"] == config.incident_angle
    assert simulation.inputs["surrounding_refractive_index"] == 1.0
    assert simulation.inputs["substrate_refractive_index"] == 1.0
    assert simulation.inputs["incident_intensity"] == 1.0


def test_simulation_inputs_are_read_only():
    simulation = ThinFilmInterferenceSimulation(make_config())

    with pytest.raises(TypeError):
        simulation.inputs["wavelength"] = 1.0


def test_simulation_execution():
    simulation = ThinFilmInterferenceSimulation(make_config())
    results = simulation.execute()

    assert results["refraction_angle"] == pytest.approx(0.0)
    assert results["optical_path_difference"] == pytest.approx(375e-9)
    assert results["phase_difference"] == pytest.approx(2.5 * math.pi)
    assert results["reflected_relative_intensity"] == pytest.approx(0.5)
    assert results["transmitted_relative_intensity"] == pytest.approx(0.5)
    assert results["reflected_intensity"] == pytest.approx(0.5)
    assert results["transmitted_intensity"] == pytest.approx(0.5)


def test_simulation_with_oblique_incidence():
    simulation = ThinFilmInterferenceSimulation(
        make_config(incident_angle=math.pi / 6)
    )

    results = simulation.execute()

    assert results["refraction_angle"] == pytest.approx(
        math.asin(1.0 / 3.0)
    )


def test_simulation_returns_expected_keys():
    simulation = ThinFilmInterferenceSimulation(make_config())

    assert set(simulation.execute()) == {
        "refraction_angle",
        "optical_path_difference",
        "phase_difference",
        "reflected_relative_intensity",
        "transmitted_relative_intensity",
        "reflected_intensity",
        "transmitted_intensity",
    }


def test_simulation_implements_protocol():
    simulation = ThinFilmInterferenceSimulation(make_config())

    assert isinstance(simulation, Simulation)


def test_engine_executes_simulation():
    simulation = ThinFilmInterferenceSimulation(make_config())

    engine = SimulationEngine()
    result = engine.run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.outputs["reflected_intensity"] == pytest.approx(0.5)


def test_invalid_config_type_is_rejected():
    with pytest.raises(TypeError):
        ThinFilmInterferenceSimulation("invalid")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("wavelength", float("nan")),
        ("film_thickness", -1.0),
        ("film_thickness", float("inf")),
        ("film_refractive_index", 0.0),
        ("film_refractive_index", -1.0),
        ("incident_angle", math.pi / 2),
        ("incident_angle", -0.1),
        ("surrounding_refractive_index", 0.0),
        ("substrate_refractive_index", float("nan")),
        ("incident_intensity", -1.0),
        ("incident_intensity", float("inf")),
    ],
)
def test_invalid_config_values_are_rejected(field, value):
    parameters = {
        "wavelength": 500e-9,
        "film_thickness": 125e-9,
        "film_refractive_index": 1.5,
        "incident_angle": 0.0,
        "surrounding_refractive_index": 1.0,
        "substrate_refractive_index": 1.0,
        "incident_intensity": 1.0,
    }
    parameters[field] = value

    with pytest.raises(ValueError):
        ThinFilmInterferenceConfig(**parameters)
