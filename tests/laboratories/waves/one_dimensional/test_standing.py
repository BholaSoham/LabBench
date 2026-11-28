
import math
import pytest
from labbench.laboratories.waves.one_dimensional.standing import StandingWave


def make_wave(length=2.0, wave_speed=10.0, amplitude=1.0, mode=1):
    return StandingWave(
        length=length,
        wave_speed=wave_speed,
        amplitude=amplitude,
        mode=mode,
    )


def test_fundamental_wavelength():
    wave = make_wave(mode=1)
    assert wave.wavelength == pytest.approx(4.0)


def test_second_harmonic_wavelength():
    wave = make_wave(mode=2)
    assert wave.wavelength == pytest.approx(2.0)


def test_resonant_frequency():
    wave = make_wave(mode=1)
    assert wave.frequency == pytest.approx(2.5)


def test_higher_mode_frequency():
    wave = make_wave(mode=3)
    assert wave.frequency == pytest.approx(7.5)


def test_angular_frequency():
    wave = make_wave()
    assert wave.angular_frequency == pytest.approx(5.0 * math.pi)


def test_wave_number():
    wave = make_wave()
    assert wave.wave_number == pytest.approx(math.pi / 2)


def test_displacement_at_fixed_endpoint():
    wave = make_wave()
    assert wave.displacement(0.0, 0.0) == pytest.approx(0.0)
    assert wave.displacement(2.0, 0.0) == pytest.approx(0.0)


def test_displacement_at_antinode():
    wave = make_wave()
    assert wave.displacement(1.0, 0.0) == pytest.approx(1.0)


def test_displacement_time_dependence():
    wave = make_wave()
    assert wave.displacement(1.0, 0.0) == pytest.approx(1.0)
    assert wave.displacement(1.0, 1.0 / (4.0 * wave.frequency)) == pytest.approx(0.0)


def test_node_positions_fundamental():
    wave = make_wave(mode=1)
    assert wave.node_positions() == pytest.approx((0.0, 2.0))


def test_node_positions_second_mode():
    wave = make_wave(mode=2)
    assert wave.node_positions() == pytest.approx((0.0, 1.0, 2.0))


def test_antinode_positions_fundamental():
    wave = make_wave(mode=1)
    assert wave.antinode_positions() == pytest.approx((1.0,))


def test_antinode_positions_second_mode():
    wave = make_wave(mode=2)
    assert wave.antinode_positions() == pytest.approx((0.5, 1.5))


def test_maximum_amplitude_at_antinode():
    wave = make_wave(amplitude=3.0)
    assert wave.maximum_amplitude_at(1.0) == pytest.approx(3.0)


def test_maximum_amplitude_at_node():
    wave = make_wave()
    assert wave.maximum_amplitude_at(0.0) == pytest.approx(0.0)


@pytest.mark.parametrize("length", [0.0, -1.0, math.inf, math.nan, True])
def test_invalid_length(length):
    with pytest.raises(ValueError):
        make_wave(length=length)


@pytest.mark.parametrize("speed", [0.0, -1.0, math.inf, math.nan, True])
def test_invalid_wave_speed(speed):
    with pytest.raises(ValueError):
        make_wave(wave_speed=speed)


@pytest.mark.parametrize("amplitude", [-1.0, math.inf, math.nan, True])
def test_invalid_amplitude(amplitude):
    with pytest.raises(ValueError):
        make_wave(amplitude=amplitude)


@pytest.mark.parametrize("mode", [0, -1, 1.5, True, "2"])
def test_invalid_mode(mode):
    with pytest.raises(ValueError):
        make_wave(mode=mode)


@pytest.mark.parametrize("position", [-1.0, 2.1, math.inf, math.nan, True])
def test_invalid_displacement_position(position):
    wave = make_wave()
    with pytest.raises(ValueError):
        wave.displacement(position, 0.0)


@pytest.mark.parametrize("time", [-1.0, math.inf, math.nan, True])
def test_invalid_displacement_time(time):
    wave = make_wave()
    with pytest.raises(ValueError):
        wave.displacement(1.0, time)


def test_invalid_maximum_amplitude_position():
    wave = make_wave()
    with pytest.raises(ValueError):
        wave.maximum_amplitude_at(3.0)


def test_standing_wave_is_immutable():
    wave = make_wave()
    with pytest.raises(AttributeError):
        wave.mode = 2
