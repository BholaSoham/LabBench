
"""Tests for two-dimensional wavefront mathematics."""

import math

import pytest

from labbench.laboratories.waves.two_dimensional import wavefronts


def test_wave_number():
    assert wavefronts.wave_number(2.0) == pytest.approx(math.pi)


def test_phase_velocity():
    assert wavefronts.phase_velocity(3.0, 4.0) == pytest.approx(12.0)


def test_angular_frequency():
    assert wavefronts.angular_frequency(2.0) == pytest.approx(4.0 * math.pi)


def test_wavefront_spacing_equals_wavelength():
    assert wavefronts.wavefront_spacing(3.5) == pytest.approx(3.5)


@pytest.mark.parametrize("wavelength", [0.0, -1.0, math.inf, math.nan])
def test_wave_number_rejects_invalid_wavelength(wavelength):
    with pytest.raises((ValueError, TypeError)):
        wavefronts.wave_number(wavelength)


@pytest.mark.parametrize("frequency", [0.0, -1.0, math.inf, math.nan])
def test_phase_velocity_rejects_invalid_frequency(frequency):
    with pytest.raises((ValueError, TypeError)):
        wavefronts.phase_velocity(frequency, 2.0)


@pytest.mark.parametrize("index", [-1, True, 1.5])
def test_plane_offset_rejects_invalid_wavefront_index(index):
    with pytest.raises(ValueError):
        wavefronts.plane_wavefront_offset(2.0, 1.0, 0.0, index)


def test_plane_wavefront_at_origin_at_initial_time():
    result = wavefronts.plane_wavefront_offset(2.0, 1.0, 0.0)
    assert result == pytest.approx(0.0)


def test_plane_wavefront_moves_by_phase_velocity():
    result = wavefronts.plane_wavefront_offset(
        wavelength=2.0,
        frequency=3.0,
        time=0.5,
    )
    assert result == pytest.approx(3.0)


def test_successive_plane_wavefronts_are_one_wavelength_apart():
    first = wavefronts.plane_wavefront_offset(2.0, 1.0, 0.5, 0)
    second = wavefronts.plane_wavefront_offset(2.0, 1.0, 0.5, 1)

    assert second - first == pytest.approx(2.0)


def test_plane_wavefront_respects_initial_phase():
    result = wavefronts.plane_wavefront_offset(
        wavelength=4.0,
        frequency=1.0,
        time=0.0,
        phase=math.pi,
    )
    assert result == pytest.approx(-2.0)


def test_plane_wavefront_point_along_positive_x():
    result = wavefronts.plane_wavefront_point(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        propagation_angle=0.0,
    )
    assert result == pytest.approx((1.0, 0.0))


def test_plane_wavefront_point_along_positive_y():
    result = wavefronts.plane_wavefront_point(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        propagation_angle=math.pi / 2,
    )
    assert result[0] == pytest.approx(0.0, abs=1e-12)
    assert result[1] == pytest.approx(1.0)


def test_plane_wavefront_uses_origin():
    result = wavefronts.plane_wavefront_point(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        propagation_angle=0.0,
        origin_x=3.0,
        origin_y=4.0,
    )
    assert result == pytest.approx((4.0, 4.0))


def test_plane_wavefront_supports_tangential_offset():
    result = wavefronts.plane_wavefront_point(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        propagation_angle=0.0,
        tangential_offset=3.0,
    )
    assert result == pytest.approx((1.0, 3.0))


def test_plane_wavefront_supports_negative_direction():
    result = wavefronts.plane_wavefront_point(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        propagation_angle=0.0,
        direction=-1,
    )
    assert result == pytest.approx((-1.0, 0.0))


@pytest.mark.parametrize("direction", [0, 2, -2, True, 1.0])
def test_plane_wavefront_rejects_invalid_direction(direction):
    with pytest.raises(ValueError):
        wavefronts.plane_wavefront_point(
            2.0, 1.0, 0.5, 0.0, direction=direction
        )


def test_circular_wavefront_radius_at_initial_origin():
    assert wavefronts.circular_wavefront_radius(
        2.0, 1.0, 0.0
    ) == pytest.approx(0.0)


def test_circular_wavefront_radius_increases_with_time():
    result = wavefronts.circular_wavefront_radius(
        wavelength=2.0,
        frequency=3.0,
        time=0.5,
    )
    assert result == pytest.approx(3.0)


def test_successive_circular_wavefronts_are_one_wavelength_apart():
    first = wavefronts.circular_wavefront_radius(2.0, 1.0, 0.5, 0)
    second = wavefronts.circular_wavefront_radius(2.0, 1.0, 0.5, 1)

    assert second - first == pytest.approx(2.0)


def test_circular_wavefront_respects_initial_phase():
    result = wavefronts.circular_wavefront_radius(
        wavelength=4.0,
        frequency=1.0,
        time=0.0,
        phase=-math.pi,
    )
    assert result == pytest.approx(2.0)


def test_circular_wavefront_rejects_negative_radius():
    with pytest.raises(ValueError):
        wavefronts.circular_wavefront_radius(
            wavelength=2.0,
            frequency=1.0,
            time=0.0,
            phase=math.pi,
        )


def test_circular_wavefront_point_at_zero_angle():
    result = wavefronts.circular_wavefront_point(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        angle=0.0,
    )
    assert result == pytest.approx((1.0, 0.0))


def test_circular_wavefront_point_at_quarter_turn():
    result = wavefronts.circular_wavefront_point(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        angle=math.pi / 2,
    )
    assert result[0] == pytest.approx(0.0, abs=1e-12)
    assert result[1] == pytest.approx(1.0)


def test_circular_wavefront_uses_source_position():
    result = wavefronts.circular_wavefront_point(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        angle=0.0,
        origin_x=3.0,
        origin_y=4.0,
    )
    assert result == pytest.approx((4.0, 4.0))


def test_circular_wavefront_points_returns_requested_count():
    points = wavefronts.circular_wavefront_points(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        sample_count=12,
    )
    assert len(points) == 12


def test_circular_wavefront_points_are_on_same_radius():
    points = wavefronts.circular_wavefront_points(
        wavelength=2.0,
        frequency=1.0,
        time=0.5,
        origin_x=2.0,
        origin_y=3.0,
        sample_count=16,
    )

    for x, y in points:
        assert math.hypot(x - 2.0, y - 3.0) == pytest.approx(1.0)


@pytest.mark.parametrize("sample_count", [0, 1, 2, -1, True, 3.5])
def test_circular_wavefront_points_rejects_invalid_sample_count(sample_count):
    with pytest.raises(ValueError):
        wavefronts.circular_wavefront_points(
            2.0, 1.0, 0.5, sample_count=sample_count
        )


def test_plane_wavefront_rejects_non_finite_position():
    with pytest.raises((ValueError, TypeError)):
        wavefronts.plane_wavefront_point(
            2.0, 1.0, 0.5, 0.0, origin_x=math.inf
        )


def test_circular_wavefront_rejects_non_finite_angle():
    with pytest.raises((ValueError, TypeError)):
        wavefronts.circular_wavefront_point(
            2.0, 1.0, 0.5, math.nan
        )
