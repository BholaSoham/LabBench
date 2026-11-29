
"""Simulation adapter for two-beam optical coherence."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.laboratories.waves.optics.coherence import OpticalCoherence


@dataclass(frozen=True, slots=True)
class OpticalCoherenceConfig:
    """Configuration for a two-beam optical coherence experiment."""

    intensity_1: float
    intensity_2: float
    degree_of_coherence: float
    phase_difference: float = 0.0

    def __post_init__(self) -> None:
        """Validate configuration through the scientific model."""
        OpticalCoherence(
            intensity_1=self.intensity_1,
            intensity_2=self.intensity_2,
            degree_of_coherence=self.degree_of_coherence,
            phase_difference=self.phase_difference,
        )


class OpticalCoherenceSimulation:
    """Adapt optical coherence calculations to the LabBench engine."""

    def __init__(self, config: OpticalCoherenceConfig):
        if not isinstance(config, OpticalCoherenceConfig):
            raise TypeError("config must be an OpticalCoherenceConfig.")

        self._config = config

    @property
    def name(self) -> str:
        return "Optical Coherence"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config

        return MappingProxyType({
            "intensity_1": config.intensity_1,
            "intensity_2": config.intensity_2,
            "degree_of_coherence": config.degree_of_coherence,
            "phase_difference": config.phase_difference,
        })

    def execute(self) -> Mapping[str, object]:
        config = self._config

        model = OpticalCoherence(
            intensity_1=config.intensity_1,
            intensity_2=config.intensity_2,
            degree_of_coherence=config.degree_of_coherence,
            phase_difference=config.phase_difference,
        )

        return MappingProxyType({
            "coherence_state": model.coherence_state,
            "resultant_intensity": model.resultant_intensity,
            "maximum_intensity": model.maximum_intensity,
            "minimum_intensity": model.minimum_intensity,
            "fringe_visibility": model.fringe_visibility,
            "relative_intensity": model.relative_intensity,
        })
