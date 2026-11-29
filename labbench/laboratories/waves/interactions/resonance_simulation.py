
"""Simulation adapter for damped driven oscillator resonance."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.laboratories.waves.interactions.resonance import DrivenOscillator


@dataclass(frozen=True, slots=True)
class DrivenOscillatorConfig:
    """Configuration for a driven damped oscillator experiment."""

    mass: float
    spring_constant: float
    damping_coefficient: float
    driving_force_amplitude: float
    driving_angular_frequency: float

    def __post_init__(self) -> None:
        DrivenOscillator(
            mass=self.mass,
            spring_constant=self.spring_constant,
            damping_coefficient=self.damping_coefficient,
            driving_force_amplitude=self.driving_force_amplitude,
            driving_angular_frequency=self.driving_angular_frequency,
        )


class DrivenOscillatorSimulation:
    """Adapt driven oscillator calculations to the LabBench engine."""

    def __init__(self, config: DrivenOscillatorConfig):
        if not isinstance(config, DrivenOscillatorConfig):
            raise TypeError("config must be a DrivenOscillatorConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Driven Oscillator Resonance"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "mass": config.mass,
            "spring_constant": config.spring_constant,
            "damping_coefficient": config.damping_coefficient,
            "driving_force_amplitude": config.driving_force_amplitude,
            "driving_angular_frequency": config.driving_angular_frequency,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config
        model = DrivenOscillator(
            mass=config.mass,
            spring_constant=config.spring_constant,
            damping_coefficient=config.damping_coefficient,
            driving_force_amplitude=config.driving_force_amplitude,
            driving_angular_frequency=config.driving_angular_frequency,
        )

        return MappingProxyType({
            "natural_angular_frequency": model.natural_angular_frequency,
            "damping_ratio": model.damping_ratio,
            "damping_regime": model.damping_regime,
            "damped_natural_angular_frequency":
                model.damped_natural_angular_frequency,
            "response_amplitude": model.response_amplitude,
            "phase_lag": model.phase_lag,
            "displacement_resonance_frequency":
                model.displacement_resonance_frequency,
            "static_displacement": model.static_displacement,
        })
