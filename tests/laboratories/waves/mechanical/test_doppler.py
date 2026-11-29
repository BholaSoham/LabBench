
"""Tests for the classical Doppler effect."""

import pytest
from labbench.laboratories.waves.mechanical import doppler


SOUND_SPEED = 343.0
SOURCE_FREQUENCY = 440.0


def test_stationary_source_and_observer():
    result = doppler.observed_frequency(
        SOURCE_FREQUENCY, SOUND_SPEED
    )
    assert result == pytest.approx(SOURCE_FREQUENCY)


def test_stationary_doppler_ratio_is_one():
    assert doppler.doppler_ratio(SOUND_SPEED) == pytest.approx(1.0)


def test_approaching_source_increases_frequency():
    result = doppler.observed_frequency(
        SOURCE_FREQUENCY, SOUND_SPEED, source_velocity=30.0
    )
    expected = SOURCE_FREQUENCY * SOUND_SPEED / (SOUND_SPEED - 30.0)
    assert result == pytest.approx(expected)
    assert result > SOURCE_FREQUENCY


def test_receding_source_decreases_frequency():
    result = doppler.observed_frequency(
        SOURCE_FREQUENCY, SOUND_SPEED, source_velocity=-30.0
    )
    expected = SOURCE_FREQUENCY * SOUND_SPEED / (SOUND_SPEED + 30.0)
    assert result == pytest.approx(expected)
    assert result < SOURCE_FREQUENCY


def test_approaching_observer_increases_frequency():
    result = doppler.observed_frequency(
        SOURCE_FREQUENCY, SOUND_SPEED, observer_velocity=30.0
    )
    expected = SOURCE_FREQUENCY * (
        SOUND_SPEED + 30.0
    ) / SOUND_SPEED
    assert result == pytest.approx(expected)
    assert result > SOURCE_FREQUENCY


def test_receding_observer_decreases_frequency():
    result = doppler.observed_frequency(
        SOURCE_FREQUENCY, SOUND_SPEED, observer_velocity=-30.0
    )
    expected = SOURCE_FREQUENCY * (
        SOUND_SPEED - 30.0
    ) / SOUND_SPEED
    assert result == pytest.approx(expected)
    assert result < SOURCE_FREQUENCY


def test_source_and_observer_both_approaching():
    result = doppler.observed_frequency(
        SOURCE_FREQUENCY,
        SOUND_SPEED,
        source_velocity=20.0,
        observer_velocity=15.0,
    )
    expected = SOURCE_FREQUENCY * (
        (SOUND_SPEED + 15.0) / (SOUND_SPEED - 20.0)
    )
    assert result == pytest.approx(expected)


def test_source_and_observer_both_receding():
    result = doppler.observed_frequency(
        SOURCE_FREQUENCY,
        SOUND_SPEED,
        source_velocity=-20.0,
        observer_velocity=-15.0,
    )
    expected = SOURCE_FREQUENCY * (
        (SOUND_SPEED - 15.0) / (SOUND_SPEED + 20.0)
    )
    assert result == pytest.approx(expected)


def test_source_approaches_while_observer_recedes():
    result = doppler.observed_frequency(
        SOURCE_FREQUENCY,
        SOUND_SPEED,
        source_velocity=20.0,
        observer_velocity=-15.0,
    )
    expected = SOURCE_FREQUENCY * (
        (SOUND_SPEED - 15.0) / (SOUND_SPEED - 20.0)
    )
    assert result == pytest.approx(expected)


def test_source_recedes_while_observer_approaches():
    result = doppler.observed_frequency(
        SOURCE_FREQUENCY,
        SOUND_SPEED,
        source_velocity=-20.0,
        observer_velocity=15.0,
    )
    expected = SOURCE_FREQUENCY * (
        (SOUND_SPEED + 15.0) / (SOUND_SPEED + 20.0)
    )
    assert result == pytest.approx(expected)


def test_frequency_shift_is_observed_minus_source():
    observed = doppler.observed_frequency(
        SOURCE_FREQUENCY, SOUND_SPEED, source_velocity=20.0
    )
    shift = doppler.frequency_shift(
        SOURCE_FREQUENCY, SOUND_SPEED, source_velocity=20.0
    )
    assert shift == pytest.approx(observed - SOURCE_FREQUENCY)


def test_emitted_wavelength():
    assert doppler.emitted_wavelength(
        SOURCE_FREQUENCY, SOUND_SPEED
    ) == pytest.approx(SOUND_SPEED / SOURCE_FREQUENCY)


def test_wavelength_decreases_for_approaching_source():
    result = doppler.wavelength_towards_observer(
        SOURCE_FREQUENCY, SOUND_SPEED, source_velocity=30.0
    )
    assert result == pytest.approx(
        (SOUND_SPEED - 30.0) / SOURCE_FREQUENCY
    )
    assert result < doppler.emitted_wavelength(
        SOURCE_FREQUENCY, SOUND_SPEED
    )


def test_wavelength_increases_for_receding_source():
    result = doppler.wavelength_towards_observer(
        SOURCE_FREQUENCY, SOUND_SPEED, source_velocity=-30.0
    )
    assert result == pytest.approx(
        (SOUND_SPEED + 30.0) / SOURCE_FREQUENCY
    )


def test_source_mach_number():
    assert doppler.source_mach_number(
        34.3, SOUND_SPEED
    ) == pytest.approx(0.1)


def test_observer_mach_number():
    assert doppler.observer_mach_number(
        -34.3, SOUND_SPEED
    ) == pytest.approx(-0.1)


@pytest.mark.parametrize(
    "speed, source_velocity, observer_velocity",
    [
        (0, 0, 0),
        (-1, 0, 0),
        (SOUND_SPEED, SOUND_SPEED, 0),
        (SOUND_SPEED, -SOUND_SPEED, 0),
        (SOUND_SPEED, 0, SOUND_SPEED),
        (SOUND_SPEED, 0, -SOUND_SPEED),
        (SOUND_SPEED, float("nan"), 0),
        (SOUND_SPEED, 0, float("inf")),
        (SOUND_SPEED, True, 0),
        (SOUND_SPEED, 0, True),
    ],
)
def test_invalid_doppler_ratio_inputs(
    speed, source_velocity, observer_velocity
):
    with pytest.raises(ValueError):
        doppler.doppler_ratio(
            speed, source_velocity, observer_velocity
        )


@pytest.mark.parametrize(
    "frequency", [0, -1, float("nan"), float("inf"), True]
)
def test_invalid_source_frequency(frequency):
    with pytest.raises(ValueError):
        doppler.observed_frequency(frequency, SOUND_SPEED)


def test_source_velocity_must_be_subsonic():
    with pytest.raises(ValueError):
        doppler.wavelength_towards_observer(
            SOURCE_FREQUENCY, SOUND_SPEED, source_velocity=SOUND_SPEED
        )


def test_zero_source_velocity_gives_emitted_wavelength():
    result = doppler.wavelength_towards_observer(
        SOURCE_FREQUENCY, SOUND_SPEED
    )
    assert result == pytest.approx(
        doppler.emitted_wavelength(SOURCE_FREQUENCY, SOUND_SPEED)
    )
