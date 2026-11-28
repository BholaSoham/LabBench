"""Superposition of one-dimensional harmonic transverse waves."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from labbench.core.validation import validate_finite
from labbench.laboratories.waves.one_dimensional import harmonic

@dataclass(frozen=True, slots=True)
class HarmonicWaveComponent:
    """Configuration for an individual harmonic travelling wave."""

    amplitude: float
    wavelength: float
    frequency: float
    phase: float = 0.0
    direction: int = 1

    def __post_init__(self) -> None:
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
        validate_finite("Initial phase", self.phase)

        if isinstance(self.direction, bool) or not isinstance(
            self.direction, int
        ):
            raise ValueError("Direction must be an integer: +1 or -1.")

        if self.direction not in (-1, 1):
            raise ValueError("Direction must be either +1 or -1.")


def superposed_displacement(waves: Sequence[HarmonicWaveComponent], position: float, time: float) -> float:
    """
    Calculate resultant displacement from multiple harmonic waves.

    The waves are assumed to propagate through a linear medium.
    """

    if isinstance(waves, (str, bytes)) or not isinstance(waves, Sequence):
        raise TypeError(
            "Waves must be a sequence of harmonic wave components."
        )

    if not waves:
        raise ValueError("At least one wave component is required.")

    if any(not isinstance(wave, HarmonicWaveComponent) for wave in waves):
        raise TypeError(
            "Every component must be a HarmonicWaveComponent."
        )

    position = validate_finite("Position", position)
    time = validate_finite("Time", time, minimum=0)

    contributions = [
        harmonic.transverse_displacement(
            amplitude=wave.amplitude,
            wavelength=wave.wavelength,
            frequency=wave.frequency,
            position=position,
            time=time,
            phase=wave.phase,
            direction=wave.direction,
        )
        for wave in waves
    ]

    try:
        result = math.fsum(contributions)
    except OverflowError as exc:
        raise ValueError(
            "Resultant displacement exceeds the supported numerical range."
        ) from exc

    if not math.isfinite(result):
        raise ValueError(
            "Resultant displacement exceeds the supported numerical range."
        )

    return result
