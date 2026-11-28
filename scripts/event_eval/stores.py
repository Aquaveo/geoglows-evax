"""Readers for the RFS forecast archive and retrospective, as swappable sources.

The forecast source is an ABC on purpose. The archive only goes back to roughly
2024-07-01 and the user is generating reforecasts, so the batch must be able to
read from a different store without the evaluation knowing. Implement
`ForecastSource.runs()` against a reforecast store and nothing downstream
changes.

Everything below about layout was measured against the live stores on
2026-11-28, not assumed:

    forecast     http://geoglows-v2-forecasts.s3-us-west-2.amazonaws.com/{YYYYMMDD}00.zarr
                 Qout [52 ensemble, 280 time, 6838900 rivid], chunks [52, 280, 686]
                 blosc/zstd-3; one chunk is 40 MB raw, ~15 MB on the wire.
    retrospective http://geoglows-v2.s3-us-west-2.amazonaws.com/retrospective/daily.zarr
                 Q [31738 time, 6838900 river_id], chunks [31047, 50]

Three traps, all verified rather than taken on trust:

  * **Ensemble index 51 is not a member.** The 52-long axis is labelled 1..52
    and index 51 (label 52) is the hi-res deterministic run. It fills 240
    contiguous hourly slots where the real members do not. Members are 0..50.

  * **Slicing the time axis returns a NaN comb.** The 280 slots are the union
    of an hourly region (0..240 h) and a 3-hourly tail (240..357 h). The 51
    members fill only every third hourly slot plus the whole tail, so
    `Qout[:51, :120, col]` is holes, not a series. `TIME_MASK` selects the 120
    slots they actually fill, and those are uniformly 3-hourly -- confirmed, a
    single 10800 s step across all 120. That uniformity is also why the app's
    two deferred sampling-cadence defects cannot arise here: they come from a
    lattice that changes across leads, and this one does not.

  * **rivid carries padding.** 32 chunks of 213,716 cover 6,838,912 against a
    declared 6,838,900, so the tail holds 12 zeros. Truncate or the id->index
    map gains duplicates. The retrospective's `river_id` was checked against
    the forecast's `rivid` and is the identical array in the identical order,
    so one map serves both.
"""

from __future__ import annotations

import abc
import urllib.error
import urllib.request
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from numcodecs import Blosc

from flood_check import ForecastRun

FORECAST_BASE = "http://geoglows-v2-forecasts.s3-us-west-2.amazonaws.com"
RETRO_BASE = "http://geoglows-v2.s3-us-west-2.amazonaws.com/retrospective/daily.zarr"

N_RIVERS = 6_838_900
RIVID_CHUNK = 213_716
QOUT_RIVER_CHUNK = 686
RETRO_RIVER_CHUNK = 50
RETRO_TIME_CHUNK = 31_047
RETRO_TIME_LEN = 31_738
N_MEMBERS = 51                      # indices 0..50; 51 is the hi-res run
EPOCH_1940_MS = -946_771_200_000    # 1940-01-01T00:00:00Z in ms

#: The 120 slots the 51 ensemble members actually fill.
TIME_MASK = np.r_[np.arange(0, 241, 3), np.arange(241, 280)]

#: Forecast hour of each masked slot -- a clean 3-hourly ladder, 0 h to 357 h.
#:
#: NOT the same as TIME_MASK, which holds slot INDICES. Slots 0..240 are hourly
#: so slot n is hour n, but slots 241..279 are the 3-hourly tail, where slot 241
#: is hour 243 and slot 279 is hour 357. Using the indices as hours compresses
#: the tail and silently misdates every lead past day 10.
TIME_HOURS = np.arange(0, 358, 3)


def default_cache_dir() -> Path:
    """Where extracts and the river index live. EVENT_EVAL_CACHE overrides it.

    Extracts are small -- 51x120 float32 per run, so the whole 112-event pass
    is under 100 MB -- but they make a re-run instant, so they are worth
    keeping outside the scratchpad.
    """
    import os
    env = os.environ.get("EVENT_EVAL_CACHE")
    if env:
        return Path(env)
    return Path(__file__).resolve().parent.parent.parent / ".event-eval"


def _fetch(url: str, retries: int = 4) -> bytes | None:
    """GET with backoff. None means 404 -- a chunk or date that is not there."""
    delay = 1.0
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
            if attempt == retries - 1:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == retries - 1:
                raise
        import time as _t
        _t.sleep(delay)
        delay *= 2
    return None


class RiverIndex:
    """river id -> position along the shared river axis.

    Built once from the forecast store's `rivid` and cached to disk; the
    retrospective's `river_id` is the same array, so this serves both.
    """

    def __init__(self, cache_dir: Path, date: str = "20250303") -> None:
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        f = self.cache_dir / "river_ids.npy"
        if f.exists():
            ids = np.load(f)
        else:
            codec = Blosc()
            parts = []
            base = f"{FORECAST_BASE}/{date}00.zarr/rivid"
            for i in range(-(-N_RIVERS // RIVID_CHUNK)):
                raw = _fetch(f"{base}/{i}")
                if raw is None:
                    raise RuntimeError(f"river id chunk {i} missing at {base}")
                parts.append(np.frombuffer(codec.decode(raw), dtype="<i4"))
            ids = np.concatenate(parts)[:N_RIVERS]   # drop the 12 padding zeros
            np.save(f, ids)
        self.ids = ids
        self._order = np.argsort(ids)
        # int64, not the stored int32. np.searchsorted against an int32 array
        # with a Python int upcasts the WHOLE 6.8M array on every single call:
        # measured 6.0 ms per lookup against 0.002 ms once the dtypes agree.
        # A batch does tens of thousands of lookups, so this is minutes.
        self._sorted = ids[self._order].astype("int64")

    def index_of(self, river_id: int) -> int | None:
        p = int(np.searchsorted(self._sorted, river_id))
        if p < self._sorted.size and self._sorted[p] == river_id:
            return int(self._order[p])
        return None

    def require(self, river_id: int) -> int:
        i = self.index_of(river_id)
        if i is None:
            raise KeyError(f"river id {river_id} is not in the RFS river axis")
        return i


class ForecastSource(abc.ABC):
    """Anything that can hand back one initialisation for a set of reaches."""

    @abc.abstractmethod
    def runs(self, river_ids: Sequence[int], date: str) -> dict[int, ForecastRun]:
        """Members 0..50 for each reach, for the run initialised on `date`.

        `date` is YYYYMMDD. Reaches with no data for that date are absent from
        the result rather than present and empty.
        """


class ZarrForecastSource(ForecastSource):
    """The public GEOGLOWS v2 forecast archive, read a chunk at a time."""

    def __init__(self, index: RiverIndex, cache_dir: Path, workers: int = 8) -> None:
        self.index = index
        self.cache = Path(cache_dir) / "forecast"
        self.cache.mkdir(parents=True, exist_ok=True)
        self.workers = workers
        self._codec = Blosc()

    def _extract_path(self, date: str, river_id: int) -> Path:
        d = self.cache / date
        return d / f"{river_id}.npy"

    def runs(self, river_ids: Sequence[int], date: str) -> dict[int, ForecastRun]:
        out: dict[int, ForecastRun] = {}
        wanted: dict[int, int] = {}            # river_id -> axis index
        for rid in dict.fromkeys(river_ids):
            p = self._extract_path(date, rid)
            if p.exists():
                vals = np.load(p)
                out[rid] = ForecastRun(time=self._times(date), discharge=vals)
                continue
            i = self.index.index_of(rid)
            if i is not None:
                wanted[rid] = i
        if not wanted:
            return out

        by_chunk: dict[int, list[tuple[int, int]]] = {}
        for rid, i in wanted.items():
            by_chunk.setdefault(i // QOUT_RIVER_CHUNK, []).append((rid, i))

        base = f"{FORECAST_BASE}/{date}00.zarr/Qout"
        with ThreadPoolExecutor(max_workers=min(self.workers, len(by_chunk))) as ex:
            raws = list(ex.map(lambda c: _fetch(f"{base}/0.0.{c}"), by_chunk))

        times = self._times(date)
        (self.cache / date).mkdir(parents=True, exist_ok=True)
        for (chunk, members), raw in zip(by_chunk.items(), raws):
            if raw is None:
                continue
            arr = np.frombuffer(self._codec.decode(raw), dtype="<f4").reshape(
                52, 280, QOUT_RIVER_CHUNK
            )
            for rid, i in members:
                # Members only, and only the slots they fill.
                vals = arr[:N_MEMBERS, :, i % QOUT_RIVER_CHUNK][:, TIME_MASK]
                vals = np.ascontiguousarray(vals, dtype="float32")
                np.save(self._extract_path(date, rid), vals)
                out[rid] = ForecastRun(time=times, discharge=vals.astype("float64"))
        return out

    @staticmethod
    def _times(date: str) -> np.ndarray:
        """Timestamps in ms for the 120 masked slots: 3-hourly, 0 h to 357 h.

        The store's `time` array is seconds since the initialisation date, and
        the masked slots were verified to be a clean 10800 s ladder ending at
        1,285,200 s, so this is derived rather than fetched -- one fewer
        request per run.
        """
        y, m, d = int(date[:4]), int(date[4:6]), int(date[6:8])
        t0 = np.datetime64(f"{y:04d}-{m:02d}-{d:02d}", "ms").astype("int64")
        return t0 + TIME_HOURS.astype("int64") * 3600 * 1000


class RetrospectiveSource:
    """Daily retrospective, used both to fit thresholds and as the control.

    Same series, two jobs: `simRp` is Gumbel-fitted to it, and scoring it
    through the same window answers whether the model can see a given flood at
    all when the rainfall is perfect. See the event-eval decisions note.
    """

    def __init__(self, index: RiverIndex, cache_dir: Path) -> None:
        self.index = index
        self.cache = Path(cache_dir) / "retrospective"
        self.cache.mkdir(parents=True, exist_ok=True)
        self._codec = Blosc()
        self._time: np.ndarray | None = None

    def times(self) -> np.ndarray:
        """Daily timestamps as datetime64[ms]."""
        if self._time is None:
            f = self.cache / "time.npy"
            if f.exists():
                self._time = np.load(f)
            else:
                parts = []
                for c in range(-(-RETRO_TIME_LEN // RETRO_TIME_CHUNK)):
                    raw = _fetch(f"{RETRO_BASE}/time/{c}")
                    if raw is None:
                        raise RuntimeError(f"retrospective time chunk {c} missing")
                    parts.append(np.frombuffer(self._codec.decode(raw), dtype="<f8"))
                secs = np.concatenate(parts)[:RETRO_TIME_LEN]
                ms = EPOCH_1940_MS + (secs * 1000.0).astype("int64")
                self._time = ms.astype("datetime64[ms]")
                np.save(f, self._time)
        return self._time

    def series(self, river_id: int) -> np.ndarray:
        """The full daily discharge record for one reach, as float64."""
        f = self.cache / f"{river_id}.npy"
        if f.exists():
            return np.load(f).astype("float64")
        i = self.index.require(river_id)
        rc = i // RETRO_RIVER_CHUNK
        col = i % RETRO_RIVER_CHUNK
        parts = []
        for tc in range(-(-RETRO_TIME_LEN // RETRO_TIME_CHUNK)):
            raw = _fetch(f"{RETRO_BASE}/Q/{tc}.{rc}")
            if raw is None:
                raise RuntimeError(f"retrospective chunk {tc}.{rc} missing")
            rows = min(RETRO_TIME_CHUNK, RETRO_TIME_LEN - tc * RETRO_TIME_CHUNK)
            block = np.frombuffer(self._codec.decode(raw), dtype="<f4").reshape(
                RETRO_TIME_CHUNK, RETRO_RIVER_CHUNK
            )
            parts.append(block[:rows, col])
        vals = np.concatenate(parts).astype("float32")
        np.save(f, vals)
        return vals.astype("float64")
