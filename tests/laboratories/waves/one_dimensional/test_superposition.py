
import math
from dataclasses import FrozenInstanceError
import pytest
from labbench.laboratories.waves.one_dimensional.superposition import (
    HarmonicWaveComponent,
    superposed_displacement,
)
from labbench.laboratories.waves.one_dimensional import harmonic



def make_wave(
    amplitude=1.0,
    wavelength=2.0 * math.pi,
    frequency=1.0,
    phase=0.0,
    direction=1,
):
    return HarmonicWaveComponent(
        amplitude=amplitude,
        wavelength=wavelength,
        frequency=frequency,
        phase=phase,
        direction=direction,
    )

def test_single_wave_matches_harmonic_model():
    wave = make_wave()
    expected = harmonic.transverse_displacement(
        amplitude=wave.amplitude,
        wavelength=wave.wavelength,
        frequency=wave.frequency,
        position=0.5,
        time=0.25,
        phase=wave.phase,
        direction=wave.direction,
    )

    result = superposed_displacement([wave], 0.5, 0.25)
    assert result == pytest.approx(expected)


def test_two_wave_superposition():
    waves = [make_wave(), make_wave(phase=math.pi / 2)]
    result = superposed_displacement(waves, 0.0, 0.0)
    assert result == pytest.approx(1.0)


def test_three_wave_superposition():
    waves = [
        make_wave(amplitude=1.0),
        make_wave(amplitude=2.0, phase=math.pi / 2),
        make_wave(amplitude=3.0, phase=math.pi),
    ]

    result = superposed_displacement(waves, 0.0, 0.0)
    assert result == pytest.approx(2.0)

def test_constructive_interference():
    wave = make_wave(amplitude=2.0)
    result = superposed_displacement(
        [wave, wave],
        position=math.pi / 2,
        time=0.0,
    )

    assert result == pytest.approx(4.0)


def test_destructive_interference():
    waves = [
        make_wave(amplitude=2.0),
        make_wave(amplitude=2.0, phase=math.pi),
    ]

    result = superposed_displacement(waves, 0.0, 0.0)
    assert result == pytest.approx(0.0, abs=1e-12)


def test_partial_destructive_interference():
    waves = [
        make_wave(amplitude=3.0, phase=math.pi / 2),
        make_wave(amplitude=1.0, phase=-math.pi / 2),
    ]

    result = superposed_displacement(waves, 0.0, 0.0)

    assert result == pytest.approx(2.0)

def test_opposite_propagation_directions():
    waves = [
        make_wave(direction=1),
        make_wave(direction=-1),
    ]

    result = superposed_displacement(waves, 0.5, 0.0)
    assert math.isfinite(result)


def test_superposition_is_independent_of_component_order():
    waves = [
        make_wave(amplitude=1.0),
        make_wave(amplitude=2.0, phase=0.5),
        make_wave(amplitude=3.0, phase=1.0),
    ]

    forward = superposed_displacement(waves, 0.4, 0.2)
    reverse = superposed_displacement(list(reversed(waves)), 0.4, 0.2)
    assert forward == pytest.approx(reverse)


def test_zero_amplitude_components_do_not_change_result():
    waves = [
        make_wave(amplitude=1.0),
        make_wave(amplitude=0.0, phase=1.2),
    ]
    
    result = superposed_displacement(waves, 0.5, 0.2)
    expected = superposed_displacement([waves[0]], 0.5, 0.2)
    assert result == pytest.approx(expected)


def test_resultant_displacement_is_finite():
    waves = [make_wave(), make_wave(phase=0.5)]
    result = superposed_displacement(waves, 0.5, 0.25)
    assert math.isfinite(result)

def test_empty_wave_sequence_is_rejected():
    with pytest.raises(ValueError):
        superposed_displacement([], 0.0, 0.0)


@pytest.mark.parametrize("waves", ["wave", b"wave", None, 123])
def test_invalid_wave_sequence_type_is_rejected(waves):
    with pytest.raises(TypeError):
        superposed_displacement(waves, 0.0, 0.0)


def test_invalid_component_type_is_rejected():
    with pytest.raises(TypeError):
        superposed_displacement([object()], 0.0, 0.0)


@pytest.mark.parametrize("position", [math.nan, math.inf, -math.inf, True, "0"])
def test_invalid_position_is_rejected(position):
    with pytest.raises(ValueError):
        superposed_displacement([make_wave()], position, 0.0)


@pytest.mark.parametrize("time", [-1.0, math.nan, math.inf, -math.inf, True, "1"])
def test_invalid_time_is_rejected(time):
    with pytest.raises(ValueError):
        superposed_displacement([make_wave()], 0.0, time)

@pytest.mark.parametrize("amplitude", [-1.0, math.nan, math.inf, True, "1"])
def test_invalid_amplitude_is_rejected(amplitude):
    with pytest.raises(ValueError):
        make_wave(amplitude=amplitude)


@pytest.mark.parametrize("wavelength", [0.0, -1.0, math.nan, math.inf, True])
def test_invalid_wavelength_is_rejected(wavelength):
    with pytest.raises(ValueError):
        make_wave(wavelength=wavelength)


@pytest.mark.parametrize("frequency", [0.0, -1.0, math.nan, math.inf, True])
def test_invalid_frequency_is_rejected(frequency):
    with pytest.raises(ValueError):
        make_wave(frequency=frequency)


@pytest.mark.parametrize("phase", [math.nan, math.inf, -math.inf, True, "0"])
def test_invalid_phase_is_rejected(phase):
    with pytest.raises(ValueError):
        make_wave(phase=phase)


@pytest.mark.parametrize("direction", [0, 2, -2, True, False, 1.0, -1.0])
def test_invalid_direction_is_rejected(direction):
    with pytest.raises(ValueError):
        make_wave(direction=direction)

def test_wave_component_is_immutable():
    wave = make_wave()

    with pytest.raises(FrozenInstanceError):
        wave.amplitude = 5.0
