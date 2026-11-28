"""What the ensemble said during a reported flood -- a port of src/lib/floodCheck.ts.

The app answers this for one event at a time; the batch answers it for 112.
The logic must be identical or the two cannot be laid side by side, so this is
a port and the TS is the specification. `tests/event_eval_parity.test.ts`
generates cases from the TS and `test_parity.py` replays them through this.

Everything the TS documents about WHY it computes what it does applies here
unchanged; those comments are not repeated. The notes below are only about
places where Python and JavaScript would otherwise disagree.

Two deliberate differences from the app's defaults:
  * max_lead defaults to 14, not 15. A 00Z run spans 357 h = 14 d 21 h, so a
    run issued 15 days before the event day ends at 21:00 the day before and
    never sees it. Harmless in a single-event view, wasted fetches in a batch.
  * Times are int64 milliseconds throughout rather than datetime objects, so
    arithmetic is exact and matches the TS's `Date.getTime()` directly.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone

import numpy as np

RP_LEVELS: tuple[int, ...] = (2, 5, 10, 25, 50, 100)
DAY_MS = 24 * 3600 * 1000


@dataclass
class ForecastRun:
    """One initialisation. `time` is int64 ms UTC; `discharge` is [member][timestep]."""

    time: np.ndarray
    discharge: np.ndarray


@dataclass
class Cell:
    share: float
    crossed: int
    total: int


@dataclass
class ExceedanceGrid:
    levels: list[int]
    columns: list[str]
    grid: list[list[Cell]]


@dataclass
class LevelSummary:
    level: int
    threshold: float
    ever_crossed: bool = False
    peak_share: float = 0.0
    peak_share_init: str | None = None
    majority_init: str | None = None
    majority_lead_days: int | None = None
    majority_share: float | None = None
    majority_crossed: int | None = None
    majority_total: int | None = None
    peak_crossed: int | None = None
    peak_total: int | None = None
    majority_forecasts: int = 0
    any_forecasts: int = 0


@dataclass
class FloodCheckResult:
    by_initialisation: ExceedanceGrid
    by_lead: ExceedanceGrid
    levels: list[LevelSummary] = field(default_factory=list)
    highest_level_reached: int | None = None
    peak_forecast: float = math.nan
    peak_forecast_time: int | None = None
    peak_forecast_init: str | None = None
    runs_used: int = 0
    member_forecasts: int = 0


def parse_start_date(yyyymmdd: str) -> int | None:
    """YYYYMMDD -> UTC midnight in ms, or None. Mirrors leadBuckets.parseStartDate."""
    if not re.fullmatch(r"\d{8}", yyyymmdd or ""):
        return None
    y, m, d = int(yyyymmdd[:4]), int(yyyymmdd[4:6]), int(yyyymmdd[6:8])
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp() * 1000)


def js_round(x: float) -> int:
    """JavaScript's Math.round: halves go toward +infinity.

    Python's round() is banker's rounding, so round(0.5) is 0 and round(2.5) is
    2. The inputs here are whole days apart in practice, but matching the TS
    exactly costs one line and removes a class of silent divergence.
    """
    return int(math.floor(x + 0.5))


def level_of(value: float, rp: dict[int, float]) -> int | None:
    """Highest return-period level a value reaches, or None if below the 2-year."""
    out = None
    for lvl in RP_LEVELS:
        thr = rp.get(lvl)
        if thr is not None and math.isfinite(thr) and value >= thr:
            out = lvl
    return out


def _levels_of(sim_rp: dict[int, float]) -> list[int]:
    return sorted(
        rp for rp in RP_LEVELS
        if rp in sim_rp and sim_rp[rp] is not None and math.isfinite(sim_rp[rp])
    )


def _window(event_start: int, event_end: int, tolerance_days: float) -> tuple[int, int]:
    tol = int(tolerance_days * DAY_MS)
    return event_start - tol, event_end + DAY_MS - 1 + tol


def _assemble(
    levels: list[int], columns: list[str], tally: list[dict[str, list[int]]]
) -> ExceedanceGrid:
    grid = []
    for li in range(len(levels)):
        row = []
        for c in columns:
            t = tally[li].get(c)
            row.append(
                Cell(t[0] / t[1], t[0], t[1]) if t and t[1] > 0 else Cell(math.nan, 0, 0)
            )
        grid.append(row)
    return ExceedanceGrid(levels=levels, columns=columns, grid=grid)


def flood_check(
    forecasts: dict[str, ForecastRun],
    sim_rp: dict[int, float],
    event_start: int,
    event_end: int,
    tolerance_days: float = 2,
    max_lead: int = 14,
) -> FloodCheckResult:
    """Share of members crossing each RP level, by initialisation and by lead.

    `event_start` / `event_end` are UTC-midnight ms for the first and last
    reported day, inclusive. A member counts as crossing if it goes at or above
    the level at ANY timestep in the window, so the denominator is member
    forecasts, not member-timesteps.
    """
    lo, hi = _window(event_start, event_end, tolerance_days)
    levels = _levels_of(sim_rp)
    thr = np.array([sim_rp[lv] for lv in levels], dtype="float64")
    init_keys = sorted(forecasts)
    lead_keys = [str(d) for d in range(max_lead + 1)]

    by_init: list[dict[str, list[int]]] = [{} for _ in levels]
    by_lead: list[dict[str, list[int]]] = [{} for _ in levels]
    summaries = [LevelSummary(level=lv, threshold=sim_rp[lv]) for lv in levels]

    peak_forecast = -math.inf
    peak_forecast_time: int | None = None
    peak_forecast_init: str | None = None
    runs_used = 0
    member_forecasts = 0

    for key in init_keys:
        run = forecasts.get(key)
        t0 = parse_start_date(key)
        if run is None or t0 is None:
            continue
        t = np.asarray(run.time, dtype="int64")
        q = np.asarray(run.discharge, dtype="float64")
        if t.size == 0 or q.size == 0 or q.shape[0] == 0:
            continue

        # lead = 0 at the initialisation instant, else days rounded UP, so any
        # part of a day counts as that day's lead.
        lead = np.where(t == t0, 0, np.ceil((t - t0) / DAY_MS)).astype("int64")
        keep = (t >= lo) & (t <= hi) & (lead >= 0) & (lead <= max_lead)
        if not keep.any():
            continue

        vals = q[:, keep]                       # [M, K]
        leads_k = lead[keep]
        times_k = t[keep]
        finite = np.isfinite(vals)
        if not finite.any():                    # the TS's `touched` flag
            continue
        runs_used += 1

        M = vals.shape[0]
        init_has_data = finite.any(axis=1)
        init_total = int(init_has_data.sum())
        member_forecasts += init_total

        # NaN compares False, so this is already "finite and at or above".
        crossed = vals[None, :, :] >= thr[:, None, None]    # [L, M, K]

        # Largest single member value. The TS scans timesteps outer, members
        # inner and keeps the first strict maximum, so flatten timestep-major
        # and take the first argmax to break ties the same way.
        flat = vals.T.ravel()
        if np.isfinite(flat).any():
            idx = int(np.nanargmax(flat))
            if flat[idx] > peak_forecast:
                peak_forecast = float(flat[idx])
                peak_forecast_time = int(times_k[idx // M])
                peak_forecast_init = key

        init_crossed = crossed.any(axis=2)                  # [L, M]
        for li in range(len(levels)):
            c = int(init_crossed[li].sum())
            by_init[li][key] = [c, init_total]
            if init_crossed[li].any():
                summaries[li].ever_crossed = True
            if c > 0:
                summaries[li].any_forecasts += 1
            if init_total > 0 and c / init_total > 0.5:
                summaries[li].majority_forecasts += 1
            if init_total > 0 and c / init_total > summaries[li].peak_share:
                summaries[li].peak_share = c / init_total
                summaries[li].peak_share_init = key
                summaries[li].peak_crossed = c
                summaries[li].peak_total = init_total

        for ld in np.unique(leads_k):
            sel = leads_k == ld
            total = int(finite[:, sel].any(axis=1).sum())
            if total == 0:
                continue
            lead_crossed = crossed[:, :, sel].any(axis=2)   # [L, M]
            col = str(int(ld))
            for li in range(len(levels)):
                cur = by_lead[li].get(col)
                n = int(lead_crossed[li].sum())
                if cur:
                    cur[0] += n
                    cur[1] += total
                else:
                    by_lead[li][col] = [n, total]

    # Warning time: the earliest initialisation, in issue order, where more than
    # half the members crossed.
    used_inits = [k for k in init_keys if levels and k in by_init[0]]
    for li in range(len(levels)):
        for k in used_inits:
            tally = by_init[li].get(k)
            if not tally or tally[1] == 0 or tally[0] / tally[1] <= 0.5:
                continue
            issued = parse_start_date(k)
            if issued is None:
                continue
            s = summaries[li]
            s.majority_init = k
            s.majority_share = tally[0] / tally[1]
            s.majority_crossed = tally[0]
            s.majority_total = tally[1]
            s.majority_lead_days = js_round((event_start - issued) / DAY_MS)
            break

    reached = [s.level for s in summaries if s.ever_crossed]
    return FloodCheckResult(
        by_initialisation=_assemble(levels, used_inits, by_init),
        by_lead=_assemble(levels, lead_keys, by_lead),
        levels=summaries,
        highest_level_reached=reached[-1] if reached else None,
        peak_forecast=peak_forecast if math.isfinite(peak_forecast) else math.nan,
        peak_forecast_time=peak_forecast_time,
        peak_forecast_init=peak_forecast_init,
        runs_used=runs_used,
        member_forecasts=member_forecasts,
    )


def median_series(run: ForecastRun) -> np.ndarray:
    """Per-timestep ensemble median, ignoring non-finite members."""
    q = np.asarray(run.discharge, dtype="float64")
    if q.size == 0:
        return np.full(np.asarray(run.time).size, math.nan)
    with np.errstate(invalid="ignore"):
        out = np.nanmedian(np.where(np.isfinite(q), q, np.nan), axis=0)
    return np.asarray(out, dtype="float64")


@dataclass
class LeadMedianRow:
    lead: int
    days_covered: int
    max_level: int | None
    max_median: float
    days_above: dict[int, int]


def median_by_lead(
    forecasts: dict[str, ForecastRun],
    sim_rp: dict[int, float],
    event_start: int,
    event_end: int,
    tolerance_days: float = 2,
    max_lead: int = 14,
) -> tuple[list[int], list[LeadMedianRow]]:
    """What the ensemble MEDIAN did, lead day by lead day.

    Counted in days of flood, not timesteps: a day is above a level if the
    median exceeds it at any timestep on that day.
    """
    lo, hi = _window(event_start, event_end, tolerance_days)
    levels = _levels_of(sim_rp)

    per_lead: dict[int, dict[int, float]] = {}
    for key, run in forecasts.items():
        t0 = parse_start_date(key)
        t = np.asarray(run.time, dtype="int64")
        if t0 is None or t.size == 0:
            continue
        med = median_series(run)
        lead = np.where(t == t0, 0, np.ceil((t - t0) / DAY_MS)).astype("int64")
        keep = (t >= lo) & (t <= hi) & (lead >= 0) & (lead <= max_lead) & np.isfinite(med)
        for ms, v, ld in zip(t[keep], med[keep], lead[keep]):
            days = per_lead.setdefault(int(ld), {})
            day = (int(ms) // DAY_MS) * DAY_MS
            if day not in days or v > days[day]:
                days[day] = float(v)

    rows: list[LeadMedianRow] = []
    for ld in range(max_lead + 1):
        days = per_lead.get(ld)
        above = {lv: 0 for lv in levels}
        if not days:
            rows.append(LeadMedianRow(ld, 0, None, math.nan, above))
            continue
        peak = -math.inf
        for v in days.values():
            peak = max(peak, v)
            for lv in levels:
                if v >= sim_rp[lv]:
                    above[lv] += 1
        rows.append(
            LeadMedianRow(ld, len(days), level_of(peak, sim_rp), peak, above)
        )
    return levels, rows
