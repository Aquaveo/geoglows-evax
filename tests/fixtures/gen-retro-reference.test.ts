/**
 * Reference values from the app's own data path, for the Python batch to match.
 *
 * The batch reads the retrospective straight out of the public Zarr store and
 * fits thresholds itself. That is only legitimate if it lands where the app
 * lands -- otherwise the same event reads "crossed RP10" in one and "didn't" in
 * the other. So this fetches through `rfs.v2.retrospective` exactly as
 * SetupTab does, applies the same negative clamp, runs returnPeriodsFromSeries,
 * and writes the answer for scripts/event_eval/test_retro_parity.py to check.
 *
 * It hits the network, so it is skipped unless RFS_NETWORK_TESTS=1.
 */
import { describe, expect, it } from 'vitest';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import rfs from 'riverforecastsystem';
import { returnPeriodsFromSeries } from '../../src/lib/gumbel';

const REACHES = [441178271, 760585214, 210181849];

describe.skipIf(process.env.RFS_NETWORK_TESTS !== '1')('retrospective reference', () => {
  it('writes the app-path thresholds for a few reaches', async () => {
    const out: Record<string, unknown> = {};
    for (const riverId of REACHES) {
      const retro = await rfs.v2.retrospective({ riverId, resolution: 'daily' });
      const time = (retro.time as (string | Date)[]).map((t) => new Date(t));
      const values = retro.discharge as number[];
      const clamped = values.map((v) => (Number.isFinite(v) && v < 0 ? 0 : v));
      out[riverId] = {
        n: values.length,
        firstTime: time[0]?.getTime() ?? null,
        lastTime: time[time.length - 1]?.getTime() ?? null,
        firstValues: values.slice(0, 5),
        lastValues: values.slice(-5),
        min: Math.min(...clamped),
        max: Math.max(...clamped),
        rp: returnPeriodsFromSeries({ time, values: clamped }),
      };
    }
    const p = join(process.cwd(), 'tests', 'fixtures', 'retro_reference.json');
    writeFileSync(p, JSON.stringify(out, null, 1));
    expect(Object.keys(out).length).toBe(REACHES.length);
  }, 600_000);
});
