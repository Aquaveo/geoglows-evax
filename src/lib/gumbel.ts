import type { TimeSeries, RpThresholds } from './types';
import { RP_LEVELS } from './types';

/**
 * Gumbel Type I (method of moments) — notebook's `gumbel_1`:
 *   Q(rp) = -ln(-ln(1 - 1/rp)) * σ * 0.7797 + μ - 0.45·σ
 *
 * Coefficients are the moment estimators (Gumbel 1958). Do NOT replace with
 * scipy.stats.gumbel_r MLE; results must match the notebook bit-for-bit.
 */
export function gumbel1(stdev: number, mean: number, rp: number): number {
  return -Math.log(-Math.log(1 - 1 / rp)) * stdev * 0.7797 + mean - 0.45 * stdev;
}

/** Annual maxima of a series (groups by UTC year). */
export function annualMaxima(s: TimeSeries): number[] {
  const byYear = new Map<number, number>();
  for (let i = 0; i < s.time.length; i++) {
    const y = s.time[i].getUTCFullYear();
    const v = s.values[i];
    if (!Number.isFinite(v)) continue;
    const prev = byYear.get(y);
    if (prev === undefined || v > prev) byYear.set(y, v);
  }
  return [...byYear.values()];
}

/** Fit Gumbel-I from a series and return thresholds for the standard RP levels. */
export function returnPeriodsFromSeries(s: TimeSeries): RpThresholds {
  const maxima = annualMaxima(s);
  if (maxima.length < 2) {
    throw new Error('Need at least 2 years of historical data to fit Gumbel-I.');
  }
  const mean = maxima.reduce((a, b) => a + b, 0) / maxima.length;
  // Population stdev (numpy default, ddof=0) to match notebook's `np.std`.
  //
  // The method-of-moments Gumbel estimator is conventionally written with the
  // UNBIASED sample sd (ddof=1), so this is a divergence from the textbook and
  // it is deliberate: the notebook is the method under evaluation.
  //
  // `kge.ts` uses ddof=1 for its own standard deviation. The two differ because
  // the NOTEBOOK differs — `np.std` there, `np.std(..., ddof=1)` in the KGE
  // path — not because the statistics call for different conventions. Neither
  // comment should be "fixed" to match the other.
  //
  // Measured over 24,546 gauge fits, switching this to ddof=1 moves the return
  // levels by (median):
  //
  //     RP2  -0.12%   RP5  +0.32%   RP10 +0.46%   RP100 +0.68%
  //
  // Note RP2 moves the OTHER WAY. The sigma coefficient of the fit is
  // (0.7797*y_T - 0.45), which is negative at T=2 and positive above it, so a
  // larger sigma lowers the 2-year level and raises every level above it.
  //
  // On gauges with 20+ years every level moves under 0.6%. The cost is carried
  // by short records: median 11 years moves RP100 by +3.0%, and the worst 1% of
  // gauges by ~15%. Those are the fits that are untrustworthy for reasons that
  // have nothing to do with ddof — see SetupTab's RecordLengthNotice, which
  // puts the simulated error by record length in front of the reader.
  const variance = maxima.reduce((acc, x) => acc + (x - mean) ** 2, 0) / maxima.length;
  const stdev = Math.sqrt(variance);

  const out: RpThresholds = {};
  for (const rp of RP_LEVELS) {
    const q = gumbel1(stdev, mean, rp);
    // A LEVEL AT OR BELOW ZERO IS OMITTED, NOT CLAMPED.
    //
    // Gumbel is unbounded below, so the fit can place a return level under the
    // physical floor. Only the 2-year level realistically can: its sigma
    // coefficient is negative (0.7797*y_2 - 0.45 = -0.1642), so Q2 falls as the
    // fitted spread grows, and Q2 <= 0 needs the annual maxima to have a CV
    // above 1/0.1642 = 6.09. Since the population CV of n non-negative numbers
    // cannot exceed sqrt(n-1), that takes at least 39 maxima -- it is a LONG
    // record of an intermittent river, mostly dry years with a few big ones,
    // not a short one. Measured over 24,546 real gauge fits: 2 trip it at RP2,
    // none at RP5 or above.
    //
    // Clamping to 0 would be worse than omitting. Every discharge reading is
    // above zero, so a 0 threshold still makes every timestep an exceedance --
    // it converts a visibly broken ladder into a silently broken one. Omitting
    // leaves the key undefined, which every consumer already handles: they all
    // gate on Number.isFinite (floodCheck, contingencySeries, biasHydrograph,
    // orderedThresholds, csiByLead, helpers), and `classifyValue` returns NaN
    // for the whole timestep when the bottom rung is missing, so the
    // contingency table comes back empty rather than full of false hits.
    // SetupTab's RecordLengthNotice says why, and renders the gap as "—".
    //
    // This does not change any level that was already above zero, so no
    // previously valid number moves.
    if (q > 0) out[rp] = q;
  }
  return out;
}
