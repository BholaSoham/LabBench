
"""Tests for two-dimensional rectangular membrane standing waves."""

import math

import pytest

from labbench.laboratories.waves.two_dimensional import (
    standing_waves as waves,
)


def test_membrane_wave_speed():
    assert waves.membrane_wave_speed(100.0, 4.0) == pytest.approx(5.0)


@pytest.mark.parametrize(
    ("tension", "density"),
    [
        (0.0, 1.0),
        (-1.0, 1.0),
        (1.0, 0.0),
        (1.0, -1.0),
        (math.inf, 1.0),
        (1.0, math.nan),
    ],
)
def test_wave_speed_rejects_invalid_parameters(tension, density):
    with pytest.raises((ValueError, TypeError)):
        waves.membrane_wave_speed(tension, density)


def test_modal_wave_numbers():
    kx, ky, total = waves.modal_wave_numbers(2.0, 4.0, 1, 2)

    assert kx == pytest.approx(math.pi / 2)
    assert ky == pytest.approx(math.pi / 2)
    assert total == pytest.approx(math.pi / math.sqrt(2))


@pytest.mark.parametrize("mode", [0, -1, True, 1.5])
def test_modal_wave_numbers_reject_invalid_mode(mode):
    with pytest.raises(ValueError):
        waves.modal_wave_numbers(2.0, 4.0, mode, 1)


def test_natural_angular_frequency():
    result = waves.natural_angular_frequency(
        100.0, 4.0, 2.0, 2.0, 1, 1
    )
    assert result == pytest.approx(5.0 * math.pi / math.sqrt(2))


def test_natural_frequency():
    result = waves.natural_frequency(
        100.0, 4.0, 2.0, 2.0, 1, 1
    )
    assert result == pytest.approx(5.0 / (2.0 * math.sqrt(2)))


def test_frequency_increases_with_mode_number():
    fundamental = waves.natural_frequency(
        100.0, 4.0, 2.0, 2.0, 1, 1
    )
    higher_mode = waves.natural_frequency(
        100.0, 4.0, 2.0, 2.0, 2, 1
    )
    assert higher_mode > fundamental


def test_frequency_decreases_with_membrane_size():
    small = waves.natural_frequency(
        100.0, 4.0, 2.0, 2.0, 1, 1
    )
    large = waves.natural_frequency(
        100.0, 4.0, 4.0, 4.0, 1, 1
    )
    assert large == pytest.approx(small / 2.0)


def test_mode_shape_at_centre_for_fundamental_mode():
    result = waves.mode_shape(2.0, 2.0, 1, 1, 1.0, 1.0)
    assert result == pytest.approx(1.0)


def test_mode_shape_is_zero_on_fixed_boundaries():
    assert waves.mode_shape(2.0, 3.0, 2, 1, 0.0, 1.5) == pytest.approx(0.0)
    assert waves.mode_shape(2.0, 3.0, 2, 1, 2.0, 1.5) == pytest.approx(0.0)
    assert waves.mode_shape(2.0, 3.0, 2, 1, 1.0, 0.0) == pytest.approx(0.0)
    assert waves.mode_shape(2.0, 3.0, 2, 1, 1.0, 3.0) == pytest.approx(0.0)


def test_mode_shape_is_zero_on_internal_nodal_line():
    assert waves.mode_shape(2.0, 2.0, 2, 1, 1.0, 1.0) == pytest.approx(0.0)


@pytest.mark.parametrize(
    ("x", "y"),
    [(-0.1, 1.0), (2.1, 1.0), (1.0, -0.1), (1.0, 2.1)],
)
def test_mode_shape_rejects_positions_outside_membrane(x, y):
    with pytest.raises(ValueError):
        waves.mode_shape(2.0, 2.0, 1, 1, x, y)


def test_displacement_at_antinode_and_maximum_time():
    result = waves.displacement(
        amplitude=0.5,
        tension=100.0,
        surface_density=4.0,
        length_x=2.0,
        length_y=2.0,
        mode_m=1,
        mode_n=1,
        x=1.0,
        y=1.0,
        time=0.0,
        phase=math.pi / 2,
    )
    assert result == pytest.approx(0.5)


def test_displacement_is_zero_on_fixed_edge():
    result = waves.displacement(
        0.5, 100.0, 4.0, 2.0, 2.0, 1, 1,
        0.0, 1.0, 0.0, math.pi / 2,
    )
    assert result == pytest.approx(0.0, abs=1e-12)


def test_displacement_is_bounded_by_amplitude():
    for x, y, time in [(0.2, 0.3, 0.1), (1.0, 1.0, 0.5), (1.7, 0.8, 1.2)]:
        result = waves.displacement(
            0.75, 100.0, 4.0, 2.0, 2.0, 2, 1,
            x, y, time,
        )
        assert abs(result) <= 0.75


def test_displacement_rejects_negative_time():
    with pytest.raises((ValueError, TypeError)):
        waves.displacement(
            0.5, 100.0, 4.0, 2.0, 2.0, 1, 1,
            1.0, 1.0, -1.0,
        )


def test_nodal_lines_include_boundaries_and_internal_lines():
    x_lines, y_lines = waves.nodal_lines(6.0, 4.0, 3, 2)

    assert x_lines == pytest.approx((0.0, 2.0, 4.0, 6.0))
    assert y_lines == pytest.approx((0.0, 2.0, 4.0))


def test_antinodes_are_cartesian_products_of_modal_extrema():
    result = waves.antinode_positions(4.0, 2.0, 2, 1)

    assert len(result) == 2
    assert result[0] == pytest.approx((1.0, 1.0))
    assert result[1] == pytest.approx((3.0, 1.0))


def test_number_of_antinodes_equals_product_of_mode_numbers():
    result = waves.antinode_positions(4.0, 3.0, 3, 2)
    assert len(result) == 6
