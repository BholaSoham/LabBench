
import math
import pytest
from labbench.laboratories.waves.one_dimensional.harmonic import (
    angular_frequency,
    phase_velocity,
    transverse_displacement,
    wave_number,
)


def test_wave_number():
    assert wave_number(2.0) == pytest.approx(math.pi)

def test_angular_frequency():
    assert angular_frequency(5.0) == pytest.approx(10.0 * math.pi)

def test_phase_velocity():
    assert phase_velocity(5.0, 2.0) == pytest.approx(10.0)

def test_transverse_displacement_at_origin():
    assert transverse_displacement(
        amplitude=2.0,
        wavelength=4.0,
        frequency=2.0,
        position=0.0,
        time=0.0,
    ) == pytest.approx(0.0)

def test_transverse_displacement_at_quarter_wavelength():
    assert transverse_displacement(
        amplitude=2.0,
        wavelength=4.0,
        frequency=1.0,
        position=1.0,
        time=0.0,
    ) == pytest.approx(2.0)

def test_transverse_displacement_negative_direction():
    assert transverse_displacement(
        amplitude=2.0,
        wavelength=4.0,
        frequency=1.0,
        position=1.0,
        time=0.0,
        direction=-1,
    ) == pytest.approx(-2.0)

def test_zero_amplitude_produces_zero_displacement():
    assert transverse_displacement(
        amplitude=0.0,
        wavelength=4.0,
        frequency=1.0,
        position=1.0,
        time=0.5,
    ) == pytest.approx(0.0)

@pytest.mark.parametrize(
    "wavelength",
    [0.0, -1.0, math.inf, math.nan],
)
def test_invalid_wavelength(wavelength):
    with pytest.raises(ValueError):
        wave_number(wavelength)

@pytest.mark.parametrize(
    "frequency",
    [0.0, -1.0, math.inf, math.nan],
)
def test_invalid_frequency(frequency):
    with pytest.raises(ValueError):
        angular_frequency(frequency)

@pytest.mark.parametrize("direction", [0, 2, -2, True, False])
def test_invalid_direction(direction):
    with pytest.raises(ValueError):
        transverse_displacement(
            amplitude=1.0,
            wavelength=2.0,
            frequency=1.0,
            position=0.0,
            time=0.0,
            direction=direction,
        )


@pytest.mark.parametrize("direction", [1.0, -1.0, 1.5, "1", None])
def test_direction_must_be_an_integer(direction):
    with pytest.raises(ValueError):
        transverse_displacement(
            amplitude=1.0,
            wavelength=2.0,
            frequency=1.0,
            position=0.0,
            time=0.0,
            direction=direction,
        )


def test_extremely_small_wavelength_is_rejected():
    with pytest.raises(ValueError):
        wave_number(1e-320)


def test_extremely_large_frequency_is_rejected():
    with pytest.raises(ValueError):
        angular_frequency(1e308)


def test_extreme_values_cannot_produce_infinite_phase_velocity():
    with pytest.raises(ValueError):
        phase_velocity(1e308, 1e308)


def test_extreme_position_cannot_produce_non_finite_phase():
    with pytest.raises(ValueError):
        transverse_displacement(
            amplitude=1.0,
            wavelength=1e-308,
            frequency=1.0,
            position=1e308,
            time=0.0,
        )

def test_displacement_is_periodic_in_space():
    parameters = dict(
        amplitude=2.0,
        wavelength=4.0,
        frequency=1.0,
        position=0.75,
        time=0.2,
    )

    first = transverse_displacement(**parameters)
    parameters["position"] += 4.0
    second = transverse_displacement(**parameters)

    assert second == pytest.approx(first)


def test_displacement_is_periodic_in_time():
    parameters = dict(
        amplitude=2.0,
        wavelength=4.0,
        frequency=2.0,
        position=0.75,
        time=0.2,
    )

    first = transverse_displacement(**parameters)
    parameters["time"] += 0.5
    second = transverse_displacement(**parameters)

    assert second == pytest.approx(first)


def test_displacement_is_bounded_by_amplitude():
    for position in [0.0, 0.5, 1.0, 2.0, 3.5]:
        for time in [0.0, 0.1, 0.25, 0.5, 1.0]:
            displacement = transverse_displacement(
                amplitude=3.0,
                wavelength=2.0,
                frequency=2.0,
                position=position,
                time=time,
            )

            assert abs(displacement) <= 3.0


def test_positive_direction_phase_moves_towards_positive_x():
    parameters = dict(
        amplitude=1.0,
        wavelength=4.0,
        frequency=1.0,
        position=0.0,
        time=0.0,
        direction=1,
    )

    initial = transverse_displacement(**parameters)

    parameters["position"] += 1.0
    parameters["time"] += 0.25

    later = transverse_displacement(**parameters)

    assert later == pytest.approx(initial)


def test_negative_direction_phase_moves_towards_negative_x():
    parameters = dict(
        amplitude=1.0,
        wavelength=4.0,
        frequency=1.0,
        position=0.0,
        time=0.0,
        direction=-1,
    )

    initial = transverse_displacement(**parameters)

    parameters["position"] -= 1.0
    parameters["time"] += 0.25

    later = transverse_displacement(**parameters)

    assert later == pytest.approx(initial)
