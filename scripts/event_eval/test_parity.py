"""Assert the Python port agrees with src/lib/floodCheck.ts and gumbel.ts.

The TS is the specification. `tests/fixtures/gen-flood-check-cases.test.ts`
writes the inputs and the TS's own answers to
`tests/fixtures/flood_check_cases.json`; this replays them through the port and
compares every field. Run:

    npx vitest run tests/fixtures/gen-flood-check-cases.test.ts   # refresh
    python3 scripts/event_eval/test_parity.py

Exits non-zero on any mismatch. Shares and counts are integer ratios and should
agree bit for bit; a small tolerance is allowed only on quantities that go
through a transcendental (the Gumbel fit) or a median.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flood_check import ForecastRun, flood_check, median_by_lead  # noqa: E402
from gumbel import return_periods_from_series  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
FIXTURES = ROOT / "tests" / "fixtures" / "flood_check_cases.json"
TOL = 1e-9


def num(x):
    """JSON null means NaN here -- JSON.stringify writes NaN and Infinity as null."""
    return math.nan if x is None else float(x)


class Checker:
    def __init__(self) -> None:
        self.fails: list[str] = []
        self.checks = 0
        self.worst = 0.0

    def eq(self, where: str, got, want) -> None:
        self.checks += 1
        if isinstance(want, (int, float)) and isinstance(got, (int, float)):
            g, w = float(got), float(want)
            if math.isnan(g) and math.isnan(w):
                return
            if math.isnan(g) != math.isnan(w):
                self.fails.append(f"{where}: got {got!r}, want {want!r}")
                return
            scale = max(1.0, abs(w))
            dev = abs(g - w) / scale
            self.worst = max(self.worst, dev)
            if dev > TOL:
                self.fails.append(f"{where}: got {g!r}, want {w!r} (dev {dev:.3g})")
            return
        if got != want:
            self.fails.append(f"{where}: got {got!r}, want {want!r}")


def check_grid(ck: Checker, where: str, got, want) -> None:
    ck.eq(f"{where}.levels", list(got.levels), list(want["levels"]))
    ck.eq(f"{where}.columns", list(got.columns), list(want["columns"]))
    for li, row in enumerate(want["grid"]):
        for ci, cell in enumerate(row):
            g = got.grid[li][ci]
            ck.eq(f"{where}.grid[{li}][{ci}].share", g.share, num(cell["share"]))
            ck.eq(f"{where}.grid[{li}][{ci}].crossed", g.crossed, cell["crossed"])
            ck.eq(f"{where}.grid[{li}][{ci}].total", g.total, cell["total"])


LEVEL_FIELDS = [
    ("level", "level"), ("threshold", "threshold"), ("ever_crossed", "everCrossed"),
    ("peak_share", "peakShare"), ("peak_share_init", "peakShareInit"),
    ("majority_init", "majorityInit"), ("majority_lead_days", "majorityLeadDays"),
    ("majority_share", "majorityShare"), ("majority_crossed", "majorityCrossed"),
    ("majority_total", "majorityTotal"), ("peak_crossed", "peakCrossed"),
    ("peak_total", "peakTotal"), ("majority_forecasts", "majorityForecasts"),
    ("any_forecasts", "anyForecasts"),
]


def main() -> int:
    if not FIXTURES.exists():
        print(f"missing {FIXTURES}\nrun: npx vitest run "
              "tests/fixtures/gen-flood-check-cases.test.ts", file=sys.stderr)
        return 2
    data = json.loads(FIXTURES.read_text())
    ck = Checker()

    for case in data["cases"]:
        name = case["name"]
        sim_rp = {int(k): num(v) for k, v in case["simRp"].items()}
        o = case["opts"]
        def mkrun(v):
            rows = v["discharge"]
            q = (np.array([[num(x) for x in r] for r in rows], dtype="float64")
                 if rows else np.zeros((0, 0), dtype="float64"))
            return ForecastRun(time=np.array(v["time"], dtype="int64"), discharge=q)

        forecasts = {k: mkrun(v) for k, v in case["forecasts"].items()}
        got = flood_check(
            forecasts, sim_rp, o["eventStart"], o["eventEnd"],
            tolerance_days=o["toleranceDays"], max_lead=o["maxLead"],
        )
        want = case["floodCheck"]

        check_grid(ck, f"{name}.byInitialisation", got.by_initialisation, want["byInitialisation"])
        check_grid(ck, f"{name}.byLead", got.by_lead, want["byLead"])
        ck.eq(f"{name}.runsUsed", got.runs_used, want["runsUsed"])
        ck.eq(f"{name}.memberForecasts", got.member_forecasts, want["memberForecasts"])
        ck.eq(f"{name}.highestLevelReached", got.highest_level_reached, want["highestLevelReached"])
        ck.eq(f"{name}.peakForecast", got.peak_forecast, num(want["peakForecast"]))
        ck.eq(f"{name}.peakForecastTime", got.peak_forecast_time, want["peakForecastTime"])
        ck.eq(f"{name}.peakForecastInit", got.peak_forecast_init, want["peakForecastInit"])
        ck.eq(f"{name}.levels.len", len(got.levels), len(want["levels"]))
        for i, w in enumerate(want["levels"]):
            g = got.levels[i]
            for py, ts in LEVEL_FIELDS:
                gv, wv = getattr(g, py), w[ts]
                if isinstance(wv, float) or (wv is None and isinstance(gv, float)):
                    ck.eq(f"{name}.levels[{i}].{ts}", gv, num(wv))
                else:
                    ck.eq(f"{name}.levels[{i}].{ts}", gv, wv)

        mlevels, mrows = median_by_lead(
            forecasts, sim_rp, o["eventStart"], o["eventEnd"],
            tolerance_days=o["toleranceDays"], max_lead=o["maxLead"],
        )
        mw = case["medianByLead"]
        ck.eq(f"{name}.medianByLead.levels", list(mlevels), list(mw["levels"]))
        ck.eq(f"{name}.medianByLead.rows.len", len(mrows), len(mw["rows"]))
        for i, w in enumerate(mw["rows"]):
            g = mrows[i]
            ck.eq(f"{name}.mbl[{i}].lead", g.lead, w["lead"])
            ck.eq(f"{name}.mbl[{i}].daysCovered", g.days_covered, w["daysCovered"])
            ck.eq(f"{name}.mbl[{i}].maxLevel", g.max_level, w["maxLevel"])
            ck.eq(f"{name}.mbl[{i}].maxMedian", g.max_median, num(w["maxMedian"]))
            for lv, n in w["daysAbove"].items():
                ck.eq(f"{name}.mbl[{i}].daysAbove[{lv}]", g.days_above.get(int(lv)), n)

    for gcase in data["gumbel"]:
        t = np.array(gcase["time"], dtype="int64").astype("datetime64[ms]")
        v = np.array([num(x) for x in gcase["values"]], dtype="float64")
        v = np.where(np.isfinite(v) & (v < 0), 0.0, v)
        got = return_periods_from_series(t, v)
        for k, w in gcase["rp"].items():
            ck.eq(f"{gcase['name']}.rp[{k}]", got[int(k)], num(w))

    print(f"{len(data['cases'])} flood-check cases, {len(data['gumbel'])} gumbel cases")
    print(f"{ck.checks:,} field comparisons, worst relative deviation {ck.worst:.3g}")
    if ck.fails:
        print(f"\n{len(ck.fails)} MISMATCHES:", file=sys.stderr)
        for f in ck.fails[:40]:
            print(f"  {f}", file=sys.stderr)
        if len(ck.fails) > 40:
            print(f"  ... and {len(ck.fails) - 40} more", file=sys.stderr)
        return 1
    print("PASS -- the port agrees with the TypeScript on every field")
    return 0


if __name__ == "__main__":
    sys.exit(main())
