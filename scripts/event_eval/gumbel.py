"""Gumbel-I return periods -- a port of src/lib/gumbel.ts.

The batch must put RP levels in exactly the same place the app puts them, or
the same event reads "crossed RP10" in one and "didn't" in the other for a
reason that has nothing to do with the forecast. So this is a port, not a
reimplementation: method of moments with the app's coefficients, population
standard deviation, annual maxima grouped by UTC year.

Deliberately NOT `rfs.v2.returnPeriods()` (the server's precomputed values,
which differ) and NOT `scipy.stats.gumbel_r` MLE, which src/lib/gumbel.ts
warns against by name because results must match the notebook bit-for-bit.
"""

from __future__ import annotations

import math

import numpy as np

RP_LEVELS: tuple[int, ...] = (2, 5, 10, 25, 50, 100)


def gumbel1(stdev: float, mean: float, rp: float) -> float:
    """Q(rp) = -ln(-ln(1 - 1/rp)) * sigma * 0.7797 + mu - 0.45*sigma."""
    return -math.log(-math.log(1 - 1 / rp)) * stdev * 0.7797 + mean - 0.45 * stdev


def annual_maxima(times: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Largest finite value in each UTC calendar year.

    `times` is datetime64; `values` is float. Years with no finite value are
    absent, matching the TS, which only ever inserts a year it has a value for.
    """
    t = np.asarray(times, dtype="datetime64[s]")
    v = np.asarray(values, dtype="float64")
    ok = np.isfinite(v)
    t, v = t[ok], v[ok]
    if t.size == 0:
        return np.empty(0, dtype="float64")
    years = t.astype("datetime64[Y]").astype(int)
    order = np.argsort(years, kind="stable")
    years, v = years[order], v[order]
    edges = np.flatnonzero(np.diff(years)) + 1
    return np.array([g.max() for g in np.split(v, edges)], dtype="float64")


def return_periods_from_series(
    times: np.ndarray, values: np.ndarray
) -> dict[int, float]:
    """Fit Gumbel-I to a series and return thresholds for the standard levels."""
    maxima = annual_maxima(times, values)
    if maxima.size < 2:
        raise ValueError("Need at least 2 years of historical data to fit Gumbel-I.")
    mean = float(maxima.mean())
    # Population stdev (ddof=0, numpy's default) to match the notebook's np.std.
    # Diverges from the textbook moment estimator on purpose; see the long note
    # in src/lib/gumbel.ts for the measured effect and why kge.ts uses ddof=1.
    stdev = float(maxima.std())
    # Levels at or below zero are OMITTED, mirroring src/lib/gumbel.ts -- see the
    # long note there. Gumbel is unbounded below and the 2-year level falls as the
    # fitted spread grows, so an intermittent record can place it under the
    # physical floor. Clamping to 0 would still make every reading an exceedance.
    out = {rp: gumbel1(stdev, mean, rp) for rp in RP_LEVELS}
    return {rp: q for rp, q in out.items() if q > 0}


def sim_return_periods(times: np.ndarray, values: np.ndarray) -> dict[int, float]:
    """Simulated RP thresholds from a daily retrospective, the app's way.

    The negative clamp lives in the callers on the TS side
    (SetupTab.tsx:50, FloodCheckTab.tsx:125), not in gumbel.ts. It is folded in
    here so a caller cannot forget it and silently fit different thresholds.

    "Simulated" is the whole point: these are fitted to the MODEL's own
    retrospective, never to gauge observations. A reach where RFS runs high
    would cross an observed threshold constantly; measuring it against its own
    climatology is what makes the check fair, and is why this pass needs no
    bias correction.
    """
    v = np.asarray(values, dtype="float64").copy()
    neg = np.isfinite(v) & (v < 0)
    v[neg] = 0.0
    return return_periods_from_series(times, v)
