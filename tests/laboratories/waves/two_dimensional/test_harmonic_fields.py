"""Tests for two-dimensional harmonic wave-field mathematics."""

import math
import pytest
from labbench.laboratories.waves.two_dimensional import harmonic_fields as fields


def test_wave_number():
    assert fields.wave_number(2.0) == pytest.approx(math.pi)


def test_angular_frequency():
    assert fields.angular_frequency(2.0) == pytest.approx(4.0 * math.pi)


def test_phase_velocity():
    assert fields.phase_velocity(3.0, 4.0) == pytest.approx(12.0)


@pytest.mark.parametrize("wavelength", [0.0, -1.0, math.inf, math.nan])
def test_wave_number_rejects_invalid_wavelength(wavelength):
    with pytest.raises((ValueError, TypeError)):
        fields.wave_number(wavelength)


@pytest.mark.parametrize("frequency", [0.0, -1.0, math.inf, math.nan])
def test_angular_frequency_rejects_invalid_frequency(frequency):
    with pytest.raises((ValueError, TypeError)):
        fields.angular_frequency(frequency)


def test_wave_vector_along_positive_x():
    kx, ky = fields.wave_vector_components(2.0, 0.0)
    assert kx == pytest.approx(math.pi)
    assert ky == pytest.approx(0.0, abs=1e-12)


def test_wave_vector_along_positive_y():
    kx, ky = fields.wave_vector_components(2.0, math.pi / 2)
    assert kx == pytest.approx(0.0, abs=1e-12)
    assert ky == pytest.approx(math.pi)


def test_wave_vector_at_45_degrees():
    kx, ky = fields.wave_vector_components(2.0, math.pi / 4)
    expected = math.pi / math.sqrt(2)
    assert kx == pytest.approx(expected)
    assert ky == pytest.approx(expected)


def test_wave_vector_negative_direction():
    positive = fields.wave_vector_components(2.0, math.pi / 4, 1)
    negative = fields.wave_vector_components(2.0, math.pi / 4, -1)

    assert negative[0] == pytest.approx(-positive[0])
    assert negative[1] == pytest.approx(-positive[1])


@pytest.mark.parametrize("direction", [0, 2, -2, True, 1.0])
def test_wave_vector_rejects_invalid_direction(direction):
    with pytest.raises(ValueError):
        fields.wave_vector_components(2.0, 0.0, direction)


def test_plane_wave_phase_at_origin():
    phase = fields.plane_wave_phase(
        wavelength=2.0,
        frequency=1.0,
        x=0.0,
        y=0.0,
        time=0.0,
        phase=0.5,
    )
    assert phase == pytest.approx(0.5)


def test_plane_wave_phase_spatial_variation():
    phase = fields.plane_wave_phase(
        wavelength=2.0,
        frequency=1.0,
        x=1.0,
        y=0.0,
        time=0.0,
    )
    assert phase == pytest.approx(math.pi)


def test_plane_wave_phase_temporal_variation():
    phase = fields.plane_wave_phase(
        wavelength=2.0,
        frequency=1.0,
        x=0.0,
        y=0.0,
        time=0.25,
    )
    assert phase == pytest.approx(-math.pi / 2)


def test_plane_wave_phase_arbitrary_propagation_angle():
    phase = fields.plane_wave_phase(
        wavelength=2.0,
        frequency=1.0,
        x=1.0,
        y=1.0,
        time=0.0,
        propagation_angle=math.pi / 4,
    )
    expected = math.pi * math.sqrt(2)
    assert phase == pytest.approx(expected)


def test_plane_wave_displacement_at_zero_phase():
    displacement = fields.plane_wave_displacement(
        amplitude=3.0,
        wavelength=2.0,
        frequency=1.0,
        x=0.0,
        y=0.0,
        time=0.0,
    )
    assert displacement == pytest.approx(0.0)


def test_plane_wave_displacement_at_quarter_cycle():
    displacement = fields.plane_wave_displacement(
        amplitude=3.0,
        wavelength=2.0,
        frequency=1.0,
        x=0.0,
        y=0.0,
        time=0.25,
        phase=math.pi,
    )
    assert displacement == pytest.approx(3.0)


def test_plane_wave_displacement_is_bounded_by_amplitude():
    for x in [0.0, 0.3, 1.2, 4.5]:
        displacement = fields.plane_wave_displacement(
            amplitude=2.5,
            wavelength=1.7,
            frequency=3.2,
            x=x,
            y=0.7,
            time=0.4,
            propagation_angle=0.8,
        )
        assert abs(displacement) <= 2.5


def test_plane_wave_negative_direction():
    positive = fields.plane_wave_phase(
        2.0, 1.0, 0.5, 0.0, 0.0, direction=1
    )
    negative = fields.plane_wave_phase(
        2.0, 1.0, 0.5, 0.0, 0.0, direction=-1
    )
    assert positive == pytest.approx(-negative)


def test_circular_wave_phase_at_known_radius():
    phase = fields.circular_wave_phase(
        wavelength=2.0,
        frequency=1.0,
        x=1.0,
        y=0.0,
        time=0.0,
    )
    assert phase == pytest.approx(math.pi)


def test_circular_wave_phase_uses_arbitrary_source():
    phase = fields.circular_wave_phase(
        wavelength=2.0,
        frequency=1.0,
        x=3.0,
        y=2.0,
        time=0.0,
        source_x=2.0,
        source_y=2.0,
    )
    assert phase == pytest.approx(math.pi)


def test_circular_wave_phase_temporal_variation():
    phase = fields.circular_wave_phase(
        wavelength=2.0,
        frequency=1.0,
        x=1.0,
        y=0.0,
        time=0.25,
    )
    assert phase == pytest.approx(math.pi / 2)


def test_circular_wave_rejects_source_position():
    with pytest.raises(ValueError):
        fields.circular_wave_phase(
            wavelength=2.0,
            frequency=1.0,
            x=0.0,
            y=0.0,
            time=0.0,
        )


def test_circular_wave_amplitude_at_reference_radius():
    displacement = fields.circular_wave_displacement(
        amplitude=2.0,
        wavelength=4.0,
        frequency=1.0,
        x=1.0,
        y=0.0,
        time=0.0,
        reference_radius=1.0,
        phase=0.0,
    )
    assert displacement == pytest.approx(2.0)


def test_circular_wave_amplitude_follows_cylindrical_spreading():
    near = fields.circular_wave_displacement(
        amplitude=2.0,
        wavelength=4.0,
        frequency=1.0,
        x=1.0,
        y=0.0,
        time=0.0,
        phase=0.0,
    )
    far = fields.circular_wave_displacement(
        amplitude=2.0,
        wavelength=4.0,
        frequency=1.0,
        x=5.0,
        y=0.0,
        time=0.0,
        phase=0.0,
    )

    assert near == pytest.approx(2.0)
    assert far == pytest.approx(2.0 / math.sqrt(5.0))


def test_circular_wave_uses_arbitrary_source_position():
    displacement = fields.circular_wave_displacement(
        amplitude=2.0,
        wavelength=4.0,
        frequency=1.0,
        x=3.0,
        y=2.0,
        time=0.0,
        source_x=2.0,
        source_y=2.0,
        phase=0.0,
    )
    assert displacement == pytest.approx(2.0)


def test_circular_wave_rejects_source_position():
    with pytest.raises(ValueError):
        fields.circular_wave_displacement(
            amplitude=1.0,
            wavelength=2.0,
            frequency=1.0,
            x=0.0,
            y=0.0,
            time=0.0,
        )


def test_circular_wave_rejects_invalid_reference_radius():
    with pytest.raises((ValueError, TypeError)):
        fields.circular_wave_displacement(
            amplitude=1.0,
            wavelength=2.0,
            frequency=1.0,
            x=1.0,
            y=0.0,
            time=0.0,
            reference_radius=0.0,
        )


def test_zero_amplitude_plane_wave():
    assert fields.plane_wave_displacement(
        0.0, 2.0, 1.0, 1.0, 1.0, 0.5
    ) == pytest.approx(0.0)


def test_zero_amplitude_circular_wave():
    assert fields.circular_wave_displacement(
        0.0, 2.0, 1.0, 1.0, 0.0, 0.5
    ) == pytest.approx(0.0)


@pytest.mark.parametrize("time", [-1.0, math.inf, math.nan])
def test_plane_wave_rejects_invalid_time(time):
    with pytest.raises((ValueError, TypeError)):
        fields.plane_wave_phase(2.0, 1.0, 0.0, 0.0, time)


def test_plane_wave_rejects_non_finite_result():
    with pytest.raises(ValueError):
        fields.plane_wave_phase(
            wavelength=1e-308,
            frequency=1.0,
            x=1e308,
            y=0.0,
            time=0.0,
        )