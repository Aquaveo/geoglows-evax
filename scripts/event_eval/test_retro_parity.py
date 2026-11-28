"""Assert the batch's retrospective read and Gumbel fit match the app's.

The batch reads the retrospective Zarr directly; the app goes through
`rfs.v2.retrospective({resolution: 'daily'})`. If those are not the same series
then `simRp` differs between the two and no event can be compared across them,
which is the whole reason the batch fits thresholds the app's way at all.

Reference values come from `tests/fixtures/gen-retro-reference.test.ts`:

    RFS_NETWORK_TESTS=1 npx vitest run tests/fixtures/gen-retro-reference.test.ts
    python3 scripts/event_eval/test_retro_parity.py

Hits the network. Exits non-zero on any mismatch.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gumbel import sim_return_periods  # noqa: E402
from stores import RetrospectiveSource, RiverIndex, default_cache_dir  # noqa: E402

REF = Path(__file__).resolve().parent.parent.parent / "tests" / "fixtures" / "retro_reference.json"
TOL = 1e-6


def main() -> int:
    if not REF.exists():
        print(f"missing {REF}\nrun: RFS_NETWORK_TESTS=1 npx vitest run "
              "tests/fixtures/gen-retro-reference.test.ts", file=sys.stderr)
        return 2
    ref = json.loads(REF.read_text())
    cache = default_cache_dir()
    index = RiverIndex(cache)
    retro = RetrospectiveSource(index, cache)
    times = retro.times()

    fails: list[str] = []
    worst = 0.0
    for rid_s, want in ref.items():
        rid = int(rid_s)
        vals = retro.series(rid)

        def check(label: str, got, exp, tol: float = 0.0) -> None:
            nonlocal worst
            if isinstance(exp, (int, float)) and isinstance(got, (int, float)):
                dev = abs(float(got) - float(exp)) / max(1.0, abs(float(exp)))
                worst = max(worst, dev)
                if dev > tol:
                    fails.append(f"{rid} {label}: got {got!r}, want {exp!r} (dev {dev:.3g})")
            elif got != exp:
                fails.append(f"{rid} {label}: got {got!r}, want {exp!r}")

        check("n", int(vals.size), want["n"])
        check("firstTime", int(times[0].astype("int64")), want["firstTime"])
        check("lastTime", int(times[-1].astype("int64")), want["lastTime"])
        clamped = np.where(np.isfinite(vals) & (vals < 0), 0.0, vals)
        check("min", float(np.nanmin(clamped)), want["min"], TOL)
        check("max", float(np.nanmax(clamped)), want["max"], TOL)
        for i, exp in enumerate(want["firstValues"]):
            check(f"values[{i}]", float(vals[i]), exp, TOL)
        for i, exp in enumerate(want["lastValues"]):
            check(f"values[-{len(want['lastValues']) - i}]",
                  float(vals[-len(want["lastValues"]) + i]), exp, TOL)

        got_rp = sim_return_periods(times, vals)
        for k, exp in want["rp"].items():
            check(f"rp[{k}]", got_rp[int(k)], exp, TOL)
        print(f"{rid}: n={vals.size:,} rp2={got_rp[2]:,.2f} rp100={got_rp[100]:,.2f}")

    print(f"\n{len(ref)} reaches, worst relative deviation {worst:.3g}")
    if fails:
        print(f"\n{len(fails)} MISMATCHES:", file=sys.stderr)
        for f in fails[:30]:
            print(f"  {f}", file=sys.stderr)
        return 1
    print("PASS -- the batch reads the same series and fits the same thresholds "
          "as the app")
    return 0


if __name__ == "__main__":
    sys.exit(main())
