
"""Simulation adapter for the classical Doppler effect."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from labbench.core.validation import validate_finite
from labbench.laboratories.waves.mechanical import doppler


@dataclass(frozen=True, slots=True)
class DopplerConfig:
    """Configuration for a classical sound Doppler experiment.

    Positive source velocity means towards the observer.
    Positive observer velocity means towards the source.
    """

    source_frequency: float
    sound_speed: float
    source_velocity: float = 0.0
    observer_velocity: float = 0.0

    def __post_init__(self) -> None:
        validate_finite(
            "Source frequency",
            self.source_frequency,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Speed of sound",
            self.sound_speed,
            minimum=0,
            strictly_greater=True,
        )
        
        source_velocity = validate_finite(
            "Source velocity", self.source_velocity
        )
        observer_velocity = validate_finite(
            "Observer velocity", self.observer_velocity
        )

        if abs(self.source_velocity) >= self.sound_speed:
            raise ValueError(
                "Source velocity magnitude must be less than "
                "the speed of sound."
            )

        if abs(self.observer_velocity) >= self.sound_speed:
            raise ValueError(
                "Observer velocity magnitude must be less than "
                "the speed of sound."
            )

        validate_finite("Source velocity", self.source_velocity)
        validate_finite("Observer velocity", self.observer_velocity)


class DopplerSimulation:
    """Adapt a Doppler experiment to the LabBench simulation interface."""

    def __init__(self, config: DopplerConfig):
        if not isinstance(config, DopplerConfig):
            raise TypeError("config must be a DopplerConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Classical Doppler Effect"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "source_frequency": config.source_frequency,
            "sound_speed": config.sound_speed,
            "source_velocity": config.source_velocity,
            "observer_velocity": config.observer_velocity,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config

        ratio = doppler.doppler_ratio(
            config.sound_speed,
            config.source_velocity,
            config.observer_velocity,
        )

        observed = doppler.observed_frequency(
            config.source_frequency,
            config.sound_speed,
            config.source_velocity,
            config.observer_velocity,
        )

        return MappingProxyType({
            "source_frequency": config.source_frequency,
            "observed_frequency": observed,
            "frequency_shift": observed - config.source_frequency,
            "doppler_ratio": ratio,
            "emitted_wavelength": doppler.emitted_wavelength(
                config.source_frequency, config.sound_speed
            ),
            "wavelength_towards_observer": (
                doppler.wavelength_towards_observer(
                    config.source_frequency,
                    config.sound_speed,
                    config.source_velocity,
                )
            ),
            "source_mach_number": doppler.source_mach_number(
                config.source_velocity, config.sound_speed
            ),
            "observer_mach_number": doppler.observer_mach_number(
                config.observer_velocity, config.sound_speed
            ),
        })
