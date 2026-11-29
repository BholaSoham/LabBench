
"""Tests for the Doppler simulation adapter."""

from types import MappingProxyType
import pytest
from labbench.laboratories.waves.mechanical.doppler_simulation import (
    DopplerConfig,
    DopplerSimulation,
)


@pytest.fixture
def config():
    return DopplerConfig(
        source_frequency=440.0,
        sound_speed=343.0,
        source_velocity=30.0,
        observer_velocity=10.0,
    )


def test_config_creation(config):
    assert config.source_frequency == 440.0
    assert config.sound_speed == 343.0
    assert config.source_velocity == 30.0
    assert config.observer_velocity == 10.0


def test_config_is_immutable(config):
    with pytest.raises(AttributeError):
        config.source_frequency = 500.0


def test_simulation_rejects_invalid_config():
    with pytest.raises(TypeError):
        DopplerSimulation(object())


def test_simulation_name(config):
    assert DopplerSimulation(config).name == "Classical Doppler Effect"


def test_inputs_are_read_only(config):
    inputs = DopplerSimulation(config).inputs

    assert isinstance(inputs, MappingProxyType)
    assert inputs["source_frequency"] == 440.0

    with pytest.raises(TypeError):
        inputs["source_frequency"] = 500.0


def test_execute_returns_expected_outputs(config):
    outputs = DopplerSimulation(config).execute()

    expected_keys = {
        "source_frequency",
        "observed_frequency",
        "frequency_shift",
        "doppler_ratio",
        "emitted_wavelength",
        "wavelength_towards_observer",
        "source_mach_number",
        "observer_mach_number",
    }

    assert set(outputs) == expected_keys
    assert outputs["observed_frequency"] == pytest.approx(
        440.0 * (343.0 + 10.0) / (343.0 - 30.0)
    )
    assert outputs["frequency_shift"] == pytest.approx(
        outputs["observed_frequency"] - 440.0
    )
    assert outputs["source_mach_number"] == pytest.approx(30.0 / 343.0)
    assert outputs["observer_mach_number"] == pytest.approx(10.0 / 343.0)


def test_execute_outputs_are_read_only(config):
    outputs = DopplerSimulation(config).execute()

    assert isinstance(outputs, MappingProxyType)

    with pytest.raises(TypeError):
        outputs["observed_frequency"] = 1.0


def test_stationary_configuration():
    config = DopplerConfig(
        source_frequency=440.0,
        sound_speed=343.0,
    )
    outputs = DopplerSimulation(config).execute()

    assert outputs["observed_frequency"] == pytest.approx(440.0)
    assert outputs["frequency_shift"] == pytest.approx(0.0)
    assert outputs["doppler_ratio"] == pytest.approx(1.0)


@pytest.mark.parametrize(
    "overrides",
    [
        {"source_frequency": 0.0},
        {"source_frequency": -1.0},
        {"sound_speed": 0.0},
        {"sound_speed": -1.0},
        {"source_velocity": 343.0},
        {"source_velocity": -343.0},
        {"observer_velocity": 343.0},
        {"observer_velocity": -343.0},
        {"source_velocity": float("nan")},
        {"observer_velocity": float("inf")},
        {"source_velocity": True},
        {"observer_velocity": True},
    ],
)
def test_config_rejects_invalid_inputs(overrides):
    values = {
        "source_frequency": 440.0,
        "sound_speed": 343.0,
        "source_velocity": 0.0,
        "observer_velocity": 0.0,
    }
    values.update(overrides)

    with pytest.raises(ValueError):
        DopplerConfig(**values)
