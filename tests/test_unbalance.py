from cmath import rect
from math import inf, nan, tau

import pytest

from gridlens.metrics import voltage_unbalance_nema, voltage_unbalance_vuf


@pytest.mark.parametrize(
    "voltages, expected",
    [
        ((460, 460, 460), 0),
        ((460, 470, 450), 10 / 460),
        ((420, 480, 480), 40 / 460),
        ((480, 420, 420), 40 / 440),
        ((0, 230, 230), 1),
        ((1e308, 1e308, 1e308), 0),
    ],
)
def test_nema_ratio(voltages, expected):
    assert voltage_unbalance_nema(*voltages) == pytest.approx(expected)


@pytest.mark.parametrize("voltages", [(0, 0, 0), (-1, 2, 3), (1, nan, 2), (1, 2, inf)])
def test_nema_invalid(voltages):
    with pytest.raises(ValueError):
        voltage_unbalance_nema(*voltages)


B = rect(1, -tau / 3)
C = rect(1, tau / 3)


def test_balanced_positive_sequence():
    assert voltage_unbalance_vuf(1, B, C) == pytest.approx(0)


@pytest.mark.parametrize("scale", [1, 1e-20, 230j])
def test_known_sequence_mix(scale):
    # Positive sequence of 1, negative sequence of 0.1 and common offset of 0.2.
    phases = (1.3, B + 0.1 * C + 0.2, C + 0.1 * B + 0.2)
    assert voltage_unbalance_vuf(*(scale * v for v in phases)) == pytest.approx(0.1)


def test_equal_magnitudes_with_phase_error():
    # B and C coincide, so the two sequence magnitudes are equal.
    assert voltage_unbalance_vuf(1, B, B) == pytest.approx(1)


@pytest.mark.parametrize(
    "phases", [(0, 0, 0), (1, 1, 1), (1, C, B), (1, nan, C), (1, B, complex(0, inf))]
)
def test_vuf_invalid(phases):
    with pytest.raises(ValueError):
        voltage_unbalance_vuf(*phases)
