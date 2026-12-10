import { describe, it, expect } from 'vitest';
import { computeMcc } from '../../src/lib/metrics/mcc';
import { computeHss } from '../../src/lib/metrics/hss';
import { computeCsi } from '../../src/lib/metrics/csi';

/**
 * Pins the two sensitivity claims made in the comments of `csi.ts` and in the
 * Overview's "MCC and HSS" section. Both were originally measured in a scratch
 * script that no longer exists; this file is now the only place they live.
 *
 * The test fixture is a forecast that is wrong in exactly one fixed way: every
 * timestep lands one return-period category BELOW the observed one. That is the
 * failure mode this model actually has, and holding it fixed is what makes the
 * two sweeps below measure the scoring rule rather than the forecast.
 */

/** K categories, forecast exactly one category low, plus `quiet` correct negatives. */
function oneCategoryLow(K: number, perCell: number, quiet: number): number[][] {
  const m = Array.from({ length: K }, () => new Array<number>(K).fill(0));
  for (let i = 1; i < K; i++) m[i][i - 1] = perCell;
  m[0][0] = quiet;
  return m;
}

describe('MCC and HSS move with the uploaded window length; CSI does not', () => {
  const QUIET = [0, 10, 60, 200, 1000, 10000, 100000];
  const mats = QUIET.map((q) => oneCategoryLow(4, 20, q));

  it('reverses the MCC verdict on a forecast whose behaviour never changes', () => {
    const mcc = mats.map((m) => computeMcc(m));
    // Unpadded, the forecast scores worse than chance. Padded with quiet days
    // it scores well above it, with the SAME 60 scored timesteps throughout.
    expect(mcc[0]).toBeCloseTo(-0.3333, 4);
    expect(mcc[mcc.length - 1]).toBeCloseTo(0.4081, 4);
    // Monotone, so there is no window length at which the effect doubles back.
    for (let i = 1; i < mcc.length; i++) expect(mcc[i]).toBeGreaterThan(mcc[i - 1]);
  });

  it('reverses the HSS verdict the same way', () => {
    const hss = mats.map((m) => computeHss(m));
    expect(hss[0]).toBeCloseTo(-0.2857, 4);
    expect(hss[hss.length - 1]).toBeCloseTo(0.3998, 4);
    for (let i = 1; i < hss.length; i++) expect(hss[i]).toBeGreaterThan(hss[i - 1]);
  });

  it('leaves CSI exactly where it was', () => {
    // Not "close to" — padding adds only correct negatives, and CSI has no term
    // for them, so the arithmetic is untouched. This is the reason to report it.
    const csi = mats.map((m) => computeCsi(m, 1));
    for (const v of csi) expect(v).toBe(csi[0]);
    expect(csi[0]).toBeCloseTo(0.6667, 4);
  });
});

describe('MCC and HSS move with the category count K', () => {
  // K is 1 + the number of RP levels at or below the event's own return period,
  // so a 2-year event scores on K=2 and a 100-year event on K=7. Total scored
  // timesteps are held at 720 so that only K varies.
  const EVENT_RP = [2, 5, 10, 25, 50, 100];
  const mats = EVENT_RP.map((_, i) => {
    const K = i + 2;
    return oneCategoryLow(K, Math.round(360 / (K - 1)), 360);
  });

  it('scores the identical failure higher on a rarer event', () => {
    const mcc = mats.map((m) => computeMcc(m));
    const hss = mats.map((m) => computeHss(m));
    for (const m of mats) expect(m.flat().reduce((a, b) => a + b, 0)).toBe(720);
    // Always exactly one category low, yet the score climbs with K.
    expect(mcc[0]).toBeCloseTo(0.0, 4);
    expect(hss[0]).toBeCloseTo(0.0, 4);
    for (let i = 1; i < mcc.length; i++) {
      expect(mcc[i]).toBeGreaterThan(mcc[i - 1]);
      expect(hss[i]).toBeGreaterThan(hss[i - 1]);
    }
    // Measured, for the record. The same forecast error, scored on each event size:
    //   event RP      2       5      10      25      50     100
    //   K             2       3       4       5       6       7
    //   MCC      0.0000  0.1291  0.1925  0.2261  0.2469  0.2609
    //   HSS      0.0000  0.1111  0.1818  0.2195  0.2424  0.2577
    expect(mcc[mcc.length - 1]).toBeCloseTo(0.2609, 4);
    expect(hss[hss.length - 1]).toBeCloseTo(0.2577, 4);
  });
});
