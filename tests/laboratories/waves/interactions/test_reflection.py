
import math
import pytest
from labbench.laboratories.waves.interactions.reflection import WaveBoundary


def make_boundary(z1=2.0, z2=4.0, amplitude=1.0):
    return WaveBoundary(
        impedance_1=z1,
        impedance_2=z2,
        incident_amplitude=amplitude,
    )


def test_reflection_coefficient():
    boundary = make_boundary()
    assert boundary.reflection_coefficient == pytest.approx(1 / 3)


def test_transmission_coefficient():
    boundary = make_boundary()
    assert boundary.transmission_coefficient == pytest.approx(2 / 3)


def test_reflected_amplitude():
    boundary = make_boundary(amplitude=3.0)
    assert boundary.reflected_amplitude == pytest.approx(1.0)


def test_transmitted_amplitude():
    boundary = make_boundary(amplitude=3.0)
    assert boundary.transmitted_amplitude == pytest.approx(2.0)


def test_reflected_energy_fraction():
    boundary = make_boundary()
    assert boundary.reflected_energy_fraction == pytest.approx(1 / 9)


def test_transmitted_energy_fraction():
    boundary = make_boundary()
    assert boundary.transmitted_energy_fraction == pytest.approx(8 / 9)


def test_energy_is_conserved():
    boundary = make_boundary()
    assert boundary.energy_balance == pytest.approx(1.0)


def test_equal_impedances_produce_no_reflection():
    boundary = make_boundary(z1=5.0, z2=5.0)
    assert boundary.reflection_coefficient == pytest.approx(0.0)
    assert boundary.transmission_coefficient == pytest.approx(1.0)


def test_equal_impedances_transmit_all_energy():
    boundary = make_boundary(z1=5.0, z2=5.0)
    assert boundary.reflected_energy_fraction == pytest.approx(0.0)
    assert boundary.transmitted_energy_fraction == pytest.approx(1.0)


def test_higher_impedance_boundary_has_positive_reflection():
    boundary = make_boundary(z1=2.0, z2=8.0)
    assert boundary.reflection_coefficient > 0


def test_lower_impedance_boundary_has_negative_reflection():
    boundary = make_boundary(z1=8.0, z2=2.0)
    assert boundary.reflection_coefficient < 0


def test_zero_incident_amplitude():
    boundary = make_boundary(amplitude=0.0)
    assert boundary.reflected_amplitude == pytest.approx(0.0)
    assert boundary.transmitted_amplitude == pytest.approx(0.0)


@pytest.mark.parametrize(
    "z1",
    [0.0, -1.0, math.inf, math.nan, True],
)
def test_invalid_first_impedance(z1):
    with pytest.raises(ValueError):
        make_boundary(z1=z1)


@pytest.mark.parametrize(
    "z2",
    [0.0, -1.0, math.inf, math.nan, True],
)
def test_invalid_second_impedance(z2):
    with pytest.raises(ValueError):
        make_boundary(z2=z2)


@pytest.mark.parametrize(
    "amplitude",
    [-1.0, math.inf, math.nan, True],
)
def test_invalid_incident_amplitude(amplitude):
    with pytest.raises(ValueError):
        make_boundary(amplitude=amplitude)


def test_boundary_is_immutable():
    boundary = make_boundary()

    with pytest.raises(AttributeError):
        boundary.impedance_1 = 10.0
