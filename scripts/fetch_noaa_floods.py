"""Extract significant US flood episodes from the NOAA Storm Events Database.

NOAA Storm Events is US federal work and therefore public domain -- no licence
restriction, unlike EM-DAT. It is also by far the most detailed source here: it
records a FLOOD_CAUSE, direct and indirect deaths, damage, and real coordinates
per event, where IFRC GO records none of those.

The catch is volume and scale. There are ~34,800 flood events in the window,
which NOAA groups into ~8,065 storm episodes. Adding all of them would bury a
556-event global list under US county records at 14:1, and that ratio is an
artifact of the US reporting better than anywhere else, not of the US flooding
more. Most are also single-county flash floods that no global streamflow model
resolves, so they are noise for a capture check.

So episodes are kept only above a severity floor, chosen to sit near the floor
of the rest of the table. Measured counts over the window:

    any flood episode      8,065   (1,613/yr)
    >=1 death                234   (   47/yr)
    >=1 death or >=$10M      285   (   57/yr)
    >=3 deaths or >=$50M      61   (   12/yr)   <- default
    >=5 deaths or >=$100M     39   (    8/yr)

Pass --min-deaths / --min-damage to move it. Run:
    python3 scripts/fetch_noaa_floods.py [--min-deaths 3] [--min-damage 50000000]
"""

import argparse
import csv
import gzip
import json
import math
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

BASE = "https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles"
UA = "geoglows-evax-flood-research/1.0"
WINDOW = ("2021-10-26", "2026-10-26")
FLOOD_TYPES = {"Flood", "Flash Flood", "Coastal Flood", "Lakeshore Flood", "Debris Flow"}

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".noaa-cache"
OUT = ROOT / "scripts" / "noaa_flood_events.json"

# NOAA EVENT_TYPE -> this dataset's flood_type vocabulary.
TYPE_MAP = {
    "Flash Flood": "flash", "Flood": "riverine", "Coastal Flood": "coastal",
    "Lakeshore Flood": "coastal", "Debris Flow": "flash",
}
# FLOOD_CAUSE overrides the type where the cause names the mechanism outright.
CAUSE_TYPE = {
    "Dam / Levee Break": "dam-failure", "Planned Dam Release": "dam-failure",
    "Heavy Rain / Snow Melt": "snowmelt",
}
CAUSE_TEXT = {
    "Heavy Rain": "Heavy rain",
    "Heavy Rain / Snow Melt": "Heavy rain on snowpack",
    "Heavy Rain / Tropical System": "Tropical system rainfall",
    "Heavy Rain / Burn Area": "Heavy rain over a burn scar",
    "Ice Jam": "Ice jam",
    "Dam / Levee Break": "Dam or levee failure",
    "Planned Dam Release": "Planned dam release",
}
MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")


def money(s: str) -> float:
    s = (s or "").strip()
    if not s:
        return 0.0
    mult = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}.get(s[-1].upper())
    try:
        return float(s[:-1]) * mult if mult else float(s)
    except ValueError:
        return 0.0


def iso(ym: str, day: str) -> str:
    ym = str(ym)
    return f"{ym[:4]}-{ym[4:6]}-{int(day):02d}"


def download() -> list[Path]:
    CACHE.mkdir(exist_ok=True)
    req = urllib.request.Request(BASE + "/", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        listing = r.read().decode("utf-8", "replace")
    want = {}
    for m in re.finditer(r"StormEvents_details-ftp_v1\.0_d(20\d\d)_c(\d+)\.csv\.gz", listing):
        year, rev = int(m.group(1)), m.group(2)
        if 2021 <= year <= 2026 and rev > want.get(year, ("", ""))[0]:
            want[year] = (rev, m.group(0))
    paths = []
    for year in sorted(want):
        _, fname = want[year]
        dest = CACHE / fname
        if not dest.exists():
            print(f"  downloading {fname}", file=sys.stderr)
            req = urllib.request.Request(f"{BASE}/{fname}", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r, dest.open("wb") as fh:
                fh.write(r.read())
        # drop superseded revisions of the same year
        for old in CACHE.glob(f"StormEvents_details-ftp_v1.0_d{year}_c*.csv.gz"):
            if old != dest:
                old.unlink()
        paths.append(dest)
    return paths


def spread_km(pts: list[tuple[float, float]], lat: float, lon: float) -> float:
    far = 0.0
    for p_lat, p_lon in pts:
        dy = (p_lat - lat) * 111.0
        dx = (p_lon - lon) * 111.0 * math.cos(math.radians(lat))
        far = max(far, math.hypot(dx, dy))
    return far


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-deaths", type=int, default=3)
    ap.add_argument("--min-damage", type=float, default=50e6)
    args = ap.parse_args()

    eps: dict[str, dict] = defaultdict(
        lambda: {"deaths": 0, "injuries": 0, "dmg": 0.0, "n": 0, "states": set(),
                 "counties": set(), "types": Counter(), "causes": Counter(),
                 "pts": [], "start": "9999-99-99", "end": "0000-00-00",
                 "narrative": "", "focus": None, "focus_rank": (-1, -1.0)})

    for path in download():
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
            for r in csv.DictReader(fh):
                if r["EVENT_TYPE"].strip() not in FLOOD_TYPES:
                    continue
                start = iso(r["BEGIN_YEARMONTH"], r["BEGIN_DAY"])
                if not (WINDOW[0] <= start <= WINDOW[1]):
                    continue
                e = eps[r["EPISODE_ID"]]
                e["n"] += 1
                e["deaths"] += int(r["DEATHS_DIRECT"] or 0) + int(r["DEATHS_INDIRECT"] or 0)
                e["injuries"] += int(r["INJURIES_DIRECT"] or 0) + int(r["INJURIES_INDIRECT"] or 0)
                e["dmg"] += money(r["DAMAGE_PROPERTY"]) + money(r["DAMAGE_CROPS"])
                e["states"].add(r["STATE"].title())
                if r["CZ_NAME"]:
                    e["counties"].add(r["CZ_NAME"].title())
                e["types"][r["EVENT_TYPE"].strip()] += 1
                if (r["FLOOD_CAUSE"] or "").strip():
                    e["causes"][r["FLOOD_CAUSE"].strip()] += 1
                try:
                    lat, lon = float(r["BEGIN_LAT"]), float(r["BEGIN_LON"])
                    if -90 <= lat <= 90 and -180 <= lon <= 180 and (lat or lon):
                        e["pts"].append((lat, lon))
                        # Track where the worst single event in the episode
                        # happened. An episode centroid can sit between
                        # counties, on no river at all; the worst event's own
                        # coordinate is a real flood location.
                        rank = (int(r["DEATHS_DIRECT"] or 0) + int(r["DEATHS_INDIRECT"] or 0),
                                money(r["DAMAGE_PROPERTY"]) + money(r["DAMAGE_CROPS"]))
                        if rank > e["focus_rank"]:
                            e["focus_rank"] = rank
                            e["focus"] = (lat, lon)
                except (ValueError, TypeError):
                    pass
                e["start"] = min(e["start"], start)
                e["end"] = max(e["end"], iso(r["END_YEARMONTH"], r["END_DAY"]))
                if not e["narrative"]:
                    e["narrative"] = (r["EPISODE_NARRATIVE"] or "").strip()

    kept = []
    for eid, e in eps.items():
        if e["deaths"] < args.min_deaths and e["dmg"] < args.min_damage:
            continue
        if not e["pts"]:
            continue
        lat = round(sum(p[0] for p in e["pts"]) / len(e["pts"]), 3)
        lon = round(sum(p[1] for p in e["pts"]) / len(e["pts"]), 3)
        km = spread_km(e["pts"], lat, lon)
        precision = "place" if km <= 60 else "area" if km <= 350 else "basin"

        top_cause = e["causes"].most_common(1)[0][0] if e["causes"] else ""
        ftype = CAUSE_TYPE.get(top_cause)
        if not ftype:
            ranked = e["types"].most_common()
            ftype = TYPE_MAP.get(ranked[0][0], "riverine")
            # genuinely mixed episodes are compound, not whichever type won
            if len(ranked) > 1 and ranked[1][1] >= 0.4 * ranked[0][1]:
                second = TYPE_MAP.get(ranked[1][0], "riverine")
                if second != ftype:
                    ftype = "compound"

        states = sorted(e["states"])
        where = ", ".join(states[:3]) + (f" and {len(states) - 3} more" if len(states) > 3 else "")
        y, m, d = e["start"].split("-")
        kept.append({
            "episode_id": eid,
            "name": f"{where} floods, {int(d)} {MONTHS[int(m) - 1]} {y}",
            "start": e["start"], "end": max(e["end"], e["start"]),
            "states": states,
            "counties": sorted(e["counties"])[:6],
            "flood_type": ftype,
            "cause": CAUSE_TEXT.get(top_cause, top_cause or "not recorded by source"),
            "deaths": e["deaths"], "injuries": e["injuries"],
            "damage_usd": round(e["dmg"]),
            "events": e["n"], "lat": lat, "lon": lon,
            "focus_lat": round(e["focus"][0], 4) if e["focus"] else None,
            "focus_lon": round(e["focus"][1], 4) if e["focus"] else None,
            "precision": precision, "spread_km": round(km),
        })

    kept.sort(key=lambda k: (k["start"], k["name"]))
    OUT.write_text(json.dumps(kept, indent=1, sort_keys=True) + "\n")
    print(f"\n{len(eps):,} flood episodes in window; kept {len(kept)} at "
          f">={args.min_deaths} deaths or >=${args.min_damage/1e6:,.0f}M")
    print(f"wrote {OUT}")
    print("  by flood_type:", dict(Counter(k["flood_type"] for k in kept).most_common()))
    print("  by precision :", dict(Counter(k["precision"] for k in kept).most_common()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
