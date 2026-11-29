
"""Simulation adapter for the wave dispersion relation."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.laboratories.waves.interactions.dispersion import WaveDispersion


@dataclass(frozen=True, slots=True)
class WaveDispersionConfig:
    """Configuration for a linear-plus-cubic dispersion experiment."""

    wavenumber: float
    linear_speed: float
    cubic_coefficient: float

    def __post_init__(self) -> None:
        WaveDispersion(
            wavenumber=self.wavenumber,
            linear_speed=self.linear_speed,
            cubic_coefficient=self.cubic_coefficient,
        )


class WaveDispersionSimulation:
    """Adapt wave dispersion calculations to the LabBench engine."""

    def __init__(self, config: WaveDispersionConfig):
        if not isinstance(config, WaveDispersionConfig):
            raise TypeError("config must be a WaveDispersionConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Wave Dispersion"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "wavenumber": config.wavenumber,
            "linear_speed": config.linear_speed,
            "cubic_coefficient": config.cubic_coefficient,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config
        model = WaveDispersion(
            wavenumber=config.wavenumber,
            linear_speed=config.linear_speed,
            cubic_coefficient=config.cubic_coefficient,
        )

        return MappingProxyType({
            "angular_frequency": model.angular_frequency,
            "frequency": model.frequency,
            "wavelength": model.wavelength,
            "phase_velocity": model.phase_velocity,
            "group_velocity": model.group_velocity,
            "is_normal_dispersion": model.is_normal_dispersion,
            "is_anomalous_dispersion": model.is_anomalous_dispersion,
        })
