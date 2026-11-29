
"""Tests for the sound simulation adapter."""

from types import MappingProxyType
import pytest
from labbench.laboratories.waves.mechanical.sound_simulation import (
    SoundConfig,
    SoundSimulation,
)


@pytest.fixture
def config():
    return SoundConfig(
        density=1.2,
        bulk_modulus=141178.8,
        frequency=400.0,
        pressure_amplitude=2.0,
        radiating_area=0.5,
        distance=2.0,
    )


def test_config_creation(config):
    assert config.density == 1.2
    assert config.frequency == 400.0
    assert config.pressure_amplitude == 2.0


def test_config_is_immutable(config):
    with pytest.raises(AttributeError):
        config.frequency = 500.0


def test_simulation_rejects_invalid_config():
    with pytest.raises(TypeError):
        SoundSimulation(object())


def test_simulation_name(config):
    assert SoundSimulation(config).name == "Sound Properties and Propagation"


def test_inputs_are_read_only(config):
    inputs = SoundSimulation(config).inputs

    assert isinstance(inputs, MappingProxyType)
    assert inputs["frequency"] == 400.0

    with pytest.raises(TypeError):
        inputs["frequency"] = 500.0


def test_execute_returns_expected_outputs(config):
    outputs = SoundSimulation(config).execute()

    expected_keys = {
        "sound_speed",
        "period",
        "wavelength",
        "wave_number",
        "angular_frequency",
        "acoustic_impedance",
        "rms_pressure",
        "particle_velocity_amplitude",
        "particle_displacement_amplitude",
        "average_intensity",
        "acoustic_power",
        "intensity_level",
        "sound_pressure_level",
        "propagated_intensity",
        "propagated_pressure_amplitude",
        "propagated_sound_pressure_level",
    }

    assert set(outputs) == expected_keys
    assert outputs["sound_speed"] == pytest.approx(343.0)
    assert outputs["wavelength"] == pytest.approx(343.0 / 400.0)
    assert outputs["acoustic_impedance"] == pytest.approx(411.6)


def test_execute_outputs_are_read_only(config):
    outputs = SoundSimulation(config).execute()

    assert isinstance(outputs, MappingProxyType)

    with pytest.raises(TypeError):
        outputs["sound_speed"] = 1.0


def test_zero_pressure_amplitude_is_supported():
    config = SoundConfig(
        density=1.2,
        bulk_modulus=141178.8,
        frequency=400.0,
        pressure_amplitude=0.0,
        radiating_area=0.5,
        distance=2.0,
    )

    outputs = SoundSimulation(config).execute()

    assert outputs["average_intensity"] == 0.0
    assert outputs["acoustic_power"] == 0.0
    assert outputs["intensity_level"] is None
    assert outputs["sound_pressure_level"] is None
    assert outputs["propagated_intensity"] == 0.0
    assert outputs["propagated_sound_pressure_level"] is None


@pytest.mark.parametrize(
    "overrides",
    [
        {"density": 0.0},
        {"density": -1.0},
        {"bulk_modulus": 0.0},
        {"bulk_modulus": -1.0},
        {"frequency": 0.0},
        {"frequency": -1.0},
        {"pressure_amplitude": -1.0},
        {"radiating_area": -1.0},
        {"distance": 0.0},
        {"distance": -1.0},
        {"reference_pressure": 0.0},
        {"reference_intensity": 0.0},
    ],
)
def test_config_rejects_invalid_inputs(overrides):
    values = {
        "density": 1.2,
        "bulk_modulus": 1.4112e5,
        "frequency": 400.0,
        "pressure_amplitude": 2.0,
        "radiating_area": 0.5,
        "distance": 2.0,
    }
    values.update(overrides)

    with pytest.raises(ValueError):
        SoundConfig(**values)
