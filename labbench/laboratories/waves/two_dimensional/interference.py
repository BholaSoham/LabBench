"""Coherent interference of multiple two-dimensional harmonic wave sources."""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from labbench.core.validation import validate_finite
from labbench.laboratories.waves.two_dimensional import harmonic_fields


@dataclass(frozen=True, slots=True)
class WaveSource:
    """A plane or circular harmonic wave source."""

    wave_type: str
    amplitude: float
    wavelength: float
    frequency: float
    phase: float = 0.0
    propagation_angle: float = 0.0
    direction: int = 1
    source_x: float = 0.0
    source_y: float = 0.0
    reference_radius: float = 1.0

    def __post_init__(self) -> None:
        if self.wave_type not in ("plane", "circular"):
            raise ValueError("Wave type must be 'plane' or 'circular'.")

        validate_finite("Amplitude", self.amplitude, minimum=0)
        validate_finite(
            "Wavelength", self.wavelength,
            minimum=0, strictly_greater=True
        )
        validate_finite(
            "Frequency", self.frequency,
            minimum=0, strictly_greater=True
        )
        validate_finite("Initial phase", self.phase)
        validate_finite("Propagation angle", self.propagation_angle)
        validate_finite("Source X position", self.source_x)
        validate_finite("Source Y position", self.source_y)
        validate_finite(
            "Reference radius", self.reference_radius,
            minimum=0, strictly_greater=True
        )

        if isinstance(self.direction, bool) or not isinstance(
            self.direction, int
        ):
            raise ValueError("Direction must be an integer: +1 or -1.")
        if self.direction not in (-1, 1):
            raise ValueError("Direction must be either +1 or -1.")


@dataclass(frozen=True, slots=True)
class SourceContribution:
    """Calculated contribution from one source at an observation point."""

    phase: float
    amplitude: float
    displacement: float


@dataclass(frozen=True, slots=True)
class InterferenceResult:
    """Result of coherent interference at one observation point."""

    contributions: tuple[SourceContribution, ...]
    resultant_displacement: float
    resultant_amplitude: float
    relative_intensity: float
    maximum_constructive_amplitude: float
    interference_type: str


def _validate_sources(
    sources: Sequence[WaveSource],
) -> tuple[WaveSource, ...]:
    """Validate source collection and coherent-wave requirements."""
    if isinstance(sources, (str, bytes)) or not isinstance(
        sources, Sequence
    ):
        raise TypeError("Sources must be a sequence of WaveSource objects.")

    sources = tuple(sources)

    if len(sources) < 2:
        raise ValueError("At least two wave sources are required.")

    if any(not isinstance(source, WaveSource) for source in sources):
        raise TypeError("Every source must be a WaveSource.")

    reference = sources[0]

    for source in sources[1:]:
        if source.frequency != reference.frequency:
            raise ValueError(
                "Coherent sources must have the same frequency."
            )
        if source.wavelength != reference.wavelength:
            raise ValueError(
                "Coherent sources must have the same wavelength."
            )

    return sources


def source_contribution(
    source: WaveSource,
    x: float,
    y: float,
    time: float,
) -> SourceContribution:
    """Calculate one source's phase, local amplitude and displacement."""
    if not isinstance(source, WaveSource):
        raise TypeError("source must be a WaveSource.")

    x = validate_finite("X position", x)
    y = validate_finite("Y position", y)
    time = validate_finite("Time", time, minimum=0)

    if source.wave_type == "plane":
        phase = harmonic_fields.plane_wave_phase(
            wavelength=source.wavelength,
            frequency=source.frequency,
            x=x,
            y=y,
            time=time,
            propagation_angle=source.propagation_angle,
            phase=source.phase,
            direction=source.direction,
        )
        local_amplitude = source.amplitude

    else:
        radius = math.hypot(x - source.source_x, y - source.source_y)
        if radius == 0.0:
            raise ValueError(
                "Observation point cannot coincide with a circular source."
            )

        phase = harmonic_fields.circular_wave_phase(
            wavelength=source.wavelength,
            frequency=source.frequency,
            x=x,
            y=y,
            time=time,
            source_x=source.source_x,
            source_y=source.source_y,
            phase=source.phase,
            direction=source.direction,
        )

        local_amplitude = source.amplitude * math.sqrt(
            source.reference_radius / radius
        )

    displacement = local_amplitude * math.sin(phase)

    if not math.isfinite(local_amplitude):
        raise ValueError("Local source amplitude exceeds numerical range.")
    if not math.isfinite(displacement):
        raise ValueError("Source displacement exceeds numerical range.")

    return SourceContribution(
        phase=phase,
        amplitude=local_amplitude,
        displacement=displacement,
    )


def interference_at_point(
    sources: Sequence[WaveSource],
    x: float,
    y: float,
    time: float,
) -> InterferenceResult:
    """
    Calculate coherent interference at an observation point.

    Instantaneous displacement is the algebraic sum of source
    displacements. Resultant amplitude is obtained by phasor addition.

    Relative intensity is proportional to resultant amplitude squared.
    It is not an absolute intensity in W/m².
    """
    sources = _validate_sources(sources)

    x = validate_finite("X position", x)
    y = validate_finite("Y position", y)
    time = validate_finite("Time", time, minimum=0)

    contributions = tuple(
        source_contribution(source, x, y, time)
        for source in sources
    )

    resultant_displacement = math.fsum(
        contribution.displacement for contribution in contributions
    )

    real_phasor = math.fsum(
        contribution.amplitude * math.cos(contribution.phase)
        for contribution in contributions
    )
    imaginary_phasor = math.fsum(
        contribution.amplitude * math.sin(contribution.phase)
        for contribution in contributions
    )

    resultant_amplitude = math.hypot(real_phasor, imaginary_phasor)
    relative_intensity = resultant_amplitude * resultant_amplitude

    maximum_amplitude = math.fsum(
        contribution.amplitude for contribution in contributions
    )
    minimum_amplitude = max(
        0.0,
        2.0 * max(
            contribution.amplitude for contribution in contributions
        ) - maximum_amplitude,
    )

    tolerance = 1e-10 * max(1.0, maximum_amplitude)

    if abs(resultant_amplitude - maximum_amplitude) <= tolerance:
        interference_type = "constructive"
    elif resultant_amplitude <= minimum_amplitude + tolerance:
        interference_type = "destructive"
    else:
        interference_type = "partial"

    values = (
        resultant_displacement,
        resultant_amplitude,
        relative_intensity,
        maximum_amplitude,
    )
    if not all(math.isfinite(value) for value in values):
        raise ValueError("Interference result exceeds numerical range.")

    return InterferenceResult(
        contributions=contributions,
        resultant_displacement=resultant_displacement,
        resultant_amplitude=resultant_amplitude,
        relative_intensity=relative_intensity,
        maximum_constructive_amplitude=maximum_amplitude,
        interference_type=interference_type,
    )