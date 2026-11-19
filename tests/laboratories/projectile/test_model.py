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
    height = maximum_height(30.0, 45.0, 9.80665)
    expected = (30.0/math.sqrt(2))**2/(2*9.80665)
    assert height == pytest.approx(expected)

def test_maximum_height_with_initial_height():
    height = maximum_height(30.0, 45.0, 9.80665, 10.0)
    expected = 10 + (30.0/math.sqrt(2))**2/(2*9.80665)
    assert height == pytest.approx(expected)

def test_trajectory_starts_at_initial_position():
    points = trajectory_points(30.0,45.0,9.80665)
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

@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf"), "fast", True],
)
def test_invalid_initial_speed_raises_value_error(invalid_value):
    with pytest.raises(ValueError):
        velocity_components(invalid_value, 45.0)


@pytest.mark.parametrize(
    "invalid_value",
    [float("nan"), float("inf"), float("-inf"), "forty-five", True],
)
def test_invalid_launch_angle_raises_value_error(invalid_value):
    with pytest.raises(ValueError):
        velocity_components(30.0, invalid_value)



@pytest.mark.parametrize(
    "invalid_gravity",
    [0.0, -9.80665, float("nan"), float("inf"), "gravity", True],
)
@pytest.mark.parametrize(
    "function,args",
    [
        (position_at_time, (30.0, 45.0, 0.0)),
        (velocity_at_time, (30.0, 45.0, 0.0)),
        (time_to_max_height, (30.0, 45.0)),
        (maximum_height, (30.0, 45.0)),
        (total_flight_time, (30.0, 45.0)),
        (horizontal_range, (30.0, 45.0)),
        (speed_at_time, (30.0, 45.0, 0.0)),
        (trajectory_points, (30.0, 45.0)),
    ],
)
def test_invalid_gravity_raises_value_error(
    function, args, invalid_gravity
):
    with pytest.raises(ValueError):
        function(*args, invalid_gravity)



@pytest.mark.parametrize(
    "invalid_value",
    [-1.0, float("nan"), float("inf"), float("-inf"), "later", True],
)
def test_invalid_time_raises_value_error(invalid_value):
    with pytest.raises(ValueError):
        position_at_time(30.0, 45.0, invalid_value, 9.80665)

    with pytest.raises(ValueError):
        velocity_at_time(30.0, 45.0, invalid_value, 9.80665)

    with pytest.raises(ValueError):
        speed_at_time(30.0, 45.0, invalid_value, 9.80665)


@pytest.mark.parametrize(
    "invalid_height",
    [-1.0, float("nan"), float("inf"), float("-inf"), "high", True],
)
def test_invalid_initial_height_raises_value_error(invalid_height):
    with pytest.raises(ValueError):
        position_at_time(
            30.0, 45.0, 0.0, 9.80665, invalid_height
        )

    with pytest.raises(ValueError):
        maximum_height(
            30.0, 45.0, 9.80665, invalid_height
        )

    with pytest.raises(ValueError):
        total_flight_time(
            30.0, 45.0, 9.80665, invalid_height
        )

    with pytest.raises(ValueError):
        horizontal_range(
            30.0, 45.0, 9.80665, invalid_height
        )

    with pytest.raises(ValueError):
        trajectory_points(
            30.0, 45.0, 9.80665, invalid_height
        )


@pytest.mark.parametrize(
    "invalid_step",
    [0.0, -0.1, float("nan"), float("inf"), float("-inf"), "slow", True],
)
def test_invalid_time_step_raises_value_error(invalid_step):
    with pytest.raises(ValueError):
        trajectory_points(
            30.0, 45.0, 9.80665, time_step=invalid_step
        )

def test_zero_speed_from_positive_height():
    flight_time = total_flight_time(
        0.0, 0.0, 9.80665, initial_height=10.0
    )
    expected = math.sqrt(20.0 / 9.80665)

    assert flight_time == pytest.approx(expected)

def test_downward_launch_from_positive_height():
    flight_time = total_flight_time(
        10.0, -90.0, 9.80665, initial_height=10.0
    )
    expected = (
        2 * 10.0
        / (math.sqrt(10.0**2 + 2 * 9.80665 * 10.0) + 10.0)
    )

    assert flight_time == pytest.approx(expected)

def test_downward_launch_with_small_initial_height():
    height = 1e-10
    speed = 100.0
    gravity = 9.80665

    flight_time = total_flight_time(
        speed, -90.0, gravity, initial_height=height
    )

    expected = (
        2 * height
        / (math.sqrt(speed**2 + 2 * gravity * height) + speed)
    )

    assert flight_time == pytest.approx(expected, rel=1e-12)

def test_zero_height_downward_launch_has_zero_flight_time():
    flight_time = total_flight_time(
        10.0, -45.0, 9.80665, initial_height=0.0
    )

    assert flight_time == pytest.approx(0.0)

def test_complementary_launch_angles_have_equal_range():
    range_30 = horizontal_range(30.0, 30.0, 9.80665)
    range_60 = horizontal_range(30.0, 60.0, 9.80665)

    assert range_30 == pytest.approx(range_60)

def test_velocity_is_zero_vertically_at_maximum_height():
    time = time_to_max_height(30.0, 45.0, 9.80665)

    _, vertical_velocity = velocity_at_time(
        30.0, 45.0, time, 9.80665
    )

    assert vertical_velocity == pytest.approx(0.0, abs=1e-12)

def test_range_equals_horizontal_velocity_times_flight_time():
    horizontal_velocity, _ = velocity_components(30.0, 45.0)

    flight_time = total_flight_time(30.0, 45.0, 9.80665)
    distance = horizontal_range(30.0, 45.0, 9.80665)

    assert distance == pytest.approx(horizontal_velocity * flight_time)

def test_trajectory_endpoint_with_non_divisible_time_step():
    points = trajectory_points(
        30.0, 45.0, 9.80665, time_step=0.3
    )

    assert points[-1][1] == pytest.approx(0.0, abs=1e-12)

def test_reference_case_30_degree_upward_launch():
    """Independent reference: v0=20, angle=30degree, g=10, h=0"""
    gravity= 10.0
    vx,vy = velocity_components(20.0,30.0)
    assert vx == pytest.approx(10.0 * math.sqrt(3))
    assert vy == pytest.approx(10.0)
    assert time_to_max_height(20.0,30.0, gravity) == pytest.approx(1.0)
    assert maximum_height(20.0,30.0,gravity) == pytest.approx(5.0)
    assert total_flight_time(20.0,30.0,gravity) == pytest.approx(2.0)
    assert horizontal_range(20.0,30.0,gravity) ==  pytest.approx(20.0*math.sqrt(3))

def test_reference_case_horizontal_launch_from_height():
    """Independent reference: v0=10, angle=0°, g=10, h=20."""
    gravity = 10.0

    assert time_to_max_height(10.0, 0.0, gravity) == pytest.approx(0.0)
    assert maximum_height(10.0, 0.0, gravity, initial_height=20.0) == pytest.approx(20.0)
    assert total_flight_time(10.0, 0.0, gravity, initial_height=20.0) == pytest.approx(2.0)
    assert horizontal_range(10.0, 0.0, gravity, initial_height=20.0) == pytest.approx(20.0)

    x, y = position_at_time(
        10.0, 0.0, 1.0, gravity, initial_height=20.0
    )
    assert x == pytest.approx(10.0)
    assert y == pytest.approx(15.0)

    vx, vy = velocity_at_time(10.0, 0.0, 1.0, gravity)
    assert vx == pytest.approx(10.0)
    assert vy == pytest.approx(-10.0)

    assert speed_at_time(10.0, 0.0, 1.0, gravity) == pytest.approx(10.0 * math.sqrt(2))


def test_reference_case_downward_launch_from_height():
    """Independent reference: v0=10, angle=-90°, g=10, h=20."""
    gravity = 10.0
    expected_flight_time = math.sqrt(5.0) - 1.0

    flight_time = total_flight_time(
        10.0, -90.0, gravity, initial_height=20.0
    )

    assert flight_time == pytest.approx(expected_flight_time)

    assert maximum_height(10.0, -90.0, gravity, initial_height=20.0) == pytest.approx(20.0)

    assert horizontal_range(10.0, -90.0, gravity, initial_height=20.0) == pytest.approx(0.0, abs=1e-12)

    _, final_vertical_velocity = velocity_at_time(
        10.0, -90.0, flight_time, gravity
    )

    assert final_vertical_velocity == pytest.approx(-10.0 * math.sqrt(5.0))
