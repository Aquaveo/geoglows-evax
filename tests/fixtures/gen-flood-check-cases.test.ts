/**
 * Emits reference cases for the Python port in scripts/event_eval/.
 *
 * The batch evaluation re-implements floodCheck, medianByLead and the Gumbel
 * fit in Python. The TS here is the specification, so this file writes the
 * inputs AND the TS's own answers to JSON, and scripts/event_eval/test_parity.py
 * replays them through the port and asserts equality. It lives as a test so the
 * fixtures cannot go stale: changing the TS and running `npm test` rewrites
 * them, and the Python check then fails until the port is updated to match.
 *
 * This is the same arrangement as scripts/gen-bias-fixtures.py, with the
 * direction reversed -- there Python is the reference, here TypeScript is.
 *
 * NaN survives the round trip as null: JSON.stringify writes NaN and Infinity
 * as null, and the Python side maps null back to NaN on the way in.
 */
import { describe, expect, it } from 'vitest';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { floodCheck, medianByLead } from '../../src/lib/floodCheck';
import { returnPeriodsFromSeries } from '../../src/lib/gumbel';
import type { ForecastRun } from '../../src/lib/types';

const DAY = 24 * 3600 * 1000;
const HOUR = 3600 * 1000;
const SIM_RP = { 2: 100, 5: 200, 10: 300, 25: 400, 50: 500, 100: 600 };

/** Deterministic PRNG, so the fixtures are reproducible across machines. */
function mulberry32(seed: number): () => number {
  return function () {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function utc(s: string): number {
  return Date.parse(s);
}

function mkRun(
  startMs: number,
  steps: number,
  stepMs: number,
  members: number,
  valueAt: (m: number, i: number, ms: number) => number,
): ForecastRun {
  const time: Date[] = [];
  for (let i = 0; i < steps; i++) time.push(new Date(startMs + i * stepMs));
  const discharge = Array.from({ length: members }, (_, m) =>
    time.map((t, i) => valueAt(m, i, t.getTime())),
  );
  return { time, discharge };
}

function key(ms: number): string {
  const d = new Date(ms);
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getUTCFullYear()}${p(d.getUTCMonth() + 1)}${p(d.getUTCDate())}`;
}

interface Case {
  name: string;
  simRp: Record<number, number>;
  opts: { eventStart: number; eventEnd: number; toleranceDays: number; maxLead: number };
  forecasts: Record<string, { time: number[]; discharge: number[][] }>;
  floodCheck: unknown;
  medianByLead: unknown;
}

function serialiseRun(r: ForecastRun) {
  return { time: r.time.map((t) => t.getTime()), discharge: r.discharge };
}

function build(
  name: string,
  forecasts: Map<string, ForecastRun>,
  simRp: Record<number, number>,
  opts: { eventStart: number; eventEnd: number; toleranceDays: number; maxLead: number },
): Case {
  const fc = floodCheck(forecasts, simRp, {
    eventStart: new Date(opts.eventStart),
    eventEnd: new Date(opts.eventEnd),
    toleranceDays: opts.toleranceDays,
    maxLead: opts.maxLead,
  });
  const mbl = medianByLead(forecasts, simRp, {
    eventStart: new Date(opts.eventStart),
    eventEnd: new Date(opts.eventEnd),
    toleranceDays: opts.toleranceDays,
    maxLead: opts.maxLead,
  });
  const out: Record<string, { time: number[]; discharge: number[][] }> = {};
  for (const [k, v] of forecasts) out[k] = serialiseRun(v);
  return {
    name,
    simRp,
    opts,
    forecasts: out,
    floodCheck: {
      ...fc,
      peakForecastTime: fc.peakForecastTime ? fc.peakForecastTime.getTime() : null,
    },
    medianByLead: mbl,
  };
}

describe('flood check parity fixtures', () => {
  it('writes cases for the Python port', () => {
    const cases: Case[] = [];
    const EVENT = utc('2024-09-10T00:00:00Z');
    const base = { eventStart: EVENT, eventEnd: EVENT, toleranceDays: 2, maxLead: 14 };

    // 1. A member counts once however long it stays over the level.
    cases.push(
      build(
        'counted-once',
        new Map([
          [
            '20240908',
            mkRun(utc('2024-09-08T00:00:00Z'), 120, 3 * HOUR, 2, (m, _i, ms) => {
              const onDay = ms >= EVENT && ms < EVENT + DAY;
              if (!onDay) return 10;
              if (m === 1) return 250;
              return new Date(ms).getUTCHours() === 12 ? 250 : 10;
            }),
          ],
        ]),
        SIM_RP,
        base,
      ),
    );

    // 2. One twitchy member at the top level against a real majority lower down
    //    -- the case the TS's peakShare comment describes.
    cases.push(
      build(
        'lone-outlier-vs-majority',
        new Map(
          [0, 1, 2, 3, 4].map((d) => {
            const init = EVENT - (6 - d) * DAY;
            return [
              key(init),
              mkRun(init, 120, 3 * HOUR, 11, (m, _i, ms) => {
                const onDay = ms >= EVENT && ms < EVENT + DAY;
                if (!onDay) return 20;
                if (m === 0) return 650;
                return m <= 6 ? 150 : 40;
              }),
            ] as [string, ForecastRun];
          }),
        ),
        SIM_RP,
        base,
      ),
    );

    // 3. Warning time: the majority forms only at the second-to-last run.
    cases.push(
      build(
        'warning-time',
        new Map(
          [10, 8, 6, 4, 2].map((back) => {
            const init = EVENT - back * DAY;
            return [
              key(init),
              mkRun(init, 120, 3 * HOUR, 9, (m, _i, ms) => {
                const onDay = ms >= EVENT && ms < EVENT + DAY;
                if (!onDay) return 15;
                const share = back <= 4 ? 7 : back <= 6 ? 4 : 1;
                return m < share ? 320 : 30;
              }),
            ] as [string, ForecastRun];
          }),
        ),
        SIM_RP,
        base,
      ),
    );

    // 4. Gaps: some members carry NaN, so the denominator must shrink.
    cases.push(
      build(
        'nan-gaps',
        new Map([
          [
            '20240906',
            mkRun(utc('2024-09-06T00:00:00Z'), 120, 3 * HOUR, 7, (m, i, ms) => {
              if (m === 3) return Number.NaN;
              if (m === 4 && i % 2 === 0) return Number.NaN;
              const onDay = ms >= EVENT && ms < EVENT + DAY;
              return onDay && m < 5 ? 420 : 25;
            }),
          ],
        ]),
        SIM_RP,
        base,
      ),
    );

    // 5. Multi-day window with a tolerance that pulls in neighbouring days.
    cases.push(
      build(
        'multi-day-window',
        new Map(
          [12, 9, 6, 3, 1].map((back) => {
            const init = EVENT - back * DAY;
            return [
              key(init),
              mkRun(init, 120, 3 * HOUR, 13, (m, i, ms) => {
                const day = Math.floor((ms - EVENT) / DAY);
                if (day < 0 || day > 3) return 18;
                return m % 3 === 0 ? 260 + day * 40 + i : 55;
              }),
            ] as [string, ForecastRun];
          }),
        ),
        SIM_RP,
        { ...base, eventEnd: EVENT + 3 * DAY, toleranceDays: 1 },
      ),
    );

    // 6. Exactly on the threshold, and exactly on the window edges.
    cases.push(
      build(
        'boundaries',
        new Map([
          [
            '20240909',
            mkRun(utc('2024-09-09T00:00:00Z'), 120, 3 * HOUR, 5, (m, _i, ms) => {
              if (ms === EVENT - 2 * DAY) return 100;        // lo edge, == RP2
              if (ms === EVENT + DAY - 1 + 2 * DAY) return 600;
              if (ms === EVENT) return m === 0 ? 300 : 299.999;
              return 12;
            }),
          ],
        ]),
        SIM_RP,
        base,
      ),
    );

    // 7. A run that lies entirely outside the window, plus an empty one.
    cases.push(
      build(
        'out-of-window-and-empty',
        new Map<string, ForecastRun>([
          ['20240801', mkRun(utc('2024-08-01T00:00:00Z'), 40, 3 * HOUR, 4, () => 900)],
          ['20240907', { time: [], discharge: [] }],
          [
            '20240909',
            mkRun(utc('2024-09-09T00:00:00Z'), 120, 3 * HOUR, 4, (_m, _i, ms) =>
              ms >= EVENT && ms < EVENT + DAY ? 210 : 20,
            ),
          ],
        ]),
        SIM_RP,
        base,
      ),
    );

    // 8. Sparse thresholds: only some RP levels are finite.
    cases.push(
      build(
        'partial-thresholds',
        new Map([
          [
            '20240909',
            mkRun(utc('2024-09-09T00:00:00Z'), 120, 3 * HOUR, 6, (_m, _i, ms) =>
              ms >= EVENT && ms < EVENT + DAY ? 450 : 30,
            ),
          ],
        ]),
        { 2: 100, 5: Number.NaN, 10: 300, 25: 400, 50: Number.NaN, 100: 600 },
        base,
      ),
    );

    // 9-18. Randomised runs at realistic shape: 51 members, 3-hourly, 120 steps.
    const rnd = mulberry32(20260928);
    for (let c = 0; c < 10; c++) {
      const nInit = 2 + Math.floor(rnd() * 5);
      const evStart = utc('2025-03-20T00:00:00Z') + Math.floor(rnd() * 5) * DAY;
      const evEnd = evStart + Math.floor(rnd() * 4) * DAY;
      const m = new Map<string, ForecastRun>();
      for (let k = 0; k < nInit; k++) {
        const init = evStart - (nInit - k) * 2 * DAY;
        const lift = rnd() * 500;
        m.set(
          key(init),
          mkRun(init, 120, 3 * HOUR, 51, (mem, i) => {
            if (rnd() < 0.02) return Number.NaN;
            const bump = Math.exp(-(((i - 60) / 18) ** 2)) * lift;
            // Rounded at source so the fixture stays small AND both sides see
            // the identical input -- the TS computes from these same values.
            return Math.round((20 + bump * (0.5 + rnd()) + mem * rnd() * 3) * 1000) / 1000;
          }),
        );
      }
      cases.push(
        build(`random-${c}`, m, SIM_RP, {
          eventStart: evStart,
          eventEnd: evEnd,
          toleranceDays: rnd() < 0.5 ? 1 : 2,
          maxLead: rnd() < 0.5 ? 10 : 14,
        }),
      );
    }

    // Gumbel cases: annual series straight through returnPeriodsFromSeries.
    const gumbel: { name: string; time: number[]; values: number[]; rp: Record<number, number> }[] = [];
    const g = mulberry32(731);
    for (let c = 0; c < 6; c++) {
      const time: Date[] = [];
      const values: number[] = [];
      const years = 8 + Math.floor(g() * 30);
      for (let y = 0; y < years; y++) {
        for (let d = 0; d < 12; d++) {
          time.push(new Date(Date.UTC(1990 + y, d, 15)));
          const raw = g() * 800 * (1 + c * 0.2) - (c === 4 ? 50 : 0);
          values.push(c === 3 && g() < 0.05 ? Number.NaN : Math.round(raw * 1000) / 1000);
        }
      }
      const clamped = values.map((v) => (Number.isFinite(v) && v < 0 ? 0 : v));
      gumbel.push({
        name: `gumbel-${c}`,
        time: time.map((t) => t.getTime()),
        values,
        rp: returnPeriodsFromSeries({ time, values: clamped }),
      });
    }

    const out = join(process.cwd(), 'tests', 'fixtures', 'flood_check_cases.json');
    writeFileSync(out, JSON.stringify({ cases, gumbel }));
    expect(cases.length).toBeGreaterThan(15);
    expect(gumbel.length).toBe(6);
  });
});
