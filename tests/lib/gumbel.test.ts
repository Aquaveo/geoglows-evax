import { describe, expect, it } from 'vitest';
import { annualMaxima, returnPeriodsFromSeries } from '../../src/lib/gumbel';
import { RP_LEVELS } from '../../src/lib/types';
import type { TimeSeries } from '../../src/lib/types';

/** One value per year, starting 1980. */
function yearly(values: number[]): TimeSeries {
  return {
    time: values.map((_, i) => new Date(Date.UTC(1980 + i, 5, 15))),
    values,
  };
}

describe('returnPeriodsFromSeries', () => {
  it('takes one maximum per UTC year', () => {
    const s: TimeSeries = {
      time: [
        new Date(Date.UTC(1990, 0, 2)),
        new Date(Date.UTC(1990, 7, 9)),
        new Date(Date.UTC(1991, 3, 4)),
      ],
      values: [10, 40, 25],
    };
    expect(annualMaxima(s).sort((a, b) => a - b)).toEqual([25, 40]);
  });

  it('produces the whole ladder for an ordinary record', () => {
    const rp = returnPeriodsFromSeries(yearly([120, 95, 150, 110, 180, 130, 99, 160, 140, 105]));
    for (const level of RP_LEVELS) {
      expect(rp[level]).toBeGreaterThan(0);
    }
    // monotonic in the return period
    for (let i = 1; i < RP_LEVELS.length; i++) {
      expect(rp[RP_LEVELS[i]]).toBeGreaterThan(rp[RP_LEVELS[i - 1]]);
    }
  });

  it('refuses a record with fewer than two annual maxima', () => {
    expect(() => returnPeriodsFromSeries(yearly([42]))).toThrow(/at least 2 years/);
  });

  /**
   * An intermittent river: 39 dry years and one large flood. The annual maxima
   * then have a CV of 6.24, above the 6.09 at which the 2-year level — whose
   * sigma coefficient is negative — falls through zero.
   */
  it('omits a level the fit places at or below zero, and keeps the rest', () => {
    const intermittent = yearly([...Array<number>(39).fill(0), 1000]);
    const rp = returnPeriodsFromSeries(intermittent);

    expect(rp[2]).toBeUndefined();
    expect(Number.isFinite(rp[2])).toBe(false);

    for (const level of [5, 10, 25, 50, 100]) {
      expect(rp[level]).toBeGreaterThan(0);
    }
  });

  it('never emits a non-positive threshold', () => {
    for (const series of [
      yearly([...Array<number>(39).fill(0), 1000]),
      yearly([...Array<number>(50).fill(0.01), 5000]),
      yearly([3, 4]),
    ]) {
      const rp = returnPeriodsFromSeries(series);
      for (const level of RP_LEVELS) {
        if (rp[level] !== undefined) expect(rp[level]).toBeGreaterThan(0);
      }
    }
  });
});
