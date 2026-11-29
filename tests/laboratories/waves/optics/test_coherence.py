
import math

import pytest

from labbench.laboratories.waves.optics.coherence import OpticalCoherence


def make_model(**overrides):
    values = {
        "intensity_1": 1.0,
        "intensity_2": 1.0,
        "degree_of_coherence": 1.0,
        "phase_difference": 0.0,
    }
    values.update(overrides)
    return OpticalCoherence(**values)


def test_fully_coherent_beams_are_classified_correctly():
    model = make_model(degree_of_coherence=1.0)
    assert model.coherence_state == "fully coherent"


def test_partially_coherent_beams_are_classified_correctly():
    model = make_model(degree_of_coherence=0.5)
    assert model.coherence_state == "partially coherent"


def test_incoherent_beams_are_classified_correctly():
    model = make_model(degree_of_coherence=0.0)
    assert model.coherence_state == "incoherent"


def test_constructive_interference():
    model = make_model(phase_difference=0.0)
    assert model.resultant_intensity == pytest.approx(4.0)


def test_destructive_interference():
    model = make_model(phase_difference=math.pi)
    assert model.resultant_intensity == pytest.approx(0.0, abs=1e-12)


def test_quadrature_phase_has_no_interference_term():
    model = make_model(phase_difference=math.pi / 2)
    assert model.resultant_intensity == pytest.approx(2.0)


def test_partial_coherence_reduces_constructive_interference():
    model = make_model(degree_of_coherence=0.5)
    assert model.resultant_intensity == pytest.approx(3.0)


def test_partial_coherence_reduces_destructive_interference():
    model = make_model(
        degree_of_coherence=0.5,
        phase_difference=math.pi,
    )
    assert model.resultant_intensity == pytest.approx(1.0)


def test_incoherent_beams_have_no_interference_term():
    model = make_model(degree_of_coherence=0.0, phase_difference=0.0)
    assert model.resultant_intensity == pytest.approx(2.0)


def test_maximum_intensity_for_equal_fully_coherent_beams():
    model = make_model()
    assert model.maximum_intensity == pytest.approx(4.0)


def test_minimum_intensity_for_equal_fully_coherent_beams():
    model = make_model()
    assert model.minimum_intensity == pytest.approx(0.0)


def test_maximum_intensity_for_partial_coherence():
    model = make_model(degree_of_coherence=0.25)
    assert model.maximum_intensity == pytest.approx(2.5)


def test_minimum_intensity_for_partial_coherence():
    model = make_model(degree_of_coherence=0.25)
    assert model.minimum_intensity == pytest.approx(1.5)


def test_unequal_beam_intensities():
    model = make_model(intensity_1=4.0, intensity_2=1.0)
    assert model.maximum_intensity == pytest.approx(9.0)
    assert model.minimum_intensity == pytest.approx(1.0)


def test_fringe_visibility_for_equal_fully_coherent_beams():
    model = make_model()
    assert model.fringe_visibility == pytest.approx(1.0)


def test_fringe_visibility_for_partial_coherence():
    model = make_model(degree_of_coherence=0.4)
    assert model.fringe_visibility == pytest.approx(0.4)


def test_fringe_visibility_for_unequal_beams():
    model = make_model(intensity_1=4.0, intensity_2=1.0)
    assert model.fringe_visibility == pytest.approx(0.8)


def test_incoherent_beams_have_zero_visibility():
    model = make_model(degree_of_coherence=0.0)
    assert model.fringe_visibility == pytest.approx(0.0)


def test_zero_intensities_have_zero_visibility():
    model = make_model(intensity_1=0.0, intensity_2=0.0)
    assert model.fringe_visibility == pytest.approx(0.0)


def test_relative_intensity_at_constructive_interference():
    model = make_model()
    assert model.relative_intensity == pytest.approx(2.0)


def test_relative_intensity_for_incoherent_beams():
    model = make_model(degree_of_coherence=0.0)
    assert model.relative_intensity == pytest.approx(1.0)


def test_zero_total_intensity_has_zero_relative_intensity():
    model = make_model(intensity_1=0.0, intensity_2=0.0)
    assert model.relative_intensity == pytest.approx(0.0)


@pytest.mark.parametrize("value", [-1.0, -0.1])
def test_negative_intensity_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(intensity_1=value)


@pytest.mark.parametrize("value", [-1.0, -0.1])
def test_negative_second_intensity_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(intensity_2=value)


@pytest.mark.parametrize("value", [-0.1, 1.1, 2.0])
def test_invalid_degree_of_coherence_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(degree_of_coherence=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_non_finite_intensity_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(intensity_1=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_non_finite_coherence_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(degree_of_coherence=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_non_finite_phase_difference_is_rejected(value):
    with pytest.raises(ValueError):
        make_model(phase_difference=value)


@pytest.mark.parametrize("value", [True, "1.0", None, 1 + 2j])
def test_invalid_intensity_types_are_rejected(value):
    with pytest.raises((TypeError, ValueError)):
        make_model(intensity_1=value)


@pytest.mark.parametrize("value", [True, "0.5", None, 1 + 2j])
def test_invalid_coherence_types_are_rejected(value):
    with pytest.raises((TypeError, ValueError)):
        make_model(degree_of_coherence=value)


@pytest.mark.parametrize("value", [True, "0.0", None, 1 + 2j])
def test_invalid_phase_types_are_rejected(value):
    with pytest.raises((TypeError, ValueError)):
        make_model(phase_difference=value)


def test_coherence_model_is_immutable():
    model = make_model()
    with pytest.raises((AttributeError, TypeError)):
        model.intensity_1 = 5.0


def test_resultant_intensity_stays_between_extrema():
    model = make_model(
        intensity_1=3.0,
        intensity_2=2.0,
        degree_of_coherence=0.65,
        phase_difference=0.7,
    )
    assert model.minimum_intensity <= model.resultant_intensity
    assert model.resultant_intensity <= model.maximum_intensity


def test_fringe_visibility_never_exceeds_one():
    model = make_model(
        intensity_1=7.0,
        intensity_2=2.0,
        degree_of_coherence=1.0,
    )
    assert 0.0 <= model.fringe_visibility <= 1.0
