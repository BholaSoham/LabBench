"""Simulation adapter for coherent 2D multiple-source interference."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from labbench.core.validation import validate_finite
from labbench.laboratories.waves.two_dimensional.interference import (
    WaveSource,
    interference_at_point,
)


@dataclass(frozen=True, slots=True)
class InterferenceConfig:
    """Configuration for a coherent multiple-source experiment."""

    sources: tuple[WaveSource, ...]
    x: float = 0.0
    y: float = 0.0
    time: float = 0.0

    def __post_init__(self) -> None:
        if isinstance(self.sources, (str, bytes)) or not isinstance(
            self.sources, (tuple, list)
        ):
            raise TypeError("Sources must be a tuple or list of WaveSource objects.")

        object.__setattr__(self, "sources", tuple(self.sources))

        if len(self.sources) < 2:
            raise ValueError("At least two wave sources are required.")

        if any(not isinstance(source, WaveSource) for source in self.sources):
            raise TypeError("Every source must be a WaveSource.")

        reference = self.sources[0]
        for source in self.sources[1:]:
            if source.frequency != reference.frequency:
                raise ValueError(
                    "Coherent sources must have the same frequency."
                )
            if source.wavelength != reference.wavelength:
                raise ValueError(
                    "Coherent sources must have the same wavelength."
                )

        validate_finite("X position", self.x)
        validate_finite("Y position", self.y)
        validate_finite("Time", self.time, minimum=0)

        for source in self.sources:
            if source.wave_type == "circular":
                if self.x == source.source_x and self.y == source.source_y:
                    raise ValueError(
                        "Observation point cannot coincide with a circular source."
                    )


class InterferenceSimulation:
    """Adapt coherent wave interference to the LabBench interface."""

    def __init__(self, config: InterferenceConfig) -> None:
        if not isinstance(config, InterferenceConfig):
            raise TypeError("config must be an InterferenceConfig.")
        self._config = config

    @property
    def name(self) -> str:
        return "Two-Dimensional Multiple-Source Interference"

    @property
    def inputs(self) -> Mapping[str, object]:
        config = self._config
        return MappingProxyType({
            "sources": config.sources,
            "source_count": len(config.sources),
            "x": config.x,
            "y": config.y,
            "time": config.time,
        })

    def execute(self) -> Mapping[str, object]:
        """Execute the configured interference calculation."""
        config = self._config

        result = interference_at_point(
            sources=config.sources,
            x=config.x,
            y=config.y,
            time=config.time,
        )

        return MappingProxyType({
            "source_count": len(result.contributions),
            "source_contributions": result.contributions,
            "individual_displacements": tuple(
                contribution.displacement
                for contribution in result.contributions
            ),
            "individual_phases": tuple(
                contribution.phase
                for contribution in result.contributions
            ),
            "individual_amplitudes": tuple(
                contribution.amplitude
                for contribution in result.contributions
            ),
            "resultant_displacement": result.resultant_displacement,
            "resultant_amplitude": result.resultant_amplitude,
            "relative_intensity": result.relative_intensity,
            "maximum_constructive_amplitude": (
                result.maximum_constructive_amplitude
            ),
            "interference_type": result.interference_type,
        })