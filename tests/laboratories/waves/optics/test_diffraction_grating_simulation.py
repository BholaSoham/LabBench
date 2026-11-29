
import math
import pytest
from labbench.core.simulation.engine import Simulation, SimulationEngine
from labbench.core.simulation.results import SimulationResult
from labbench.laboratories.waves.optics.diffraction_grating_simulation import (
    DiffractionGratingConfig,
    DiffractionGratingSimulation,
)


def make_config(**overrides):
    parameters = {
        "slit_separation": 2e-6,
        "wavelength": 500e-9,
        "number_of_slits": 5,
        "observation_angle": 0.0,
        "amplitude": 1.0,
    }
    parameters.update(overrides)
    return DiffractionGratingConfig(**parameters)


def test_simulation_name():
    simulation = DiffractionGratingSimulation(make_config())

    assert simulation.name == "Diffraction Grating"


def test_simulation_inputs():
    config = make_config()
    simulation = DiffractionGratingSimulation(config)

    assert simulation.inputs["slit_separation"] == config.slit_separation
    assert simulation.inputs["wavelength"] == config.wavelength
    assert simulation.inputs["number_of_slits"] == config.number_of_slits
    assert simulation.inputs["observation_angle"] == config.observation_angle
    assert simulation.inputs["amplitude"] == config.amplitude


def test_simulation_inputs_are_read_only():
    simulation = DiffractionGratingSimulation(make_config())

    with pytest.raises(TypeError):
        simulation.inputs["wavelength"] = 1.0


def test_simulation_execution():
    simulation = DiffractionGratingSimulation(make_config())
    results = simulation.execute()

    assert results["phase_difference"] == 0.0
    assert results["intensity"] == pytest.approx(25.0)
    assert results["relative_intensity"] == pytest.approx(1.0)
    assert results["observable_orders"] == (
        -4, -3, -2, -1, 0, 1, 2, 3, 4
    )


def test_simulation_at_first_order_maximum():
    config = make_config(
        observation_angle=math.asin(0.25)
    )
    simulation = DiffractionGratingSimulation(config)

    results = simulation.execute()

    assert results["intensity"] == pytest.approx(25.0)
    assert results["relative_intensity"] == pytest.approx(1.0)


def test_simulation_returns_expected_keys():
    simulation = DiffractionGratingSimulation(make_config())

    assert set(simulation.execute()) == {
        "phase_difference",
        "intensity",
        "relative_intensity",
        "observable_orders",
    }


def test_simulation_implements_protocol():
    simulation = DiffractionGratingSimulation(make_config())

    assert isinstance(simulation, Simulation)


def test_engine_executes_simulation():
    simulation = DiffractionGratingSimulation(make_config())
    engine = SimulationEngine()
    result = engine.run(simulation)

    assert isinstance(result, SimulationResult)
    assert result.outputs["intensity"] == pytest.approx(25.0)


def test_invalid_config_type_is_rejected():
    with pytest.raises(TypeError):
        DiffractionGratingSimulation("invalid")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("slit_separation", 0.0),
        ("slit_separation", -1.0),
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("number_of_slits", 1),
        ("number_of_slits", True),
        ("number_of_slits", 2.5),
        ("observation_angle", float("nan")),
        ("amplitude", -1.0),
        ("amplitude", float("inf")),
    ],
)
def test_invalid_config_values_are_rejected(field, value):
    parameters = {
        "slit_separation": 2e-6,
        "wavelength": 500e-9,
        "number_of_slits": 5,
        "observation_angle": 0.0,
        "amplitude": 1.0,
    }
    parameters[field] = value

    with pytest.raises(ValueError):
        DiffractionGratingConfig(**parameters)
