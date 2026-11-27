"""Simulation adapter for one-dimensional harmonic string waves."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from labbench.core.validation import validate_finite
from labbench.laboratories.waves.one_dimensional import harmonic

@dataclass(frozen=True, slots=True)
class HarmonicWaveConfig:
    """Configuration for an ideal harmonic travelling string wave."""
    amplitude: float
    wavelength: float
    frequency: float
    position: float = 0.0
    time: float = 0.0
    phase: float = 0.0
    direction: int = 1

    def __post_init__(self) -> None:
        """Validate the experiment configuration."""
        validate_finite("Amplitude", self.amplitude, minimum=0)

        validate_finite(
            "Wavelength",
            self.wavelength,
            minimum=0,
            strictly_greater=True,
        )

        validate_finite(
            "Frequency",
            self.frequency,
            minimum=0,
            strictly_greater=True,
        )

        validate_finite("Position", self.position)
        validate_finite("Time", self.time, minimum=0)
        validate_finite("Initial phase", self.phase)

        if isinstance(self.direction, bool) or not isinstance(self.direction, int):
            raise ValueError("Direction must be an integer: +1 or -1.")
        if self.direction not in (-1, 1):
            raise ValueError("Direction must be either +1 or -1.")

class HarmonicWaveSimulation:
    """Adapt a harmonic string wave to the LabBench simulation interface."""
    def __init__(self, config: HarmonicWaveConfig):
        if not isinstance(config, HarmonicWaveConfig):
            raise TypeError("config must be a HarmonicWaveConfig.")

        self._config = config
    
    @property
    def name(self) -> str:
        return "One-Dimensional Harmonic Wave"
    
    @property
    def inputs(self) -> Mapping[str,object]:
        return MappingProxyType({
            "amplitude": self._config.amplitude,
            "wavelength": self._config.wavelength,
            "frequency": self._config.frequency,
            "position": self._config.position,
            "time": self._config.time,
            "phase": self._config.phase,
            "direction": self._config.direction,
        })
    
    def execute(self) -> Mapping[str, object]:
        """Calculate the wave state at the configured position and time."""

        config = self._config

        return MappingProxyType({
            "wave_number": harmonic.wave_number(config.wavelength),
            "angular_frequency": harmonic.angular_frequency(
                config.frequency
            ),
            "phase_velocity": harmonic.phase_velocity(
                config.frequency,
                config.wavelength,
            ),
            "transverse_displacement": harmonic.transverse_displacement(
                amplitude=config.amplitude,
                wavelength=config.wavelength,
                frequency=config.frequency,
                position=config.position,
                time=config.time,
                phase=config.phase,
                direction=config.direction,
            ),
        })
