
"""Simulation adapter for sound properties and ideal propagation."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.core.validation import validate_finite
from labbench.laboratories.waves.mechanical import sound


@dataclass(frozen=True, slots=True)
class SoundConfig:
    """Configuration for a sound wave in an ideal fluid."""

    density: float
    bulk_modulus: float
    frequency: float
    pressure_amplitude: float
    radiating_area: float
    distance: float
    reference_pressure: float = sound.REFERENCE_PRESSURE_AIR
    reference_intensity: float = 1e-12

    def __post_init__(self) -> None:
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
        validate_finite(
            "Pressure amplitude", self.pressure_amplitude, minimum=0
        )
        validate_finite("Radiating area", self.radiating_area, minimum=0)
        validate_finite(
            "Distance", self.distance, minimum=0, strictly_greater=True
        )
        validate_finite(
            "Reference pressure",
            self.reference_pressure,
            minimum=0,
            strictly_greater=True,
        )
        validate_finite(
            "Reference intensity",
            self.reference_intensity,
            minimum=0,
            strictly_greater=True,
        )


class SoundSimulation:
    """Adapt sound calculations to the LabBench simulation interface."""

    def __init__(self, config: SoundConfig):
        if not isinstance(config, SoundConfig):
            raise TypeError("config must be a SoundConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Sound Properties and Propagation"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "density": config.density,
            "bulk_modulus": config.bulk_modulus,
            "frequency": config.frequency,
            "pressure_amplitude": config.pressure_amplitude,
            "radiating_area": config.radiating_area,
            "distance": config.distance,
            "reference_pressure": config.reference_pressure,
            "reference_intensity": config.reference_intensity,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config

        speed = sound.sound_speed(config.density, config.bulk_modulus)
        wave_length = sound.wavelength(
            config.density, config.bulk_modulus, config.frequency
        )
        impedance = sound.acoustic_impedance(
            config.density, config.bulk_modulus
        )
        rms = sound.rms_pressure(config.pressure_amplitude)
        intensity = sound.average_intensity(
            config.pressure_amplitude,
            config.density,
            config.bulk_modulus,
        )
        power = sound.acoustic_power(intensity, config.radiating_area)
        propagated_intensity = sound.spherical_intensity(
            power, config.distance
        )
        propagated_pressure = sound.spherical_pressure_amplitude(
            power,
            config.distance,
            config.density,
            config.bulk_modulus,
        )
        propagated_rms = sound.rms_pressure(propagated_pressure)

        return MappingProxyType({
            "sound_speed": speed,
            "period": sound.period(config.frequency),
            "wavelength": wave_length,
            "wave_number": sound.wave_number(wave_length),
            "angular_frequency": sound.angular_frequency(
                config.frequency
            ),
            "acoustic_impedance": impedance,
            "rms_pressure": rms,
            "particle_velocity_amplitude": (
                sound.particle_velocity_amplitude(
                    config.pressure_amplitude,
                    config.density,
                    config.bulk_modulus,
                )
            ),
            "particle_displacement_amplitude": (
                sound.particle_displacement_amplitude(
                    config.pressure_amplitude,
                    config.density,
                    config.bulk_modulus,
                    config.frequency,
                )
            ),
            "average_intensity": intensity,
            "acoustic_power": power,
            "intensity_level": (
                sound.intensity_level(
                    intensity, config.reference_intensity
                )
                if intensity > 0 else None
            ),

            "sound_pressure_level": (
                sound.sound_pressure_level(
                    rms, config.reference_pressure
                )
                if rms > 0 else None
            ),
            "propagated_intensity": propagated_intensity,
            "propagated_pressure_amplitude": propagated_pressure,
            "propagated_sound_pressure_level": (
                sound.sound_pressure_level(
                    propagated_rms, config.reference_pressure
                )
                if propagated_rms > 0 else None
            ),
        })
