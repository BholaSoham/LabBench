
"""Simulation adapter for plane harmonic acoustic pressure waves."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.core.validation import validate_finite
from labbench.laboratories.waves.mechanical import acoustic_pressure


@dataclass(frozen=True, slots=True)
class AcousticPressureConfig:
    """Configuration for a plane harmonic acoustic wave in a fluid."""

    pressure_amplitude: float
    density: float
    bulk_modulus: float
    frequency: float
    position: float = 0.0
    time: float = 0.0
    phase: float = 0.0
    direction: int = 1

    def __post_init__(self) -> None:
        validate_finite(
            "Pressure amplitude", self.pressure_amplitude, minimum=0
        )
        validate_finite(
            "Density", self.density, minimum=0, strictly_greater=True
        )
        validate_finite(
            "Bulk modulus",
            self.bulk_modulus,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Frequency", self.frequency, minimum=0, strictly_greater=True
        )
        validate_finite("Position", self.position)
        validate_finite("Time", self.time, minimum=0)
        validate_finite("Initial phase", self.phase)

        if isinstance(self.direction, bool) or not isinstance(
            self.direction, int
        ):
            raise ValueError("Direction must be an integer: +1 or -1.")
        if self.direction not in (-1, 1):
            raise ValueError("Direction must be either +1 or -1.")


class AcousticPressureSimulation:
    """Adapt an acoustic pressure experiment to the LabBench interface."""

    def __init__(self, config: AcousticPressureConfig):
        if not isinstance(config, AcousticPressureConfig):
            raise TypeError("config must be an AcousticPressureConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Plane Harmonic Acoustic Pressure Wave"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "pressure_amplitude": config.pressure_amplitude,
            "density": config.density,
            "bulk_modulus": config.bulk_modulus,
            "frequency": config.frequency,
            "position": config.position,
            "time": config.time,
            "phase": config.phase,
            "direction": config.direction,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config
        args = (
            config.pressure_amplitude,
            config.density,
            config.bulk_modulus,
            config.frequency,
            config.position,
            config.time,
            config.phase,
            config.direction,
        )

        speed = acoustic_pressure.sound_speed(
            config.density, config.bulk_modulus
        )
        wave_length = acoustic_pressure.wavelength(
            config.density, config.bulk_modulus, config.frequency
        )

        return MappingProxyType({
            "sound_speed": speed,
            "wavelength": wave_length,
            "wave_number": acoustic_pressure.wave_number(wave_length),
            "angular_frequency": acoustic_pressure.angular_frequency(
                config.frequency
            ),
            "acoustic_impedance": acoustic_pressure.acoustic_impedance(
                config.density, config.bulk_modulus
            ),
            "pressure_variation": acoustic_pressure.pressure_variation(
                *args
            ),
            "particle_displacement": acoustic_pressure.particle_displacement(
                *args
            ),
            "particle_velocity": acoustic_pressure.particle_velocity(
                *args
            ),
            "particle_acceleration": acoustic_pressure.particle_acceleration(
                *args
            ),
            "instantaneous_intensity": (
                acoustic_pressure.instantaneous_intensity(*args)
            ),
            "average_intensity": acoustic_pressure.average_intensity(
                config.pressure_amplitude,
                config.density,
                config.bulk_modulus,
            ),
        })
