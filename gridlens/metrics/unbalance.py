"""Three-phase voltage unbalance from RMS magnitudes or phasors."""

import cmath
import math
import sys


def voltage_unbalance_nema(va_rms: float, vb_rms: float, vc_rms: float) -> float:
    """Return the maximum relative deviation from the mean line voltage.

    Parameters
    ----------
    va_rms, vb_rms, vc_rms : float
        Line-to-line RMS voltages (AB, BC, CA) in the same units.

    Returns
    -------
    float
        NEMA unbalance as a ratio. Multiply by 100 for percent.

    Raises
    ------
    ValueError
        If a magnitude is negative or non-finite, or all three are zero.
    """
    values = (va_rms, vb_rms, vc_rms)
    if any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError("RMS voltages must be finite and non-negative")
    scale = max(values)
    if scale == 0:
        raise ValueError("Voltage unbalance is undefined at zero mean voltage")

    # Scaling keeps the sum finite even for large inputs.
    low = min(values) / scale
    mean = math.fsum(v / scale for v in values) / 3
    return max(1 - mean, mean - low) / mean


def voltage_unbalance_vuf(va: complex, vb: complex, vc: complex) -> float:
    """Return the negative-to-positive sequence voltage magnitude ratio.

    Parameters
    ----------
    va, vb, vc : complex
        Fundamental phase voltage phasors in ABC order with a common reference.
        In a balanced positive sequence, B lags A by 120 degrees.

    Returns
    -------
    float
        Voltage unbalance factor abs(V2) / abs(V1). Multiply by 100 for percent.

    Raises
    ------
    ValueError
        If any phasor is non-finite or the positive sequence is numerically zero.
    """
    values = (va, vb, vc)
    if not all(cmath.isfinite(v) for v in values):
        raise ValueError("Voltage phasors must be finite")
    scale = max(max(abs(v.real), abs(v.imag)) for v in values)
    if scale == 0:
        raise ValueError("All voltage phasors are zero")

    a, b, c = (v / scale for v in values)
    rotation = complex(-0.5, math.sqrt(3) / 2)
    # The common factor of 1/3 cancels in the ratio.
    positive = a + rotation * b + rotation.conjugate() * c
    negative = a + rotation.conjugate() * b + rotation * c
    if abs(positive) <= 8 * sys.float_info.epsilon:
        raise ValueError("Voltage unbalance is undefined without a positive sequence")
    return abs(negative) / abs(positive)
