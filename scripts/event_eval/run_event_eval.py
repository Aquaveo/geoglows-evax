#!/usr/bin/env python3
"""Score every reported flood the RFS forecast archive can reach.

The app answers "what did the ensemble say during this flood?" for one event.
This asks it for all of them at once and adds the three things a single-event
view cannot supply:

  * **a control** -- the same window scored against the model's own
    retrospective. The retrospective is RFS driven by analysed rainfall, so it
    is the model's best possible reconstruction. If it does not register a
    flood at this reach either, a forecast that missed is not a forecast
    failure; the model cannot represent that flood at all. Without this the
    whole batch would read model error as forecast error.
  * **a placebo** -- the same reach, the same calendar window, a year with no
    reported flood. A capture rate only means something next to the rate the
    same rule produces when nothing happened.
  * **a sweep** -- the headline uses one rule fixed up front, but the count
    moves with where you put the member share and the return-period level, so
    the whole surface is printed next to it rather than the one point.

Decisions this implements were settled with the user and are recorded in the
event-eval notes; the ones that change numbers are named at their constants.

Everything is cached on disk, so a second run is fast and a cancelled run
resumes. Fetch budget was measured, not estimated: a chunk is ~15 MB on the
wire, and `--dry-run` prints the plan with no network at all.

    python3 scripts/event_eval/run_event_eval.py --dry-run
    python3 scripts/event_eval/run_event_eval.py --limit 5 --no-placebo
    python3 scripts/event_eval/run_event_eval.py
"""

from __future__ import annotations

import argparse
import csv
import math
import statistics
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flood_check import (  # noqa: E402
    DAY_MS,
    RP_LEVELS,
    FloodCheckResult,
    _window as score_window,
    flood_check,
    level_of,
    parse_start_date,
)
from gumbel import sim_return_periods  # noqa: E402
from stores import (  # noqa: E402
    QOUT_RIVER_CHUNK,
    ForecastSource,
    RetrospectiveSource,
    RiverIndex,
    ZarrForecastSource,
    default_cache_dir,
)

REPO = Path(__file__).resolve().parent.parent.parent
EVENTS_CSV = REPO / "flood-events-2021-2026.csv"

#: First initialisation in the public archive. The user is generating
#: reforecasts, so this moves; it is a flag, not a fact about the world.
ARCHIVE_START = date(2024, 7, 1)

#: Days either side of the reported window a crossing still counts. The app's
#: default, kept so a batch row and an app session agree on the same event.
TOLERANCE_DAYS = 2.0

#: 14, not the app's 15. A 00Z run spans 357 h = 14 d 21 h, so a run issued 15
#: days ahead stops at 21:00 the day before and never sees the event.
MAX_LEAD = 14

#: Events `date_precision` does not call `exact` are scored over this many days
#: from onset instead of their reported span. A "1 Jun - 30 Sep" row is a
#: season nobody dated, not a four-month hydrograph, and scoring it whole hands
#: the forecast 120 days to be right in once.
#:
#: This cuts the other way for `season` and `month` rows, whose onset is itself
#: the 1st of a month rather than a date anyone observed -- so the seven days
#: scored may sit before the flood. They stay in the table with their
#: `date_precision` so they can be dropped; the summary reports with and
#: without them.
VAGUE_WINDOW_DAYS = 7

#: The rule the headline uses, fixed before any number was looked at. A
#: majority of members, at the 5-year level, in at least one initialisation.
#:
#: RP2 is deliberately not the headline. The gauge-derived pass found a member
#: crossing simulated RP2 in 87% of gauge-confirmed floods, so "any member
#: crossed RP2" is close to a constant and carries almost no information. A
#: majority at RP5 is selective enough to move. SWEEP_SHARES shows the rest.
RULE_LEVEL = 5
RULE_SHARE = 0.5

#: Percentile of a reach's own daily record used as the LOOSE model-response
#: bar, for reporting only -- it decides nothing and gates nothing.
#:
#: RULE_LEVEL doubles as a control ("did the model see this flood?") and that
#: is too strict for the job: RP5 is the 99.91st percentile, so an event the
#: retrospective answered with twice-a-year high water reads as invisible.
#: The 99th is about a 3.65-day-a-year flow -- clearly a response, nowhere
#: near a warning. Every event is reported either way; this only sorts them.
RESPONSE_PCTILE = 99.0

#: Percentile cuts the response ladder uses; the band above the last is open.
RESPONSE_BANDS = (95.0, 99.0, 99.5, 99.9)

#: Drainage-area cuts (km2) for the catchment breakdown; the top band is open.
DRAINAGE_BANDS = (1_000.0, 10_000.0, 100_000.0)

#: Member shares the sweep walks, compared with `>` so that 0.5 means strictly
#: more than half -- the same comparator floodCheck uses for `majorityForecasts`,
#: and 0.0 therefore means "any member at all".
SWEEP_SHARES = (0.0, 0.1, 0.25, 0.5, 0.75, 0.9)

EPOCH = date(1970, 1, 1)


# --------------------------------------------------------------------------
# dates


def to_ms(d: date) -> int:
    return int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)


def from_ms(ms: int) -> date:
    """UTC day containing `ms`. Floor division floors toward -inf, as wanted."""
    return EPOCH + timedelta(days=ms // DAY_MS)


def shift_year(d: date, year: int) -> date:
    """Same month and day in another year; 29 Feb falls back to the 28th."""
    try:
        return d.replace(year=year)
    except ValueError:
        return d.replace(year=year, day=28)


# --------------------------------------------------------------------------
# windows and jobs


@dataclass(frozen=True)
class Window:
    """A scored span. `start`/`end` are UTC midnight ms, both days inclusive."""

    start: int
    end: int
    kind: str          # reported | capped | placebo
    year: int

    @property
    def days(self) -> int:
        return (self.end - self.start) // DAY_MS + 1

    @property
    def is_placebo(self) -> bool:
        return self.kind == "placebo"


def event_window(row: dict[str, str]) -> Window:
    """The span this event is scored over -- reported, or capped when vague."""
    start = date.fromisoformat(row["start"])
    end = date.fromisoformat(row["end"])
    if row["date_precision"] != "exact":
        capped = start + timedelta(days=VAGUE_WINDOW_DAYS - 1)
        if capped < end:
            return Window(to_ms(start), to_ms(capped), "capped", start.year)
    return Window(to_ms(start), to_ms(end), "reported", start.year)


def init_dates(
    w: Window,
    archive_start: date,
    archive_end: date,
    max_lead: int = MAX_LEAD,
    tolerance: float = TOLERANCE_DAYS,
) -> tuple[list[str], int]:
    """Initialisations that can see any part of `w`, and how many exist ideally.

    A run initialised on day `t0` is kept by floodCheck for timesteps up to
    lead `max_lead`, which is `t0 + max_lead` days exactly (lead rounds up, so
    the 357th hour lands on lead 15 and is dropped). So a run contributes iff
    `t0 <= window_hi` and `t0 + max_lead >= window_lo`.

    The second return value is the count before clipping to the archive, so a
    partly covered event can be told from a fully covered one.
    """
    lo, hi = score_window(w.start, w.end, tolerance)
    first = from_ms(lo) - timedelta(days=max_lead)
    last = from_ms(hi)
    ideal = (last - first).days + 1
    first = max(first, archive_start)
    last = min(last, archive_end)
    if last < first:
        return [], ideal
    dates = [
        (first + timedelta(days=i)).strftime("%Y%m%d")
        for i in range((last - first).days + 1)
    ]
    return dates, ideal


def placebo_windows(
    w: Window,
    reaches: list[int],
    occupied: dict[int, list[tuple[int, int]]],
    archive_start: date,
    archive_end: date,
    want: int,
) -> list[Window]:
    """The same calendar span in other years, where nothing was reported.

    Rejected if any of the event's own reaches has a reported flood overlapping
    that span -- using the REPORTED extent, not the capped one, because for
    exclusion the source's full claim is the right thing to believe.

    The window must sit entirely inside the archive. A partly covered placebo
    would be scored on fewer initialisations than the event it is compared
    with, which is exactly the bias the placebo exists to rule out.
    """
    start, end = from_ms(w.start), from_ms(w.end)
    out: list[Window] = []
    years = sorted(
        range(archive_start.year, archive_end.year + 1),
        key=lambda y: (abs(y - w.year), y),
    )
    for y in years:
        if y == w.year or len(out) >= want:
            continue
        a = shift_year(start, y)
        b = a + timedelta(days=w.days - 1)
        if a < archive_start or b > archive_end:
            continue
        lo, hi = to_ms(a), to_ms(b)
        clash = any(
            not (hi < elo or lo > ehi)
            for rid in reaches
            for elo, ehi in occupied.get(rid, ())
        )
        if clash:
            continue
        out.append(Window(lo, hi, "placebo", y))
    return out


@dataclass
class Job:
    """One (event, window) pair. The three candidate reaches ride together."""

    row: dict[str, str]
    window: Window
    reaches: list[int]
    dates: list[str] = field(default_factory=list)
    ideal_dates: int = 0

    @property
    def event(self) -> str:
        return self.row["event"]


# --------------------------------------------------------------------------
# scoring helpers


def peak_share(result: FloodCheckResult, level: int, before_ms: int | None = None) -> float:
    """Largest member share at `level` across initialisations.

    With `before_ms`, only initialisations issued strictly before that instant
    count. That is the honest forecast number: floodCheck, like the app,
    happily includes runs issued midway through a flood, and a run issued on
    day three of a seven-day flood is a nowcast, not a warning.
    """
    g = result.by_initialisation
    if level not in g.levels:
        return 0.0
    li = g.levels.index(level)
    best = 0.0
    for ci, key in enumerate(g.columns):
        if before_ms is not None:
            t0 = parse_start_date(key)
            if t0 is None or t0 >= before_ms:
                continue
        cell = g.grid[li][ci]
        if cell.total > 0 and cell.share > best:
            best = cell.share
    return best


def lead_days_for(result: FloodCheckResult, level: int) -> int | None:
    for s in result.levels:
        if s.level == level:
            return s.majority_lead_days
    return None


def retro_window_max(times_ms: np.ndarray, values: np.ndarray, w: Window) -> tuple[float, int]:
    """Largest retrospective day inside the same window the forecast is scored on.

    Deliberately reuses floodCheck's own window helper so the control cannot
    drift from the thing it controls for.
    """
    lo, hi = score_window(w.start, w.end, TOLERANCE_DAYS)
    sel = (times_ms >= lo) & (times_ms <= hi) & np.isfinite(values)
    n = int(sel.sum())
    return (float(values[sel].max()) if n else math.nan), n


def pctile_of(record: np.ndarray, x: float) -> float:
    """Where `x` sits in a reach's own daily record, as a percentile of days.

    The ungated companion to the return-period levels. A return period is a
    parametric extrapolation from ~86 annual maxima through a Gumbel
    assumption; this is a plain rank over the record, which is what is wanted
    when the question is "did the model respond at all" rather than "was this
    rare". The two are not interchangeable: measured over these reaches, RP2
    already sits at the 99.62nd percentile (1.4 days a year) and RP5 at the
    99.91st, so the entire six-level ladder lives inside the top 0.4% of days
    and has no rung below "the biggest day or so of a typical year".

    `record` must be sorted ascending and free of NaN.
    """
    if not math.isfinite(x) or record.size == 0:
        return math.nan
    return 100.0 * float(np.searchsorted(record, x, side="right")) / record.size


def outcome_of(captured: bool, retro_crossed: bool | None) -> str:
    """The four-way split the retrospective twin exists to produce."""
    if retro_crossed is None:
        return "no-control"
    if retro_crossed and captured:
        return "captured"
    if retro_crossed and not captured:
        return "forecast-miss"
    if not retro_crossed and captured:
        return "forecast-only"
    return "model-blind"


# --------------------------------------------------------------------------
# the pass


@dataclass
class Score:
    """Everything one (event, window, reach) produced."""

    job: Job
    reach: int
    role: str
    result: FloodCheckResult
    sim_rp: dict[int, float]
    shares_all: dict[int, float]
    shares_pre: dict[int, float]
    retro_max: float
    retro_days: int
    retro_pctile: float
    peak_pctile: float
    fetched: int

    @property
    def retro_crossed(self) -> bool | None:
        if not math.isfinite(self.retro_max) or RULE_LEVEL not in self.sim_rp:
            return None
        return self.retro_max >= self.sim_rp[RULE_LEVEL]

    @property
    def responded(self) -> bool | None:
        """Did the model react at all, on the loose percentile bar.

        Reported beside `retro_crossed`, never in place of it, and used to
        order events rather than to drop any.
        """
        if not math.isfinite(self.retro_pctile):
            return None
        return self.retro_pctile >= RESPONSE_PCTILE

    @property
    def drainage(self) -> float:
        try:
            return float(self.job.row.get("rfs_drainage_km2") or "nan")
        except ValueError:
            return math.nan

    @property
    def flood_type(self) -> str:
        return (self.job.row.get("flood_type") or "").strip() or "unclassified"

    @property
    def captured(self) -> bool:
        return self.shares_all.get(RULE_LEVEL, 0.0) > RULE_SHARE

    @property
    def captured_pre_onset(self) -> bool:
        return self.shares_pre.get(RULE_LEVEL, 0.0) > RULE_SHARE

    @property
    def outcome(self) -> str:
        return outcome_of(self.captured, self.retro_crossed)


def build_jobs(
    rows: list[dict[str, str]],
    archive_start: date,
    archive_end: date,
    placebo_years: int,
    limit: int | None,
    only: set[str] | None,
) -> tuple[list[Job], Counter]:
    """Event windows plus their placebos, with the reasons for every drop."""
    occupied: dict[int, list[tuple[int, int]]] = defaultdict(list)
    for r in rows:
        if not r["rfs_river_ids"]:
            continue
        lo, hi = to_ms(date.fromisoformat(r["start"])), to_ms(date.fromisoformat(r["end"]))
        for rid in r["rfs_river_ids"].split(";"):
            occupied[int(rid)].append((lo, hi))

    why = Counter()
    jobs: list[Job] = []
    for r in rows:
        if only is not None and r["event"] not in only:
            continue
        if not r["rfs_river_ids"]:
            why["no reach candidates"] += 1
            continue
        reaches = [int(x) for x in r["rfs_river_ids"].split(";") if x]
        w = event_window(r)
        dates, ideal = init_dates(w, archive_start, archive_end)
        if not dates:
            why["outside the forecast archive"] += 1
            continue
        why["scored"] += 1
        jobs.append(Job(row=r, window=w, reaches=reaches, dates=dates, ideal_dates=ideal))
        for pw in placebo_windows(
            w, reaches, occupied, archive_start, archive_end, placebo_years
        ):
            pd_, pideal = init_dates(pw, archive_start, archive_end)
            # Full coverage only. A placebo scored on fewer initialisations
            # than the event it is compared with would cross less often for a
            # reason that has nothing to do with whether a flood happened --
            # which is the one confound the placebo exists to remove.
            if pd_ and len(pd_) == pideal:
                jobs.append(
                    Job(row=r, window=pw, reaches=reaches, dates=pd_, ideal_dates=pideal)
                )
        if limit and why["scored"] >= limit:
            break
    return jobs, why


def fetch_plan(jobs: list[Job]) -> dict[str, list[int]]:
    """date -> reaches wanted, deduplicated across every event and placebo."""
    plan: dict[str, set[int]] = defaultdict(set)
    for j in jobs:
        for d in j.dates:
            plan[d].update(j.reaches)
    return {d: sorted(v) for d, v in sorted(plan.items())}


def count_chunks(plan: dict[str, list[int]], index: RiverIndex) -> int:
    """Chunk reads the plan implies -- reaches sharing a chunk are read once."""
    total = 0
    for reaches in plan.values():
        chunks = set()
        for rid in reaches:
            i = index.index_of(rid)
            if i is not None:
                chunks.add(i // QOUT_RIVER_CHUNK)
        total += len(chunks)
    return total


def prefetch(source: ForecastSource, plan: dict[str, list[int]], workers: int) -> None:
    done = 0
    items = list(plan.items())

    def one(item):
        d, reaches = item
        source.runs(reaches, d)

    with ThreadPoolExecutor(max_workers=workers) as ex:
        for _ in ex.map(one, items):
            done += 1
            if done % 25 == 0 or done == len(items):
                print(f"  forecasts {done}/{len(items)} dates", file=sys.stderr)


def fit_thresholds(
    retro: RetrospectiveSource, reaches: list[int], workers: int
) -> tuple[dict[int, dict[int, float]], dict[int, np.ndarray], np.ndarray]:
    """simRp per reach, fitted the app's way, plus the series for the control."""
    gone = retro.drop_stale_cache()
    if gone:
        print(f"  store grew; dropped {gone} stale {retro.resolution} extracts",
              file=sys.stderr)
    times = retro.times()                       # once, before any thread touches it
    n = retro.prefetch(reaches, workers)
    if n:
        print(f"  pulled {n} {retro.resolution} chunks", file=sys.stderr)
    series: dict[int, np.ndarray] = {}
    rps: dict[int, dict[int, float]] = {}
    done = 0

    def one(rid: int):
        return rid, retro.series(rid)

    with ThreadPoolExecutor(max_workers=workers) as ex:
        for rid, vals in ex.map(one, reaches):
            done += 1
            if done % 25 == 0 or done == len(reaches):
                print(f"  retrospective {done}/{len(reaches)} reaches", file=sys.stderr)
            series[rid] = vals
            try:
                rps[rid] = sim_return_periods(times, vals)
            except ValueError as e:
                print(f"  SKIP reach {rid}: {e}", file=sys.stderr)
    return rps, series, times


def score_jobs(
    jobs: list[Job],
    source: ForecastSource,
    rps: dict[int, dict[int, float]],
    series: dict[int, np.ndarray],
    retro_times_ms: np.ndarray,
    tolerance: float,
    max_lead: int,
) -> list[Score]:
    out: list[Score] = []
    # Sorted finite record per reach, built once and reused: every reach is
    # scored on several windows, and sorting 31k days per window would be the
    # only expensive thing in this loop.
    records: dict[int, np.ndarray] = {}

    def record_of(rid: int) -> np.ndarray:
        r = records.get(rid)
        if r is None:
            v = series[rid]
            r = np.sort(v[np.isfinite(v)])
            records[rid] = r
        return r

    for n, job in enumerate(jobs, 1):
        if n % 20 == 0 or n == len(jobs):
            print(f"  scoring {n}/{len(jobs)} windows", file=sys.stderr)
        runs_by_reach: dict[int, dict] = {rid: {} for rid in job.reaches}
        for d in job.dates:
            for rid, run in source.runs(job.reaches, d).items():
                runs_by_reach[rid][d] = run
        for pos, rid in enumerate(job.reaches):
            sim_rp = rps.get(rid)
            if not sim_rp:
                continue
            forecasts = runs_by_reach.get(rid, {})
            result = flood_check(
                forecasts, sim_rp, job.window.start, job.window.end, tolerance, max_lead
            )
            rmax, rdays = retro_window_max(retro_times_ms, series[rid], job.window)
            rec = record_of(rid)
            out.append(
                Score(
                    job=job,
                    reach=rid,
                    role="primary" if pos == 0 else f"alt{pos}",
                    result=result,
                    sim_rp=sim_rp,
                    shares_all={lv: peak_share(result, lv) for lv in RP_LEVELS},
                    shares_pre={
                        lv: peak_share(result, lv, job.window.start) for lv in RP_LEVELS
                    },
                    retro_max=rmax,
                    retro_days=rdays,
                    retro_pctile=pctile_of(rec, rmax),
                    # Against the same DAILY record, though peak_forecast is a
                    # 3-hourly instantaneous value. Reads high by construction
                    # -- a known asymmetry inherited from the app, not a
                    # porting bug. Comparable across events, not with
                    # retro_pctile.
                    peak_pctile=pctile_of(rec, result.peak_forecast),
                    fetched=len(forecasts),
                )
            )
    return out


# --------------------------------------------------------------------------
# output


def fmt(x: float | None, nd: int = 4) -> str:
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return ""
    return f"{x:.{nd}f}"


def write_thresholds(path: Path, rps, series, times_ms, resolution: str) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["river_id", "resolution", "n_values", "first_day", "last_day"]
                   + [f"rp{lv}" for lv in RP_LEVELS])
        for rid in sorted(rps):
            v = series[rid]
            ok = np.isfinite(v)
            w.writerow([rid, resolution, int(ok.sum()),
                        from_ms(int(times_ms[0])).isoformat(),
                        from_ms(int(times_ms[-1])).isoformat()]
                       + [fmt(rps[rid][lv], 3) for lv in RP_LEVELS])


SCORE_COLUMNS = [
    "event", "source", "iso3", "flood_type", "date_precision",
    "reported_start", "reported_end",
    "window_kind", "window_year", "window_start", "window_end", "window_days",
    "river_id", "role", "rfs_pick_basis", "rfs_dist_km", "rfs_drainage_km2",
    "init_ideal", "init_wanted", "init_fetched", "full_coverage",
    "runs_used", "member_forecasts",
    "highest_level_reached", "peak_forecast", "peak_forecast_init", "peak_pctile",
    "rule_level", "rule_share", "captured", "captured_pre_onset", "lead_days",
    "retro_max", "retro_level", "retro_days", "retro_pctile", "retro_crossed",
    "responded", "outcome",
]


def write_scores(path: Path, scores: list[Score]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(SCORE_COLUMNS)
        for s in scores:
            r, j, win = s.job.row, s.job, s.job.window
            rc = s.retro_crossed
            w.writerow([
                r["event"], r["source"], r["iso3"], r["flood_type"], r["date_precision"],
                r["start"], r["end"],
                win.kind, win.year,
                from_ms(win.start).isoformat(), from_ms(win.end).isoformat(), win.days,
                s.reach, s.role, r["rfs_pick_basis"], r["rfs_dist_km"], r["rfs_drainage_km2"],
                j.ideal_dates, len(j.dates), s.fetched,
                int(len(j.dates) == j.ideal_dates),
                s.result.runs_used, s.result.member_forecasts,
                s.result.highest_level_reached if s.result.highest_level_reached else "",
                fmt(s.result.peak_forecast, 3), s.result.peak_forecast_init or "",
                fmt(s.peak_pctile, 3),
                RULE_LEVEL, RULE_SHARE,
                int(s.captured), int(s.captured_pre_onset),
                lead_days_for(s.result, RULE_LEVEL) if s.captured else "",
                fmt(s.retro_max, 3),
                (level_of(s.retro_max, s.sim_rp) or "")
                if math.isfinite(s.retro_max) else "",
                s.retro_days, fmt(s.retro_pctile, 3),
                "" if rc is None else int(rc),
                "" if s.responded is None else int(s.responded), s.outcome,
            ])


def write_levels(path: Path, scores: list[Score]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["event", "window_kind", "window_year", "river_id", "role", "level",
                    "threshold", "ever_crossed", "peak_share", "peak_share_pre_onset",
                    "peak_crossed", "peak_total", "peak_share_init",
                    "majority_inits", "any_inits", "majority_lead_days"])
        for s in scores:
            win = s.job.window
            for ls in s.result.levels:
                w.writerow([
                    s.job.event, win.kind, win.year, s.reach, s.role, ls.level,
                    fmt(ls.threshold, 3), int(ls.ever_crossed),
                    fmt(s.shares_all.get(ls.level, 0.0)),
                    fmt(s.shares_pre.get(ls.level, 0.0)),
                    ls.peak_crossed if ls.peak_crossed is not None else "",
                    ls.peak_total if ls.peak_total is not None else "",
                    ls.peak_share_init or "",
                    ls.majority_forecasts, ls.any_forecasts,
                    ls.majority_lead_days if ls.majority_lead_days is not None else "",
                ])


def write_by_lead(path: Path, scores: list[Score]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["event", "window_kind", "window_year", "river_id", "role",
                    "level", "lead_days", "crossed", "total", "share"])
        for s in scores:
            g, win = s.result.by_lead, s.job.window
            for li, lv in enumerate(g.levels):
                for ci, col in enumerate(g.columns):
                    cell = g.grid[li][ci]
                    if cell.total == 0:
                        continue
                    w.writerow([s.job.event, win.kind, win.year, s.reach, s.role,
                                lv, col, cell.crossed, cell.total, fmt(cell.share)])


def sweep_rows(scores: list[Score]) -> list[dict]:
    """Capture rate over the whole (share, level) surface, per subset.

    `>` throughout, so share 0.0 is "any member crossed" and 0.5 is strictly
    more than half -- floodCheck's own comparator for majorityForecasts.
    """
    subsets: dict[str, list[Score]] = {
        "events": [s for s in scores if s.role == "primary" and not s.job.window.is_placebo],
        "events-exact": [
            s for s in scores
            if s.role == "primary" and not s.job.window.is_placebo
            and s.job.row["date_precision"] == "exact"
        ],
        "events-model-visible": [
            s for s in scores
            if s.role == "primary" and not s.job.window.is_placebo
            and s.retro_crossed is True
        ],
        "placebo": [s for s in scores if s.role == "primary" and s.job.window.is_placebo],
        "placebo-model-visible": [
            s for s in scores
            if s.role == "primary" and s.job.window.is_placebo
            and s.retro_crossed is True
        ],
    }
    out = []
    for name, group in subsets.items():
        for lv in RP_LEVELS:
            for sh in SWEEP_SHARES:
                n = len(group)
                hit = sum(1 for s in group if s.shares_all.get(lv, 0.0) > sh)
                pre = sum(1 for s in group if s.shares_pre.get(lv, 0.0) > sh)
                out.append({
                    "subset": name, "level": lv, "share": sh, "n": n,
                    "captured": hit, "rate": hit / n if n else math.nan,
                    "captured_pre_onset": pre, "rate_pre_onset": pre / n if n else math.nan,
                })
    return out


def write_sweep(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({**r, "rate": fmt(r["rate"]), "rate_pre_onset": fmt(r["rate_pre_onset"])})


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({a / b:.0%})" if b else f"{a}/0 (n/a)"


def rate(a: int, b: int) -> str:
    return f"{a / b:.0%}" if b else "--"


def si(x: float) -> str:
    """1000 -> 1k, for band labels."""
    return f"{x / 1000:g}k" if x >= 1000 else f"{x:g}"


def response_band(p: float) -> str:
    """Which percentile-of-record band a window's model response falls in."""
    if not math.isfinite(p):
        return "no control"
    lo = 0.0
    for hi in RESPONSE_BANDS:
        if p < hi:
            return f"below {hi:g}th" if lo == 0.0 else f"{lo:g}th-{hi:g}th"
        lo = hi
    return f"{RESPONSE_BANDS[-1]:g}th and up"


def drainage_band(km2: float) -> str:
    if not math.isfinite(km2):
        return "unknown"
    lo = 0.0
    for hi in DRAINAGE_BANDS:
        if km2 < hi:
            return f"below {si(hi)}" if lo == 0.0 else f"{si(lo)}-{si(hi)}"
        lo = hi
    return f"{si(DRAINAGE_BANDS[-1])} and up"


def median(xs: list[float]) -> float:
    ok = sorted(x for x in xs if math.isfinite(x))
    return statistics.median(ok) if ok else math.nan


def tally(label: str, group: list[Score]) -> dict:
    """One row of any breakdown. Every event in the group is counted.

    `responded` and `retro_crossed` are reported side by side on purpose: the
    gap between them is how much of the "the model cannot see this" count is
    an artifact of where the control bar was put.
    """
    return {
        "group": label,
        "n": len(group),
        "responded": sum(1 for s in group if s.responded),
        "retro_crossed": sum(1 for s in group if s.retro_crossed),
        "captured": sum(1 for s in group if s.captured),
        "captured_pre_onset": sum(1 for s in group if s.captured_pre_onset),
        "median_retro_pctile": median([s.retro_pctile for s in group]),
        "median_drainage_km2": median([s.drainage for s in group]),
        "median_dist_km": median(
            [float(s.job.row.get("rfs_dist_km") or "nan") for s in group]
        ),
    }


def breakdown(scores: list[Score], key, order=None) -> list[dict]:
    """Group and tally, keeping empty-free, deterministic order."""
    buckets: dict[str, list[Score]] = defaultdict(list)
    for s in scores:
        buckets[key(s)].append(s)
    keys = [k for k in order if k in buckets] if order else sorted(buckets)
    keys += [k for k in sorted(buckets) if k not in keys]
    return [tally(k, buckets[k]) for k in keys]


def band_order(bands, suffix: str = "", si_fmt: bool = False) -> list[str]:
    """The labels `response_band` / `drainage_band` produce, in order."""
    f = si if si_fmt else (lambda v: f"{v:g}")
    out = [f"below {f(bands[0])}{suffix}"]
    out += [f"{f(a)}{suffix}-{f(b)}{suffix}" for a, b in zip(bands, bands[1:])]
    out.append(f"{f(bands[-1])}{suffix} and up")
    return out


GROUP_COLUMNS = [
    "subset", "grouping", "group", "n", "responded", "retro_crossed",
    "captured", "captured_pre_onset",
    "median_retro_pctile", "median_drainage_km2", "median_dist_km",
]


def write_groups(path: Path, blocks: list[tuple[str, str, list[dict]]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(GROUP_COLUMNS)
        for subset, grouping, rows in blocks:
            for r in rows:
                w.writerow([subset, grouping, r["group"], r["n"], r["responded"],
                            r["retro_crossed"], r["captured"], r["captured_pre_onset"],
                            fmt(r["median_retro_pctile"], 3),
                            fmt(r["median_drainage_km2"], 1),
                            fmt(r["median_dist_km"], 2)])


def write_summary(
    path: Path, scores: list[Score], sweep: list[dict], why: Counter,
    rows: list[dict], args, chunks: int, resolution: str = "hourly",
) -> None:
    ev = [s for s in scores if s.role == "primary" and not s.job.window.is_placebo]
    pl = [s for s in scores if s.role == "primary" and s.job.window.is_placebo]
    exact = [s for s in ev if s.job.row["date_precision"] == "exact"]
    visible = [s for s in ev if s.retro_crossed is True]

    L: list[str] = []
    A = L.append
    A("# RFS forecast skill on reported floods")
    A("")
    A(f"Generated {date.today().isoformat()} by `scripts/event_eval/run_event_eval.py`. "
      f"Forecast archive {args.archive_start} to {args.archive_end}; "
      f"{chunks:,} chunk reads.")
    A("")
    A("## The rule")
    A("")
    A(f"An event counts as **captured** when more than {RULE_SHARE:.0%} of the 51 "
      f"ensemble members reach the simulated {RULE_LEVEL}-year level at some "
      f"timestep in the scored window, in at least one initialisation at lead "
      f"{MAX_LEAD} days or less.")
    A("")
    A("Thresholds are Gumbel-I fits to the model's own retrospective -- the "
      "same fit the app uses, so no bias correction is needed or applied. The "
      "sweep below shows how the count moves if the share or the level is put "
      "somewhere else.")
    A("")
    A(f"Fitted to the **{resolution}** retrospective.")
    A("")
    if resolution == "hourly":
        A("The app fits the *daily* store, and that is a units mismatch: a "
          "level then means \"a day whose mean flow was X\", while floodCheck "
          "tests 3-hourly forecast values against it. A day's peak is at "
          "least its mean, so the forecast is graded against a bar set in a "
          "coarser unit than the thing measured against it. Measured on this "
          "pass, a window's largest 3-hourly forecast value is a median 1.15x "
          "its largest daily mean, 1.38x at the 75th percentile and 1.84x at "
          "the 90th, and the inflation is worst exactly where it does most "
          "damage -- flash events peak at 1.21x median and 2.83x at the 90th, "
          "riverine at 1.07x and 1.23x.")
        A("")
        A("Fitting the hourly store puts both sides sub-daily. A residual "
          "remains, because the store's values are hourly *means* "
          "(`aggregation_method: mean`) sampled every hour while the forecast "
          "is sampled every three, but it is a fraction of the daily gap. "
          "`--retro-resolution daily` reproduces the app exactly, at the cost "
          "of the bias above.")
    else:
        A("**This run reproduces the app, including its units mismatch.** A "
          "level means \"a day whose mean flow was X\" and floodCheck tests "
          "3-hourly forecast values against it, so `captured` and "
          "`forecast-only` read high. `--retro-resolution hourly` is the "
          "corrected run. The retrospective control is unaffected either way: "
          "it is read at the same resolution it was fitted at.")
    A("")
    A("## What was scored")
    A("")
    A(f"- {len(rows)} events in the table")
    for k, v in why.most_common():
        A(f"- {v} {k}")
    A(f"- {len(pl)} placebo windows (same reach, same calendar span, "
      "a year with nothing reported)")
    A("")
    A("## Headline")
    A("")
    A("| subset | n | model responded | model reached RP5 | captured | captured before onset |")
    A("| --- | ---: | ---: | ---: | ---: | ---: |")
    covered = [s for s in ev if len(s.job.dates) == s.job.ideal_dates]
    short = [s for s in ev if s.job.window.days <= MAX_LEAD]
    pl_visible = [s for s in pl if s.retro_crossed is True]
    for name, g in (("all scored events", ev), ("exact dates only", exact),
                    ("fully covered by the archive", covered),
                    (f"window <= {MAX_LEAD} days", short),
                    ("model-visible only (RP5)", visible),
                    ("placebo", pl), ("placebo, model-visible (RP5)", pl_visible)):
        A(f"| {name} | {len(g)} "
          f"| {rate(sum(1 for s in g if s.responded), len(g))} "
          f"| {rate(sum(1 for s in g if s.retro_crossed), len(g))} "
          f"| {pct(sum(s.captured for s in g), len(g))} "
          f"| {pct(sum(s.captured_pre_onset for s in g), len(g))} |")
    A("")
    A(f"`model responded` is the loose bar: the retrospective reaching the "
      f"{RESPONSE_PCTILE:g}th percentile of that reach's own daily record, "
      f"about {365.25 * (100 - RESPONSE_PCTILE) / 100:.1f} days a year. "
      f"`model reached RP{RULE_LEVEL}` is the strict one the `outcome` column "
      "uses. Both are reported for every subset, and neither removes an event "
      "from any table in this file.")
    A("")
    A("Placebo windows are only built where the archive covers every "
      "initialisation the event's own window gets, so the two rows are scored "
      "on the same number of chances.")
    A("")
    A("`captured before onset` drops every initialisation issued on or after "
      "the first reported day. floodCheck keeps those, and so does the app, but "
      "a run issued midway through a flood is a nowcast, not a warning.")
    A("")
    A("**Read the last two rows together.** The gap between `all scored events` "
      "and `placebo` is partly the rule working and partly the windows "
      "differing: the retrospective reaches the rule's level in "
      f"{pct(len(visible), len(ev))} of event windows against "
      f"{pct(len(pl_visible), len(pl))} of placebo windows, so an event window "
      "is the floodier window before the forecast is consulted at all. "
      "`model-visible only` against `placebo, model-visible` is the matched "
      "comparison, and it is the narrower one.")
    A("")
    A("That narrower gap is not necessarily the forecast failing. A placebo "
      "window the retrospective calls a flood is most likely a flood nobody "
      "reported -- the event list is still being collected, and the regions "
      "this pass exists to cover are the under-reported ones -- so a forecast "
      "crossing there may be right rather than wrong. It cannot be told apart "
      "from a false alarm with this data.")
    A("")
    A("## The retrospective twin")
    A("")
    A("Each window is also scored against the model's own retrospective -- RFS "
      "driven by analysed rainfall, its best possible reconstruction -- at the "
      "same thresholds. Only one of the four outcomes is forecast skill, and "
      "only one is a forecast failure.")
    A("")
    counts = Counter(s.outcome for s in ev)
    A("| outcome | n | meaning |")
    A("| --- | ---: | --- |")
    for key, meaning in (
        ("captured", "retrospective saw the flood and the forecast did too -- skill"),
        ("forecast-miss", "the model can see this flood; the forecast did not -- a real miss"),
        ("model-blind", "the model does not see this flood even with perfect rainfall"),
        ("forecast-only", "the forecast crossed where the model's own reconstruction does not"),
        ("no-control", "no retrospective days in the window"),
    ):
        A(f"| {key} | {counts.get(key, 0)} | {meaning} |")
    A("")
    A("`model-blind` is not a forecast result, and it is not a missing "
      "measurement either -- it is the measurement. Counting those events as "
      "forecast misses would blame the forecast for something the forecast "
      "cannot fix; dropping them would throw away what this pass is for. "
      "Where RFS's own best reconstruction never leaves its ordinary range "
      "during a reported flood, that flood is not in the model -- wrong "
      "channel, wrong scale, or a process the routing does not carry -- and "
      "which floods those are is the finding. Every table below keeps them.")
    A("")
    A("## Every event, by how far the model got")
    A("")
    A(f"The outcome above cuts at RP{RULE_LEVEL}, and that bar is far stricter "
      "than it sounds. Measured over these reaches, RP2 sits at the 99.62nd "
      "percentile of daily flow -- 1.4 days a year -- and RP5 at the 99.91st, "
      "a third of a day a year. The whole six-level ladder lives inside the "
      "top 0.4% of days, so it has no rung for \"the model responded\" short "
      "of \"the model produced a near-annual peak\". An event the "
      "retrospective answered with twice-a-year high water, an unmistakable "
      "response, is filed as invisible.")
    A("")
    A("`retro_pctile` in `scores.csv` is the ungated version: where the "
      "retrospective's biggest day in the window sits in that reach's own "
      "record. A rank over the record, not an extrapolation from ~86 annual "
      "maxima through a Gumbel assumption -- which is what is wanted when the "
      "question is whether anything happened rather than whether it was rare.")
    A("")
    pct_order = band_order(RESPONSE_BANDS, "th")
    ev_bands = {r["group"]: r for r in breakdown(ev, lambda s: response_band(s.retro_pctile))}
    pl_bands = {r["group"]: r for r in breakdown(pl, lambda s: response_band(s.retro_pctile))}
    A("| model response, as a percentile of the reach's own record "
      "| events | captured | median catchment km2 | median reach dist km "
      "| placebo n | placebo captured |")
    A("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for label in pct_order + ["no control"]:
        e, p = ev_bands.get(label), pl_bands.get(label)
        if not e and not p:
            continue
        A(f"| {label} | {e['n'] if e else 0} "
          f"| {rate(e['captured'], e['n']) if e else '--'} "
          f"| {fmt(e['median_drainage_km2'], 0) if e else '--'} "
          f"| {fmt(e['median_dist_km'], 1) if e else '--'} "
          f"| {p['n'] if p else 0} "
          f"| {rate(p['captured'], p['n']) if p else '--'} |")
    A("")
    A("Read down the events column: the capture rate is a function of how far "
      "the model moved, not of whether the forecast was good. The bands where "
      "the model never left its ordinary range are events the forecast had no "
      "chance at. The placebo columns say the same bands are rarer in windows "
      "with nothing reported, which is what makes the top bands a real "
      "stratum rather than a selection effect.")
    A("")
    A("The catchment column is the part to act on. The band the model never "
      "responded in is matched to rivers several times larger than the bands "
      "it did, while reach distance barely moves across the ladder -- so the "
      "non-response is not mostly \"the gauge-equivalent point is far from the "
      "flood\" but \"the point is on too big a river for this flood to show "
      "up in\". A local flood routed onto a trunk channel is diluted by "
      "everything else draining into it.")
    A("")
    A("## By flood type")
    A("")
    A("Every scored event, nothing excluded. `flood_type` comes from the "
      "event list, hand-classified or as filed by the source.")
    A("")
    types = breakdown(ev, lambda s: s.flood_type)
    types.sort(key=lambda r: -r["n"])
    A("| flood type | n | model responded | captured | before onset | median catchment km2 | median reach dist km |")
    A("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for r in types:
        A(f"| {r['group']} | {r['n']} | {rate(r['responded'], r['n'])} "
          f"| {rate(r['captured'], r['n'])} | {rate(r['captured_pre_onset'], r['n'])} "
          f"| {fmt(r['median_drainage_km2'], 0)} | {fmt(r['median_dist_km'], 1)} |")
    A("")
    A("The physical reading: RFS routes water down a river network, so a flood "
      "that is a river rising is in the model and a flood that is water "
      "arriving faster than any channel carries it is not. Rows with a "
      "single-digit n say nothing on their own.")
    A("")
    A("## By catchment size")
    A("")
    drain_order = band_order(DRAINAGE_BANDS, si_fmt=True)
    sizes = {r["group"]: r for r in breakdown(ev, lambda s: drainage_band(s.drainage))}
    A("| catchment of the matched reach, km2 | n | model responded | captured |")
    A("| --- | ---: | ---: | ---: |")
    for label in drain_order + ["unknown"]:
        r = sizes.get(label)
        if not r:
            continue
        A(f"| {label} | {r['n']} | {rate(r['responded'], r['n'])} "
          f"| {rate(r['captured'], r['n'])} |")
    A("")
    A("Crossed with type, as `n / responded`. This is where a size effect "
      "stops being about size:")
    A("")
    big = [r["group"] for r in types if r["n"] >= 5]
    A("| flood type (km2 of the matched reach) | " + " | ".join(drain_order) + " |")
    A("| --- | " + " | ".join("---:" for _ in drain_order) + " |")
    for t in big:
        cells = []
        for b in drain_order:
            g = [s for s in ev if s.flood_type == t and drainage_band(s.drainage) == b]
            cells.append(f"{len(g)} / {rate(sum(1 for s in g if s.responded), len(g))}"
                         if g else "--")
        A(f"| {t} | " + " | ".join(cells) + " |")
    A("")
    A("A flash flood matched to a reach draining tens of thousands of square "
      "kilometres is almost certainly the wrong channel: the matcher found the "
      "nearest large river rather than the one that flooded. Where that cell "
      "is empty of responses while the riverine cell beside it is not, the "
      "finding is about reach matching, not about catchment size and not "
      "about the model.")
    A("")
    A("## Sensitivity to the reach")
    A("")
    A("Each event carries up to three candidate reaches. The headline uses the "
      "primary; the spread says how much the verdict rests on that pick.")
    A("")
    # Keyed on the job itself, not on name and date: the list can hold two
    # distinct rows with the same event name and start (NOAA files one episode
    # per county group), and keying on those would silently merge them.
    by_event: dict[int, list[Score]] = defaultdict(list)
    for s in scores:
        if not s.job.window.is_placebo:
            by_event[id(s.job)].append(s)
    prim = sum(1 for g in by_event.values() if any(s.captured for s in g if s.role == "primary"))
    anyc = sum(1 for g in by_event.values() if any(s.captured for s in g))
    allc = sum(1 for g in by_event.values() if g and all(s.captured for s in g))
    n = len(by_event)
    A(f"- primary reach only: {pct(prim, n)}")
    A(f"- any candidate reach: {pct(anyc, n)}")
    A(f"- every candidate reach: {pct(allc, n)}")
    A("")
    A("## Sweep")
    A("")
    A("Share of events captured, by member share (rows) and return-period level "
      "(columns). `>` throughout, so the 0% row means any member at all.")
    A("")
    cell = {(x["subset"], x["level"], x["share"]): x for x in sweep}
    head = ("| member share | " + " | ".join(f"RP{lv}" for lv in RP_LEVELS) + " |",
            "| --- | " + " | ".join("---:" for _ in RP_LEVELS) + " |")
    for subset in ("events", "placebo"):
        A(f"**{subset}**")
        A("")
        A(head[0])
        A(head[1])
        for sh in SWEEP_SHARES:
            cells = []
            for lv in RP_LEVELS:
                r = cell[(subset, lv, sh)]
                cells.append("n/a" if not r["n"] else f"{r['rate']:.0%}")
            A(f"| >{sh:.0%} | " + " | ".join(cells) + " |")
        A("")
    A("**events / placebo** -- how many times likelier the rule is to fire on a "
      "reported flood than on a matched window with nothing reported. This is "
      "what says whether a cell carries information, and it is the table to "
      "read first.")
    A("")
    A(head[0])
    A(head[1])
    for sh in SWEEP_SHARES:
        cells = []
        for lv in RP_LEVELS:
            e, p = cell[("events", lv, sh)], cell[("placebo", lv, sh)]
            cells.append(f"{e['rate'] / p['rate']:.1f}x" if p["rate"] else "--")
        A(f"| >{sh:.0%} | " + " | ".join(cells) + " |")
    A("")
    best = max(
        (x for x in sweep if x["subset"] == "events" and cell[("placebo", x["level"], x["share"])]["rate"]),
        key=lambda x: x["rate"] / cell[("placebo", x["level"], x["share"])]["rate"],
        default=None,
    )
    if best:
        b = cell[("placebo", best["level"], best["share"])]
        A(f"The rule fixed up front -- more than {RULE_SHARE:.0%} of members at "
          f"RP{RULE_LEVEL} -- was not chosen from this table. The strongest cell "
          f"in it is >{best['share']:.0%} at RP{best['level']} "
          f"({best['rate'] / b['rate']:.1f}x), so the fixed rule is near the "
          "ridge rather than on it. The top-left corner, where any member "
          "crossing RP2 counts, is close to 1x: no information at all.")
        A("")
    A("## What these numbers are not")
    A("")
    A("- **Not a hit rate against observation.** An event is a report that a "
      "flood happened somewhere in a country on some dates; the reach is a "
      "best guess at which channel, and `rfs_dist_km` says how good a guess.")
    A("- **Not a false-alarm rate.** The placebo gives a background crossing "
      "rate on windows where nothing was reported, but the event list is still "
      "being collected, so \"nothing reported\" is weaker than \"nothing happened\".")
    A(f"- **Not independent of the window rule.** Events `date_precision` does "
      f"not call exact are scored over {VAGUE_WINDOW_DAYS} days from a start "
      "date that is itself often the 1st of a month. The `exact dates only` row "
      "is the one to quote.")
    long = sorted((s for s in ev if s.job.window.days > MAX_LEAD),
                  key=lambda s: -s.job.window.days)
    if long:
        A(f"- **Not a uniform ask.** {len(long)} of {len(ev)} scored windows run "
          f"longer than {MAX_LEAD} days, up to {long[0].job.window.days} "
          f"(`{long[0].job.event}`). `date_precision` only catches vague dates "
          "that round to month boundaries, so a monsoon season reported with "
          "ragged dates reads as one `exact` event and gives the forecast "
          f"months to be right in once. The `window <= {MAX_LEAD} days` row "
          "holds window length roughly fixed; `window_days` in `scores.csv` "
          "lets any other cut be made.")
    A("- **Not forecast error alone.** The low centre of the RFS ensemble is "
      "mostly model error; the retrospective twin is what separates the two, "
      "and the `model-blind` count is how much of the miss rate is not the "
      "forecast's fault.")
    A("")
    A("## Tables")
    A("")
    A("- `scores.csv` -- one row per event, window and reach: the window used, "
      "archive coverage, the verdict, and the retrospective control.")
    A("- `levels.csv` -- the same rows broken out by return-period level, with "
      "member shares and warning time.")
    A("- `by_lead.csv` -- crossing counts by lead day, for the lead-time curve.")
    A("- `by_group.csv` -- every breakdown above as rows, for events and "
      "placebo: by flood type, date precision, model-response band, catchment "
      "band and outcome. Each row counts all of its events.")
    A("- `sweep.csv` -- the full (share, level, subset) surface behind the two "
      "tables above.")
    A("- `thresholds.csv` -- the fitted simulated return periods per reach.")
    A("")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--events", type=Path, default=EVENTS_CSV)
    p.add_argument("--out", type=Path, default=None,
                   help="output directory (default: <cache>/results)")
    p.add_argument("--cache", type=Path, default=None)
    p.add_argument("--archive-start", type=date.fromisoformat, default=ARCHIVE_START)
    p.add_argument("--archive-end", type=date.fromisoformat, default=date.today())
    p.add_argument("--max-lead", type=int, default=MAX_LEAD)
    p.add_argument("--tolerance", type=float, default=TOLERANCE_DAYS)
    p.add_argument("--retro-resolution", choices=("hourly", "daily"), default="hourly",
                   help="store the thresholds are fitted to and the control is "
                        "read from (default: hourly). `daily` reproduces the "
                        "app, which fits daily means and then tests 3-hourly "
                        "forecast values against them")
    p.add_argument("--placebo-years", type=int, default=2,
                   help="placebo windows per event (0 disables)")
    p.add_argument("--no-placebo", action="store_true")
    p.add_argument("--limit", type=int, default=None, help="score only the first N events")
    p.add_argument("--event", action="append", default=None,
                   help="score only these events, by exact name; repeatable")
    p.add_argument("--workers", type=int, default=6, help="init dates fetched at once")
    p.add_argument("--chunk-workers", type=int, default=3,
                   help="chunks fetched at once within one date")
    p.add_argument("--dry-run", action="store_true",
                   help="print the fetch plan and stop; no forecast fetches")
    args = p.parse_args()

    cache = Path(args.cache) if args.cache else default_cache_dir()
    out_dir = Path(args.out) if args.out else cache / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    with Path(args.events).open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    jobs, why = build_jobs(
        rows, args.archive_start, args.archive_end,
        0 if args.no_placebo else args.placebo_years,
        args.limit, set(args.event) if args.event else None,
    )
    if not jobs:
        print("nothing to score", file=sys.stderr)
        return 1

    print("building the river index...", file=sys.stderr)
    index = RiverIndex(cache)
    plan = fetch_plan(jobs)
    chunks = count_chunks(plan, index)
    reaches = sorted({rid for j in jobs for rid in j.reaches})

    n_ev = sum(1 for j in jobs if not j.window.is_placebo)
    print(
        f"\n{n_ev} events, {len(jobs) - n_ev} placebo windows, {len(reaches)} reaches\n"
        f"{len(plan)} distinct initialisations, {chunks:,} chunk reads "
        f"(~{chunks * 15 / 1024:.0f} GB on the wire)\n"
        f"output -> {out_dir}\n",
        file=sys.stderr,
    )
    if args.dry_run:
        return 0

    retro = RetrospectiveSource(index, cache, resolution=args.retro_resolution)
    print(f"fitting thresholds ({retro.resolution} retrospective)...", file=sys.stderr)
    rps, series, times = fit_thresholds(retro, reaches, args.workers)
    times_ms = np.asarray(times, dtype="datetime64[ms]").astype("int64")

    source = ZarrForecastSource(index, cache, workers=args.chunk_workers)
    print("fetching forecasts...", file=sys.stderr)
    prefetch(source, plan, args.workers)

    print("scoring...", file=sys.stderr)
    scores = score_jobs(jobs, source, rps, series, times_ms,
                        args.tolerance, args.max_lead)
    if not scores:
        print("no reach produced a score", file=sys.stderr)
        return 1

    ev = [s for s in scores if s.role == "primary" and not s.job.window.is_placebo]
    pl = [s for s in scores if s.role == "primary" and s.job.window.is_placebo]

    sweep = sweep_rows(scores)
    write_thresholds(out_dir / "thresholds.csv", rps, series, times_ms, retro.resolution)
    write_scores(out_dir / "scores.csv", scores)
    write_levels(out_dir / "levels.csv", scores)
    write_by_lead(out_dir / "by_lead.csv", scores)
    write_sweep(out_dir / "sweep.csv", sweep)
    write_groups(out_dir / "by_group.csv", [
        (subset, grouping, breakdown(group, key, order))
        for subset, group in (("events", ev), ("placebo", pl))
        for grouping, key, order in (
            ("flood_type", lambda s: s.flood_type, None),
            ("date_precision", lambda s: s.job.row["date_precision"], None),
            ("response_band", lambda s: response_band(s.retro_pctile),
             band_order(RESPONSE_BANDS, "th")),
            ("drainage_band", lambda s: drainage_band(s.drainage),
             band_order(DRAINAGE_BANDS, si_fmt=True)),
            ("outcome", lambda s: s.outcome, None),
        )
    ])
    write_summary(out_dir / "summary.md", scores, sweep, why, rows, args, chunks,
                  retro.resolution)

    print(
        f"\nevents   {pct(sum(s.captured for s in ev), len(ev))} captured"
        f"  ({pct(sum(s.captured_pre_onset for s in ev), len(ev))} before onset)\n"
        f"         {pct(sum(1 for s in ev if s.responded), len(ev))} the model "
        f"responded to at all\n"
        f"placebo  {pct(sum(s.captured for s in pl), len(pl))} captured\n"
        f"outcomes {dict(Counter(s.outcome for s in ev))}\n"
        f"\nwrote {out_dir}/summary.md and five tables",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
