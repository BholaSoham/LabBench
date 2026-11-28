
"""Scientific model for one-dimensional standing waves."""

import math
from dataclasses import dataclass
from labbench.core.validation import validate_finite


@dataclass(frozen=True, slots=True)
class StandingWave:
    """Standing wave on a string fixed at both ends."""

    length: float
    wave_speed: float
    amplitude: float
    mode: int

    def __post_init__(self) -> None:
        length = validate_finite("Length", self.length, minimum=0, strictly_greater=True)
        wave_speed = validate_finite("Wave speed", self.wave_speed, minimum=0, strictly_greater=True)
        amplitude = validate_finite("Amplitude", self.amplitude, minimum=0)

        if isinstance(self.mode, bool) or not isinstance(self.mode, int):
            raise ValueError("Mode must be a positive integer.")

        if self.mode < 1:
            raise ValueError("Mode must be a positive integer.")

        object.__setattr__(self, "length", length)
        object.__setattr__(self, "wave_speed", wave_speed)
        object.__setattr__(self, "amplitude", amplitude)

    @property
    def wavelength(self) -> float:
        """Return the wavelength of the selected standing-wave mode."""
        return 2.0 * self.length / self.mode

    @property
    def frequency(self) -> float:
        """Return the resonant frequency of the selected mode."""
        return self.wave_speed / self.wavelength

    @property
    def angular_frequency(self) -> float:
        """Return the angular frequency."""
        return 2.0 * math.pi * self.frequency

    @property
    def wave_number(self) -> float:
        """Return the wave number."""
        return 2.0 * math.pi / self.wavelength

    def displacement(self, position: float, time: float) -> float:
        """Calculate displacement at a position and time."""
        position = validate_finite(
            "Position", position, minimum=0
        )
        time = validate_finite("Time", time, minimum=0)

        if position > self.length:
            raise ValueError("Position cannot exceed string length.")

        result = (
            self.amplitude
            * math.sin(self.wave_number * position)
            * math.cos(self.angular_frequency * time)
        )

        if not math.isfinite(result):
            raise ValueError("Computed displacement is not finite.")

        return result

    def node_positions(self) -> tuple[float, ...]:
        """Return the positions of all nodes, including fixed endpoints."""
        return tuple(
            index * self.length / self.mode
            for index in range(self.mode + 1)
        )

    def antinode_positions(self) -> tuple[float, ...]:
        """Return the positions of all antinodes."""
        return tuple(
            (2 * index + 1) * self.length / (2 * self.mode)
            for index in range(self.mode)
        )

    def maximum_amplitude_at(self, position: float) -> float:
        """Return the maximum displacement magnitude at a position."""
        position = validate_finite(
            "Position", position, minimum=0
        )

        if position > self.length:
            raise ValueError("Position cannot exceed string length.")

        result = abs(
            self.amplitude * math.sin(self.wave_number * position)
        )

        if not math.isfinite(result):
            raise ValueError("Computed amplitude is not finite.")

        return result
