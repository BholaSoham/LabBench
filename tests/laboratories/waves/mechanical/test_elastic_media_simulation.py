
"""Tests for the elastic-media simulation adapter."""

from types import MappingProxyType
import pytest
from labbench.laboratories.waves.mechanical.elastic_media_simulation import (
    ElasticMediaConfig,
    ElasticMediaSimulation,
)


@pytest.fixture
def config():
    return ElasticMediaConfig(
        amplitude=0.01,
        density=1000.0,
        youngs_modulus=4.0e9,
        frequency=100.0,
        position=0.0,
        time=0.0,
    )


def test_config_creation(config):
    assert config.amplitude == 0.01
    assert config.density == 1000.0
    assert config.youngs_modulus == 4.0e9


def test_config_is_immutable(config):
    with pytest.raises(AttributeError):
        config.amplitude = 0.02


def test_simulation_rejects_invalid_config():
    with pytest.raises(TypeError):
        ElasticMediaSimulation(object())


def test_simulation_name(config):
    simulation = ElasticMediaSimulation(config)
    assert simulation.name == "Longitudinal Wave in Elastic Media"


def test_inputs_are_read_only(config):
    simulation = ElasticMediaSimulation(config)
    inputs = simulation.inputs

    assert isinstance(inputs, MappingProxyType)
    assert inputs["frequency"] == 100.0

    with pytest.raises(TypeError):
        inputs["frequency"] = 200.0


def test_execute_returns_expected_outputs(config):
    simulation = ElasticMediaSimulation(config)
    outputs = simulation.execute()

    expected_keys = {
        "wave_speed",
        "wavelength",
        "wave_number",
        "angular_frequency",
        "displacement",
        "particle_velocity",
        "particle_acceleration",
        "strain",
        "stress",
        "energy_density",
    }

    assert set(outputs) == expected_keys
    assert outputs["wave_speed"] == pytest.approx(2000.0)
    assert outputs["wavelength"] == pytest.approx(20.0)


def test_execute_outputs_are_read_only(config):
    outputs = ElasticMediaSimulation(config).execute()

    assert isinstance(outputs, MappingProxyType)

    with pytest.raises(TypeError):
        outputs["wave_speed"] = 1.0


def test_energy_density_output_is_read_only(config):
    outputs = ElasticMediaSimulation(config).execute()

    assert isinstance(outputs["energy_density"], MappingProxyType)

    with pytest.raises(TypeError):
        outputs["energy_density"]["total"] = 0.0


@pytest.mark.parametrize(
    "overrides",
    [
        {"amplitude": -1.0},
        {"density": 0.0},
        {"density": -1.0},
        {"youngs_modulus": 0.0},
        {"youngs_modulus": -1.0},
        {"frequency": 0.0},
        {"frequency": -1.0},
        {"time": -1.0},
        {"direction": 0},
        {"direction": 2},
        {"direction": True},
    ],
)
def test_config_rejects_invalid_inputs(overrides):
    values = {
        "amplitude": 0.01,
        "density": 1000.0,
        "youngs_modulus": 4.0e9,
        "frequency": 100.0,
    }
    values.update(overrides)

    with pytest.raises(ValueError):
        ElasticMediaConfig(**values)
