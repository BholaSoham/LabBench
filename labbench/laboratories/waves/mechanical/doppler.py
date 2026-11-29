
"""Classical Doppler effect for sound in a stationary medium."""

from labbench.core.validation import validate_finite


def _positive(name: str, value: float) -> float:
    return validate_finite(
        name, value, minimum=0, strictly_greater=True
    )


def _finite_result(name: str, value: float) -> float:
    import math

    if not math.isfinite(value):
        raise ValueError(f"{name} exceeds the supported numerical range.")
    return value


def _validate_velocity(name: str, velocity: float, sound_speed: float) -> float:
    velocity = validate_finite(name, velocity)

    if abs(velocity) >= sound_speed:
        raise ValueError(
            f"{name} magnitude must be less than the speed of sound."
        )

    return velocity


def doppler_ratio(
    sound_speed: float,
    source_velocity: float = 0.0,
    observer_velocity: float = 0.0,
) -> float:
    """Calculate the observed-to-emitted frequency ratio.

    Positive source velocity: source moves towards observer.
    Positive observer velocity: observer moves towards source.
    """
    sound_speed = _positive("Speed of sound", sound_speed)
    source_velocity = _validate_velocity(
        "Source velocity", source_velocity, sound_speed
    )
    observer_velocity = _validate_velocity(
        "Observer velocity", observer_velocity, sound_speed
    )

    numerator = sound_speed + observer_velocity
    denominator = sound_speed - source_velocity

    return _finite_result(
        "Doppler ratio", numerator / denominator
    )


def observed_frequency(
    source_frequency: float,
    sound_speed: float,
    source_velocity: float = 0.0,
    observer_velocity: float = 0.0,
) -> float:
    """Calculate observed frequency (Hz)."""
    source_frequency = _positive("Source frequency", source_frequency)

    ratio = doppler_ratio(
        sound_speed, source_velocity, observer_velocity
    )

    return _finite_result(
        "Observed frequency", source_frequency * ratio
    )


def frequency_shift(
    source_frequency: float,
    sound_speed: float,
    source_velocity: float = 0.0,
    observer_velocity: float = 0.0,
) -> float:
    """Calculate observed minus emitted frequency (Hz)."""
    source_frequency = _positive("Source frequency", source_frequency)

    observed = observed_frequency(
        source_frequency,
        sound_speed,
        source_velocity,
        observer_velocity,
    )

    return _finite_result(
        "Frequency shift", observed - source_frequency
    )


def emitted_wavelength(
    source_frequency: float,
    sound_speed: float,
) -> float:
    """Calculate wavelength emitted by a stationary source (m)."""
    source_frequency = _positive("Source frequency", source_frequency)
    sound_speed = _positive("Speed of sound", sound_speed)

    return _finite_result(
        "Emitted wavelength", sound_speed / source_frequency
    )


def wavelength_towards_observer(
    source_frequency: float,
    sound_speed: float,
    source_velocity: float = 0.0,
) -> float:
    """Calculate wavelength in front of the source towards the observer (m).

    The observer is located in the source's forward direction.
    Positive source velocity means motion towards the observer.
    """
    source_frequency = _positive("Source frequency", source_frequency)
    sound_speed = _positive("Speed of sound", sound_speed)
    source_velocity = _validate_velocity(
        "Source velocity", source_velocity, sound_speed
    )

    return _finite_result(
        "Wavelength towards observer",
        (sound_speed - source_velocity) / source_frequency,
    )


def source_mach_number(
    source_velocity: float,
    sound_speed: float,
) -> float:
    """Calculate signed source Mach number."""
    sound_speed = _positive("Speed of sound", sound_speed)
    source_velocity = _validate_velocity(
        "Source velocity", source_velocity, sound_speed
    )

    return _finite_result(
        "Source Mach number", source_velocity / sound_speed
    )


def observer_mach_number(
    observer_velocity: float,
    sound_speed: float,
) -> float:
    """Calculate signed observer Mach number."""
    sound_speed = _positive("Speed of sound", sound_speed)
    observer_velocity = _validate_velocity(
        "Observer velocity", observer_velocity, sound_speed
    )

    return _finite_result(
        "Observer Mach number", observer_velocity / sound_speed
    )
