"""
Projectile Motion Mathematical model
this module contains the equations and calculations for ideal projectile motion
"""
import math
import sys
from numbers import Real

def _validate_finite(name:str,value:float,*,minimum:float | None = None, strictly_greater:bool = False) -> float:
    """Validate a real, finite numeric input and return it as a float. """

    if isinstance(value,bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a real number.")
    try:
        value = float(value)
    except (OverflowError, TypeError, ValueError):
        raise ValueError(f"{name} must be a finite number.") from None

    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite.")

    if minimum is not None:
        if strictly_greater and value <= minimum:
            raise ValueError(f"{name} must be greater than {minimum}.")
        if not strictly_greater and value < minimum:
            raise ValueError(f"{name} must be at least {minimum}.")
    
    return value



def velocity_components(initial_speed:float, launch_angle_deg:float) -> tuple[float, float]:
    """
    Calculate the horizontal and vertical velocity components.

    Parameters:
        initial_speed: Initial speed in metres per second.
        launch_angle_deg: Launch angle in degrees, measured
                          counterclockwise from the +x axis.

    Returns:
        A tuple containing (horizontal_velocity, vertical_velocity)
        in metres per second.
    """
    initial_speed = _validate_finite(
        "Initial speed", initial_speed, minimum=0
    )
    launch_angle_deg = _validate_finite(
        "Launch angle", launch_angle_deg
    )

    angle_rad = math.radians(launch_angle_deg)
    horizontal_velocity = initial_speed * math.cos(angle_rad)
    vertical_velocity = initial_speed * math.sin(angle_rad)

    return horizontal_velocity,vertical_velocity

def position_at_time(initial_speed:float, launch_angle_deg:float, time:float, gravity:float, initial_height:float = 0.0) -> tuple[float,float]:
    """
    Calculate the projectile's position at a given time.

    Parameters:
        initial_speed: Initial speed in metres per second.
        launch_angle_deg: Launch angle in degrees.
        time: Elapsed time in seconds.
        gravity: Gravitational acceleration in m/s².
        initial_height: Initial height in metres.

    Returns:
        A tuple containing (horizontal_position, vertical_position)
        in metres.
    """
    initial_speed = _validate_finite(
        "Initial speed", initial_speed, minimum=0
    )
    launch_angle_deg = _validate_finite(
        "Launch angle", launch_angle_deg
    )
    time = _validate_finite("Time", time, minimum=0)
    gravity = _validate_finite(
        "Gravity", gravity, minimum=0, strictly_greater=True
    )
    initial_height = _validate_finite(
        "Initial height", initial_height, minimum=0
    )

    horizontal_velocity,vertical_velocity = velocity_components(
        initial_speed,
        launch_angle_deg
    )
    horizontal_position = horizontal_velocity * time
    vertical_position = (initial_height+vertical_velocity*time - 0.5 *gravity * time**2)

    return horizontal_position,vertical_position

def velocity_at_time(initial_speed:float, launch_angle_deg:float, time:float, gravity:float) -> tuple[float,float]:
    """
    Calculate the projectile's velocity at a given time.
    Returns:
        A tuple containing (horizontal_velocity, vertical_velocity) in metres per second
    """

    initial_speed = _validate_finite(
        "Initial speed", initial_speed, minimum=0
    )
    launch_angle_deg = _validate_finite(
        "Launch angle", launch_angle_deg
    )
    time = _validate_finite("Time", time, minimum=0)
    gravity = _validate_finite(
        "Gravity", gravity, minimum=0, strictly_greater=True
    )
    
    horizontal_velocity, vertical_velocity = velocity_components(initial_speed,launch_angle_deg)
    vertical_velocity_at_time = vertical_velocity - gravity * time
    
    return horizontal_velocity, vertical_velocity_at_time

def time_to_max_height(initial_speed:float, launch_angle_deg:float, gravity:float) -> float:
    """
    Calculate the time taken to reach maximum height.
    Returns:
        time in seconds
    """

    initial_speed = _validate_finite(
        "Initial speed", initial_speed, minimum=0
    )
    launch_angle_deg = _validate_finite(
        "Launch angle", launch_angle_deg
    )
    gravity = _validate_finite(
        "Gravity", gravity, minimum=0, strictly_greater=True
    )
    _, vertical_velocity = velocity_components(initial_speed, launch_angle_deg)

    return max(vertical_velocity, 0.0)/gravity

def maximum_height(initial_speed:float, launch_angle_deg:float, gravity:float, initial_height:float = 0.0) -> float:
    """
    Calculate the maximum vertical height reached by an ideal projectile.
    Returns:
        Maximum height (in metres)
    """
    initial_speed = _validate_finite(
        "Initial speed", initial_speed, minimum=0
    )
    launch_angle_deg = _validate_finite(
        "Launch angle", launch_angle_deg
    )
    gravity = _validate_finite(
        "Gravity", gravity, minimum=0, strictly_greater=True
    )
    initial_height = _validate_finite(
        "Initial height", initial_height, minimum=0
    )
    
    _, vertical_velocity = velocity_components(initial_speed,launch_angle_deg)
    height_gain = max(vertical_velocity,0.0) **2 / (2*gravity)

    return initial_height + height_gain

def total_flight_time(initial_speed:float, launch_angle_deg:float, gravity:float, initial_height:float = 0.0) -> float:
    """
    Calculate the time until the projectile reaches ground level.

    Assumes:
        - No air resistance.
        - Constant gravitational acceleration.
        - Ground level is y = 0.

    Returns:
        Total flight time in seconds.    
    """
    initial_speed = _validate_finite(
        "Initial speed", initial_speed, minimum=0
    )
    launch_angle_deg = _validate_finite(
        "Launch angle", launch_angle_deg
    )
    gravity = _validate_finite(
        "Gravity", gravity, minimum=0, strictly_greater=True
    )
    initial_height = _validate_finite(
        "Initial height", initial_height, minimum=0
    )
    
    _, vertical_velocity = velocity_components(initial_speed,launch_angle_deg)
    discriminant_root = math.sqrt(
        vertical_velocity**2 + 2 * gravity * initial_height
    )
    if vertical_velocity >= 0:
        flight_time = (
            vertical_velocity +discriminant_root
        )/gravity
    elif initial_height == 0:
        flight_time = 0.0
    else:
        flight_time = (
            2*initial_height
        )/ (discriminant_root - vertical_velocity)

    return flight_time

def horizontal_range(initial_speed:float, launch_angle_deg:float, gravity:float, initial_height:float = 0.0) -> float:
    """
    Calculate the horizontal distance travelled
    before the projectile reaches ground level.

    Returns:
        Horizontal range in metres.
    """
    horizontal_velocity, _ = velocity_components(initial_speed, launch_angle_deg)
    flight_time = total_flight_time(initial_speed,launch_angle_deg,gravity,initial_height)

    return horizontal_velocity * flight_time

def speed_at_time(initial_speed:float, launch_angle_deg:float, time:float, gravity:float) -> float:
    """
    Calculate the magnitude of the projectile's velocity
    at a given time.

    Returns:
        Speed in metres per second.
    """
    horizontal_velocity, vertical_velocity = velocity_at_time(initial_speed,launch_angle_deg,time,gravity)
    
    return math.sqrt(horizontal_velocity**2 + vertical_velocity**2)


def trajectory_points(initial_speed: float,launch_angle_deg: float,gravity: float,initial_height: float = 0.0,time_step: float = 0.05) -> list[tuple[float, float]]:
    """
    Generate coordinates representing the projectile's trajectory.

    Returns:
        A list of (x, y) positions in metres.
    """

    time_step = _validate_finite("Time step",time_step,minimum=0,strictly_greater=True)
    flight_time = total_flight_time(initial_speed,launch_angle_deg,gravity,initial_height)
    step_ratio = flight_time / time_step

    if not math.isfinite(step_ratio):
        raise ValueError("Requested trajectory is too large to sample.")

    number_of_steps = math.ceil(step_ratio)

    if number_of_steps > sys.maxsize - 1:
        raise ValueError("Requested trajectory is too large to sample.")

    points = []
    for step in range(number_of_steps + 1):
        time = min(step * time_step, flight_time)
        x, y = position_at_time(initial_speed,launch_angle_deg,time,gravity,initial_height)
        points.append((x, y))

    return points

