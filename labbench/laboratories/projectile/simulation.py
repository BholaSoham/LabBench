
"""Projectile motion simulation adapter."""
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from labbench.core.constants.conventional import STANDARD_GRAVITY
from labbench.core.validation import validate_finite
from labbench.laboratories.projectile import model


@dataclass(frozen=True, slots=True)
class ProjectileConfig:
    """Configuration for a projectile motion experiment."""
    initial_speed: float
    launch_angle_deg: float
    gravity: float = STANDARD_GRAVITY
    initial_height: float = 0.0
    time_step: float = 0.05

    def __post_init__(self) -> None:
        """Validate all projectile configuration parameters."""
        validate_finite(
            "Initial speed",
            self.initial_speed,
            minimum=0,
        )
        validate_finite(
            "Launch angle",
            self.launch_angle_deg,
        )
        validate_finite(
            "Gravity",
            self.gravity,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Initial height",
            self.initial_height,
            minimum=0,
        )
        validate_finite(
            "Time step",
            self.time_step,
            minimum=0,
            strictly_greater=True,
        )


class ProjectileSimulation:
    """Adapt the projectile model to the LabBench simulation interface."""

    def __init__(self, config: ProjectileConfig) -> None:
        if not isinstance(config, ProjectileConfig):
            raise TypeError("config must be a ProjectileConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Projectile Motion"

    @property
    def inputs(self) -> Mapping[str, object]:
        return MappingProxyType({
            "initial_speed": self._config.initial_speed,
            "launch_angle_deg": self._config.launch_angle_deg,
            "gravity": self._config.gravity,
            "initial_height": self._config.initial_height,
            "time_step": self._config.time_step,
        })

    def execute(self) -> Mapping[str, object]:
        """Execute the projectile motion calculations."""
        config = self._config
        horizontal_velocity, vertical_velocity = (
            model.velocity_components(
                config.initial_speed,
                config.launch_angle_deg,
            )
        )
        flight_time = model.total_flight_time(
            config.initial_speed,
            config.launch_angle_deg,
            config.gravity,
            config.initial_height,
        )
        final_velocity = model.velocity_at_time(
            config.initial_speed,
            config.launch_angle_deg,
            flight_time,
            config.gravity,
        )
        trajectory = model.trajectory_points(
            config.initial_speed,
            config.launch_angle_deg,
            config.gravity,
            config.initial_height,
            config.time_step,
        )
        return MappingProxyType({
            "initial_velocity": (
                horizontal_velocity,
                vertical_velocity,
            ),
            "final_velocity": final_velocity,
            "initial_speed": config.initial_speed,
            "final_speed": model.speed_at_time(
                config.initial_speed,
                config.launch_angle_deg,
                flight_time,
                config.gravity,
            ),
            "maximum_height": model.maximum_height(
                config.initial_speed,
                config.launch_angle_deg,
                config.gravity,
                config.initial_height,
            ),
            "time_to_max_height": model.time_to_max_height(
                config.initial_speed,
                config.launch_angle_deg,
                config.gravity,
            ),
            "flight_time": flight_time,
            "horizontal_range": model.horizontal_range(
                config.initial_speed,
                config.launch_angle_deg,
                config.gravity,
                config.initial_height,
            ),
            "trajectory": tuple(trajectory),
        })
