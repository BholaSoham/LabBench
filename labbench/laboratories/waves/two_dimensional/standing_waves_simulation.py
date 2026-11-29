
"""Simulation adapter for rectangular membrane standing waves."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.core.validation import validate_finite
from labbench.laboratories.waves.two_dimensional import standing_waves


@dataclass(frozen=True, slots=True)
class StandingWaveConfig:
    """Configuration for one rectangular membrane normal mode."""

    tension: float
    surface_density: float
    length_x: float
    length_y: float
    mode_m: int
    mode_n: int
    amplitude: float
    x: float
    y: float
    time: float = 0.0
    phase: float = 0.0
    boundary_condition: str = "fixed"

    def __post_init__(self) -> None:
        """Validate the membrane experiment configuration."""
        validate_finite(
            "Membrane tension",
            self.tension,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Surface density",
            self.surface_density,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Membrane length x",
            self.length_x,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Membrane length y",
            self.length_y,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite("Amplitude", self.amplitude, minimum=0)
        validate_finite("X position", self.x)
        validate_finite("Y position", self.y)
        validate_finite("Time", self.time, minimum=0)
        validate_finite("Initial phase", self.phase)

        if isinstance(self.mode_m, bool) or not isinstance(
            self.mode_m, int
        ) or self.mode_m < 1:
            raise ValueError("Mode m must be a positive integer.")

        if isinstance(self.mode_n, bool) or not isinstance(
            self.mode_n, int
        ) or self.mode_n < 1:
            raise ValueError("Mode n must be a positive integer.")

        if self.boundary_condition != "fixed":
            raise ValueError(
                "Only fixed boundary conditions on all four edges "
                "are supported."
            )

        if not 0.0 <= self.x <= self.length_x:
            raise ValueError("X position must lie within the membrane.")

        if not 0.0 <= self.y <= self.length_y:
            raise ValueError("Y position must lie within the membrane.")


class StandingWaveSimulation:
    """Adapt a rectangular membrane mode to the LabBench interface."""

    def __init__(self, config: StandingWaveConfig) -> None:
        if not isinstance(config, StandingWaveConfig):
            raise TypeError("config must be a StandingWaveConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Two-Dimensional Standing Waves"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "tension": config.tension,
            "surface_density": config.surface_density,
            "length_x": config.length_x,
            "length_y": config.length_y,
            "mode_m": config.mode_m,
            "mode_n": config.mode_n,
            "amplitude": config.amplitude,
            "x": config.x,
            "y": config.y,
            "time": config.time,
            "phase": config.phase,
            "boundary_condition": config.boundary_condition,
        })

    def execute(self) -> Mapping[str, object]:
        """Calculate modal properties and displacement at the chosen point."""
        config = self._config

        speed = standing_waves.membrane_wave_speed(
            config.tension,
            config.surface_density,
        )
        kx, ky, total_k = standing_waves.modal_wave_numbers(
            config.length_x,
            config.length_y,
            config.mode_m,
            config.mode_n,
        )
        omega = standing_waves.natural_angular_frequency(
            config.tension,
            config.surface_density,
            config.length_x,
            config.length_y,
            config.mode_m,
            config.mode_n,
        )
        frequency = omega / (2.0 * 3.141592653589793)

        shape = standing_waves.mode_shape(
            config.length_x,
            config.length_y,
            config.mode_m,
            config.mode_n,
            config.x,
            config.y,
        )
        displacement = standing_waves.displacement(
            amplitude=config.amplitude,
            tension=config.tension,
            surface_density=config.surface_density,
            length_x=config.length_x,
            length_y=config.length_y,
            mode_m=config.mode_m,
            mode_n=config.mode_n,
            x=config.x,
            y=config.y,
            time=config.time,
            phase=config.phase,
        )
        x_nodes, y_nodes = standing_waves.nodal_lines(
            config.length_x,
            config.length_y,
            config.mode_m,
            config.mode_n,
        )
        antinodes = standing_waves.antinode_positions(
            config.length_x,
            config.length_y,
            config.mode_m,
            config.mode_n,
        )

        return MappingProxyType({
            "wave_speed": speed,
            "wave_number_x": kx,
            "wave_number_y": ky,
            "modal_wave_number": total_k,
            "angular_frequency": omega,
            "natural_frequency": frequency,
            "mode_shape": shape,
            "displacement": displacement,
            "nodal_lines_x": x_nodes,
            "nodal_lines_y": y_nodes,
            "antinodes": antinodes,
            "boundary_condition": config.boundary_condition,
        })
