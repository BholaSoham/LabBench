
"""Tests for the acoustic pressure simulation adapter."""

from types import MappingProxyType

import pytest

from labbench.laboratories.waves.mechanical.acoustic_pressure_simulation import (
    AcousticPressureConfig,
    AcousticPressureSimulation,
)


@pytest.fixture
def config():
    return AcousticPressureConfig(
        pressure_amplitude=3000.0,
        density=1000.0,
        bulk_modulus=2.25e9,
        frequency=150.0,
    )


def test_config_creation(config):
    assert config.pressure_amplitude == 3000.0
    assert config.density == 1000.0
    assert config.bulk_modulus == 2.25e9


def test_config_is_immutable(config):
    with pytest.raises(AttributeError):
        config.frequency = 200.0


def test_simulation_rejects_invalid_config():
    with pytest.raises(TypeError):
        AcousticPressureSimulation(object())


def test_simulation_name(config):
    simulation = AcousticPressureSimulation(config)
    assert simulation.name == "Plane Harmonic Acoustic Pressure Wave"


def test_inputs_are_read_only(config):
    inputs = AcousticPressureSimulation(config).inputs

    assert isinstance(inputs, MappingProxyType)
    assert inputs["frequency"] == 150.0

    with pytest.raises(TypeError):
        inputs["frequency"] = 200.0


def test_execute_returns_expected_outputs(config):
    outputs = AcousticPressureSimulation(config).execute()

    expected_keys = {
        "sound_speed",
        "wavelength",
        "wave_number",
        "angular_frequency",
        "acoustic_impedance",
        "pressure_variation",
        "particle_displacement",
        "particle_velocity",
        "particle_acceleration",
        "instantaneous_intensity",
        "average_intensity",
    }

    assert set(outputs) == expected_keys
    assert outputs["sound_speed"] == pytest.approx(1500.0)
    assert outputs["wavelength"] == pytest.approx(10.0)
    assert outputs["acoustic_impedance"] == pytest.approx(1.5e6)


def test_execute_outputs_are_read_only(config):
    outputs = AcousticPressureSimulation(config).execute()

    assert isinstance(outputs, MappingProxyType)

    with pytest.raises(TypeError):
        outputs["sound_speed"] = 1.0


@pytest.mark.parametrize(
    "overrides",
    [
        {"pressure_amplitude": -1.0},
        {"density": 0.0},
        {"density": -1.0},
        {"bulk_modulus": 0.0},
        {"bulk_modulus": -1.0},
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
        "pressure_amplitude": 3000.0,
        "density": 1000.0,
        "bulk_modulus": 2.25e9,
        "frequency": 150.0,
    }
    values.update(overrides)

    with pytest.raises(ValueError):
        AcousticPressureConfig(**values)
