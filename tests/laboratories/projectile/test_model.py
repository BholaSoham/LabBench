import math
import pytest
from labbench.laboratories.projectile.model import (
    velocity_components, position_at_time,
    velocity_at_time, time_to_max_height,
    maximum_height, total_flight_time,
    horizontal_range, speed_at_time,
    trajectory_points
)

def test_velocity_components_at_zero_degrees():
    horizontal,vertical = velocity_components(30.0, 0.0)
    assert horizontal == pytest.approx(30.0)
    assert vertical == pytest.approx(0.0)

def test_velocity_components_at_45_degrees():
    horizontal,vertical = velocity_components(30.0,45.0)
    expected = 30.0/math.sqrt(2)
    assert horizontal == pytest.approx(expected)
    assert vertical == pytest.approx(expected)

def test_velocity_components_at_90_degrees():
    horizontal,vertical = velocity_components(30.0,90.0)
    assert horizontal == pytest.approx(0.0, abs=1e-12)
    assert vertical == pytest.approx(30.0)

def test_negative_speed_raises_value_error():
    with pytest.raises(ValueError):
        velocity_components(-30.0, 45.0)

def test_infinite_angle_raises_value_error():
    with pytest.raises(ValueError):
        velocity_components(30.0, float("inf"))

def test_position_at_time_zero():
    x,y = position_at_time(30.0,45.0,0.0,9.80665)
    assert x == pytest.approx(0.0)
    assert y == pytest.approx(0.0)

def test_position_at_one_second():
    x,y = position_at_time(30.0,45.0,1.0,9.80665)
    expected_y = (30.0/math.sqrt(2))-(0.5*9.80665)
    assert x == pytest.approx(21.2132034356)
    assert y == pytest.approx(expected_y)

def test_velocity_at_time_zero():
    vx,vy = velocity_at_time(30.0, 45.0, 0.0, 9.80665)
    expected = 30.0/math.sqrt(2)
    assert vx == pytest.approx(expected)
    assert vy == pytest.approx(expected)

def test_horizontal_velocity_remains_constant():
    vx_initial, _ = velocity_at_time(30.0, 45.0, 0.0, 9.80665)
    vx_later, _ = velocity_at_time(30.0, 45.0, 2.0, 9.80665)
    assert vx_later == pytest.approx(vx_initial)


def test_vertical_velocity_decreases():
    _, vy_initial = velocity_at_time(30.0, 45.0, 0.0, 9.80665)
    _, vy_later = velocity_at_time(30.0, 45.0, 2.0, 9.80665)
    assert vy_later < vy_initial

def test_time_to_max_height_at_45_degrees():
    time = time_to_max_height(30.0,45.0,9.80665)
    expected = (30.0/math.sqrt(2))/9.80665
    assert time == pytest.approx(expected)

def test_time_to_max_height_at_zero_degrees():
    time = time_to_max_height(30.0,0.0,9.80665)
    assert time == pytest.approx(0.0)

def test_maximum_height_at_45_degrees():
    height = maximum_height(30.0, 45.0, 9.80655)
    expected = (30.0/math.sqrt(2))**2/(2*9.80655)
    assert height == pytest.approx(expected)

def test_maximum_height_with_initial_height():
    height = maximum_height(30.0, 45.0, 9.80655, 10.0)
    expected = 10 + (30.0/math.sqrt(2))**2/(2*9.80655)
    assert height == pytest.approx(expected)

def test_trajectory_starts_at_initial_position():
    points = trajectory_points(30.0,45.0,9.80655)
    assert points[0] == pytest.approx((0.0,0.0))

def test_trajectory_lands_at_ground_level():
    points = trajectory_points(30.0, 45.0, 9.80665)
    assert points[-1][1] == pytest.approx(0.0, abs=1e-12)


def test_trajectory_from_initial_height():
    points = trajectory_points(20.0, 0.0, 9.80665,initial_height=10.0,time_step=0.1)
    assert points[0] == pytest.approx((0.0, 10.0))
    assert points[-1][1] == pytest.approx(0.0, abs=1e-12)


def test_zero_speed_at_ground_returns_one_point():
    points = trajectory_points(0.0, 45.0, 9.80665)
    assert points == [(0.0, 0.0)]


def test_vertical_downward_launch():
    points = trajectory_points(10.0, -90.0, 9.80665,initial_height=10.0)
    assert points[0] == pytest.approx((0.0, 10.0))
    assert points[-1][0] == pytest.approx(0.0, abs=1e-12)
    assert points[-1][1] == pytest.approx(0.0, abs=1e-12)


def test_invalid_time_step_raises_value_error():
    with pytest.raises(ValueError):
        trajectory_points(30.0, 45.0, 9.80665, time_step=0.0)

def test_total_flight_time_at_45_degrees():
    flight_time = total_flight_time(30.0, 45.0, 9.80665)
    expected = 2 * (30.0 / math.sqrt(2)) / 9.80665
    assert flight_time == pytest.approx(expected)


def test_total_flight_time_from_initial_height():
    flight_time = total_flight_time(
        20.0, 0.0, 9.80665, initial_height=10.0
    )
    expected = math.sqrt(2 * 10.0 / 9.80665)
    assert flight_time == pytest.approx(expected)


def test_horizontal_range_at_45_degrees():
    distance = horizontal_range(30.0, 45.0, 9.80665)
    expected = (30.0 / math.sqrt(2)) * (
        2 * (30.0 / math.sqrt(2)) / 9.80665
    )
    assert distance == pytest.approx(expected)


def test_speed_at_time():
    speed = speed_at_time(30.0, 45.0, 1.0, 9.80665)
    vx = 30.0 / math.sqrt(2)
    vy = (30.0 / math.sqrt(2)) - 9.80665
    expected = math.sqrt(vx**2 + vy**2)
    assert speed == pytest.approx(expected)

