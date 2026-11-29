
import math

import pytest

from labbench.laboratories.waves.interactions.refraction import WaveRefraction


def make_refraction(n1=1.0, n2=1.5, angle=math.pi / 6):
    return WaveRefraction(
        refractive_index_1=n1,
        refractive_index_2=n2,
        incident_angle=angle,
    )


def test_snells_law_refracted_angle():
    wave = make_refraction()

    expected = math.asin((1.0 / 1.5) * math.sin(math.pi / 6))

    assert wave.refracted_angle == pytest.approx(expected)


def test_incident_angle_degrees():
    wave = make_refraction()

    assert wave.incidence_angle_degrees == pytest.approx(30.0)


def test_refracted_angle_degrees():
    wave = make_refraction()

    assert wave.refracted_angle_degrees == pytest.approx(
        math.degrees(wave.refracted_angle)
    )


def test_no_critical_angle_when_entering_higher_index_medium():
    wave = make_refraction(n1=1.0, n2=1.5)

    assert wave.critical_angle is None
    assert wave.critical_angle_degrees is None


def test_critical_angle_when_entering_lower_index_medium():
    wave = make_refraction(n1=1.5, n2=1.0)

    assert wave.critical_angle == pytest.approx(math.asin(1 / 1.5))


def test_total_internal_reflection():
    wave = make_refraction(
        n1=1.5,
        n2=1.0,
        angle=math.radians(50),
    )

    assert wave.is_total_internal_reflection
    assert wave.refracted_angle is None
    assert wave.refracted_angle_degrees is None


def test_no_total_internal_reflection_below_critical_angle():
    wave = make_refraction(
        n1=1.5,
        n2=1.0,
        angle=math.radians(30),
    )

    assert not wave.is_total_internal_reflection
    assert wave.refracted_angle is not None


def test_angle_at_critical_angle():
    critical = math.asin(1 / 1.5)
    wave = make_refraction(n1=1.5, n2=1.0, angle=critical)

    assert not wave.is_total_internal_reflection
    assert wave.refracted_angle == pytest.approx(math.pi / 2)


def test_normal_incidence():
    wave = make_refraction(angle=0.0)

    assert wave.refracted_angle == pytest.approx(0.0)


def test_equal_refractive_indices():
    wave = make_refraction(n1=1.5, n2=1.5)

    assert wave.refracted_angle == pytest.approx(wave.incident_angle)


@pytest.mark.parametrize("value", [0.0, -1.0, math.inf, math.nan, True])
def test_invalid_first_refractive_index(value):
    with pytest.raises(ValueError):
        make_refraction(n1=value)


@pytest.mark.parametrize("value", [0.0, -1.0, math.inf, math.nan, True])
def test_invalid_second_refractive_index(value):
    with pytest.raises(ValueError):
        make_refraction(n2=value)


@pytest.mark.parametrize(
    "angle",
    [-1.0, math.pi / 2, math.inf, math.nan, True],
)
def test_invalid_incident_angle(angle):
    with pytest.raises(ValueError):
        make_refraction(angle=angle)


def test_refraction_model_is_immutable():
    wave = make_refraction()

    with pytest.raises(AttributeError):
        wave.refractive_index_1 = 2.0
