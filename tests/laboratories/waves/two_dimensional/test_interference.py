"""Tests for coherent 2D multiple-source interference."""

import math

import pytest

from labbench.laboratories.waves.two_dimensional.interference import (
    WaveSource,
    SourceContribution,
    InterferenceResult,
    source_contribution,
    interference_at_point,
)


def make_source(**overrides):
    values = {
        "wave_type": "plane",
        "amplitude": 1.0,
        "wavelength": 2.0,
        "frequency": 1.0,
    }
    values.update(overrides)
    return WaveSource(**values)


def test_wave_source_is_immutable():
    source = make_source()
    with pytest.raises(AttributeError):
        source.amplitude = 5.0


@pytest.mark.parametrize("wave_type", ["linear", "spherical", "", None])
def test_source_rejects_invalid_wave_type(wave_type):
    with pytest.raises((ValueError, TypeError)):
        make_source(wave_type=wave_type)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("amplitude", -1.0),
        ("amplitude", math.nan),
        ("wavelength", 0.0),
        ("wavelength", -1.0),
        ("wavelength", math.inf),
        ("frequency", 0.0),
        ("frequency", -1.0),
        ("frequency", math.nan),
        ("phase", math.inf),
        ("propagation_angle", math.nan),
        ("source_x", math.inf),
        ("source_y", math.nan),
        ("reference_radius", 0.0),
        ("reference_radius", -1.0),
    ],
)
def test_source_rejects_invalid_values(field, value):
    with pytest.raises((ValueError, TypeError)):
        make_source(**{field: value})


@pytest.mark.parametrize("direction", [0, 2, -2, True, 1.0])
def test_source_rejects_invalid_direction(direction):
    with pytest.raises(ValueError):
        make_source(direction=direction)


def test_plane_source_contribution():
    source = make_source(
        amplitude=2.0,
        phase=math.pi / 2,
    )
    contribution = source_contribution(source, 0.0, 0.0, 0.0)

    assert isinstance(contribution, SourceContribution)
    assert contribution.amplitude == pytest.approx(2.0)
    assert contribution.phase == pytest.approx(math.pi / 2)
    assert contribution.displacement == pytest.approx(2.0)


def test_plane_source_propagation_angle():
    source = make_source(
        amplitude=1.0,
        phase=0.0,
        propagation_angle=math.pi / 2,
    )
    contribution = source_contribution(source, 0.5, 0.0, 0.0)

    assert contribution.phase == pytest.approx(0.0, abs=1e-12)


def test_circular_source_contribution():
    source = make_source(
        wave_type="circular",
        amplitude=2.0,
        phase=0.0,
        source_x=0.0,
        source_y=0.0,
    )
    contribution = source_contribution(source, 1.0, 0.0, 0.0)

    assert contribution.amplitude == pytest.approx(2.0)
    assert contribution.phase == pytest.approx(math.pi)
    assert contribution.displacement == pytest.approx(0.0, abs=1e-12)


def test_circular_source_spreading():
    source = make_source(
        wave_type="circular",
        amplitude=2.0,
        phase=0.0,
    )

    near = source_contribution(source, 1.0, 0.0, 0.0)
    far = source_contribution(source, 4.0, 0.0, 0.0)

    assert near.amplitude == pytest.approx(2.0)
    assert far.amplitude == pytest.approx(1.0)


def test_circular_source_rejects_source_position():
    source = make_source(wave_type="circular")

    with pytest.raises(ValueError):
        source_contribution(source, 0.0, 0.0, 0.0)


def test_interference_requires_sequence():
    with pytest.raises(TypeError):
        interference_at_point("sources", 0.0, 0.0, 0.0)


def test_interference_requires_at_least_two_sources():
    with pytest.raises(ValueError):
        interference_at_point([make_source()], 0.0, 0.0, 0.0)


def test_interference_rejects_invalid_source_type():
    with pytest.raises(TypeError):
        interference_at_point(
            [make_source(), object()],
            0.0,
            0.0,
            0.0,
        )


def test_interference_rejects_different_frequencies():
    sources = [
        make_source(frequency=1.0),
        make_source(frequency=2.0),
    ]

    with pytest.raises(ValueError):
        interference_at_point(sources, 0.0, 0.0, 0.0)


def test_interference_rejects_different_wavelengths():
    sources = [
        make_source(wavelength=2.0),
        make_source(wavelength=3.0),
    ]

    with pytest.raises(ValueError):
        interference_at_point(sources, 0.0, 0.0, 0.0)


def test_constructive_interference():
    sources = [
        make_source(amplitude=1.0, phase=math.pi / 2),
        make_source(amplitude=1.0, phase=math.pi / 2),
    ]

    result = interference_at_point(sources, 0.0, 0.0, 0.0)

    assert isinstance(result, InterferenceResult)
    assert result.resultant_displacement == pytest.approx(2.0)
    assert result.resultant_amplitude == pytest.approx(2.0)
    assert result.relative_intensity == pytest.approx(4.0)
    assert result.maximum_constructive_amplitude == pytest.approx(2.0)
    assert result.interference_type == "constructive"


def test_destructive_interference():
    sources = [
        make_source(amplitude=1.0, phase=math.pi / 2),
        make_source(amplitude=1.0, phase=-math.pi / 2),
    ]

    result = interference_at_point(sources, 0.0, 0.0, 0.0)

    assert result.resultant_displacement == pytest.approx(0.0)
    assert result.resultant_amplitude == pytest.approx(0.0, abs=1e-12)
    assert result.relative_intensity == pytest.approx(0.0, abs=1e-12)
    assert result.interference_type == "destructive"


def test_partial_interference():
    sources = [
        make_source(amplitude=1.0, phase=0.0),
        make_source(amplitude=1.0, phase=math.pi / 2),
    ]

    result = interference_at_point(sources, 0.0, 0.0, 0.0)

    assert result.resultant_displacement == pytest.approx(1.0)
    assert result.resultant_amplitude == pytest.approx(math.sqrt(2.0))
    assert result.relative_intensity == pytest.approx(2.0)
    assert result.interference_type == "partial"


def test_unequal_amplitude_destructive_limit():
    sources = [
        make_source(amplitude=3.0, phase=math.pi / 2),
        make_source(amplitude=1.0, phase=-math.pi / 2),
    ]

    result = interference_at_point(sources, 0.0, 0.0, 0.0)

    assert result.resultant_amplitude == pytest.approx(2.0)
    assert result.interference_type == "destructive"


def test_three_source_constructive_interference():
    sources = [
        make_source(amplitude=1.0, phase=math.pi / 2),
        make_source(amplitude=2.0, phase=math.pi / 2),
        make_source(amplitude=3.0, phase=math.pi / 2),
    ]

    result = interference_at_point(sources, 0.0, 0.0, 0.0)

    assert result.resultant_amplitude == pytest.approx(6.0)
    assert result.resultant_displacement == pytest.approx(6.0)
    assert result.relative_intensity == pytest.approx(36.0)
    assert result.interference_type == "constructive"


def test_mixed_plane_and_circular_sources():
    sources = [
        make_source(
            wave_type="plane",
            amplitude=1.0,
            phase=math.pi / 2,
        ),
        make_source(
            wave_type="circular",
            amplitude=1.0,
            source_x=1.0,
            source_y=0.0,
            phase=-math.pi / 2,
        ),
    ]

    result = interference_at_point(sources, 0.0, 0.0, 0.0)

    assert len(result.contributions) == 2
    assert result.resultant_amplitude == pytest.approx(2.0)
    assert result.interference_type == "constructive"


def test_source_contributions_are_preserved():
    sources = [
        make_source(amplitude=1.0, phase=math.pi / 2),
        make_source(amplitude=2.0, phase=math.pi / 2),
    ]

    result = interference_at_point(sources, 0.0, 0.0, 0.0)

    assert len(result.contributions) == 2
    assert result.contributions[0].amplitude == pytest.approx(1.0)
    assert result.contributions[1].amplitude == pytest.approx(2.0)


def test_interference_is_independent_of_source_order():
    sources = [
        make_source(amplitude=1.0, phase=0.2),
        make_source(amplitude=2.0, phase=0.8),
        make_source(amplitude=3.0, phase=1.3),
    ]

    forward = interference_at_point(sources, 0.0, 0.0, 0.0)
    reverse = interference_at_point(list(reversed(sources)), 0.0, 0.0, 0.0)

    assert forward.resultant_displacement == pytest.approx(
        reverse.resultant_displacement
    )
    assert forward.resultant_amplitude == pytest.approx(
        reverse.resultant_amplitude
    )
    assert forward.relative_intensity == pytest.approx(
        reverse.relative_intensity
    )


@pytest.mark.parametrize(
    ("x", "y", "time"),
    [
        (math.nan, 0.0, 0.0),
        (0.0, math.inf, 0.0),
        (0.0, 0.0, -1.0),
        (0.0, 0.0, math.nan),
    ],
)
def test_interference_rejects_invalid_observation_values(x, y, time):
    with pytest.raises((ValueError, TypeError)):
        interference_at_point(
            [make_source(), make_source()],
            x,
            y,
            time,
        )