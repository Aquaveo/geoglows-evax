/** Parallel-array time series. UTC throughout. */
export interface TimeSeries {
  time: Date[];
  values: number[];
}

/**
 * Structural shape of one forecast run. `ForecastResult` from the
 * riverforecastsystem package is assignable to this, but a locally-derived run
 * (e.g. bias-corrected values) cannot supply that type's `stats`, so anything
 * that only needs time + members should accept this instead.
 */
export interface ForecastRun {
  time: Date[];
  /** [member][timestep]. */
  discharge: number[][];
}

/**
 * Return-period thresholds in m³/s, keyed by RP year (2, 5, 10, 25, 50, 100).
 *
 * A key may be ABSENT. `returnPeriodsFromSeries` omits any level the fit places
 * at or below zero rather than clamping it — see the note there — so read this
 * with `Number.isFinite`, never by assuming all six rungs exist.
 */
export type RpThresholds = Record<number, number>;

/** All forecast values that fall in a specific lead-day bucket, pooled across start dates. */
export interface LeadBucket {
  /** Timestamps for each row; may contain duplicates from different start dates. */
  time: Date[];
  /** Shape: [T rows][51 members]. */
  members: number[][];
}

export type LeadBuckets = Record<number, LeadBucket>;

export const RP_LEVELS = [2, 5, 10, 25, 50, 100] as const;
