"""Match flood events to the largest nearby RFS river reaches.

For verifying a flood event against RFS you need reaches to pull forecasts for.
This finds, for each event located precisely enough to support it, the largest
reaches by drainage area within a radius scaled to how well the event is placed.

Data comes from the public GEOGLOWS v2 S3 bucket, two global tables joined on
LINKNO (6,838,900 reaches):
  tables/package-metadata-table.parquet  LINKNO -> lat, lon, VPUCode
  tables/v2-model-table.parquet          LINKNO -> DSContArea, strmOrder, DSLINKNO

This deliberately does NOT touch src/data/reachMetadata.ts, which is a stub by
user direction of 2026-05-22. This is an offline dataset build, not the app's
lookup, and nothing here changes the app's behaviour.

Rows with coord_source 'country' or 'basin' are skipped: a country centroid
names no river, and the largest reach within 400 km is not evidence of
anything. Search radius by coord_source:

    place   40 km    a named town or site
    gdacs   75 km    GloFAS event centroid, already river-network derived
    area   150 km    a province or river reach

Every match records its distance and drainage area so a bad one is visible
rather than implied. Read them as candidates to check, not as the reach that
flooded: the largest river within 40 km of a town is often the right one, but
for a pluvial or coastal flood it may be a river that had nothing to do with it.

Run:  python3 scripts/match_river_reaches.py [--top 2]
"""

import argparse
import csv
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

BUCKET = "https://geoglows-v2.s3-us-west-2.amazonaws.com/tables"
ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".geoglows-cache"
OUT = ROOT / "scripts" / "event_river_reaches.json"

RADIUS_KM = {"place": 40.0, "gdacs": 75.0, "area": 100.0}
EARTH_KM_PER_DEG = 111.195


def fetch(name: str) -> Path:
    CACHE.mkdir(exist_ok=True)
    dest = CACHE / name
    if not dest.exists():
        print(f"  downloading {name} (this is large, once)", file=sys.stderr)
        req = urllib.request.Request(f"{BUCKET}/{name}",
                                     headers={"User-Agent": "geoglows-evax-flood-research/1.0"})
        with urllib.request.urlopen(req, timeout=900) as r, dest.open("wb") as fh:
            while chunk := r.read(1 << 20):
                fh.write(chunk)
    return dest


def load_network() -> dict:
    meta = pq.read_table(fetch("package-metadata-table.parquet"),
                         columns=["LINKNO", "lat", "lon"])
    model = pq.read_table(fetch("v2-model-table.parquet"),
                          columns=["LINKNO", "DSContArea", "strmOrder"])

    link_m = meta.column("LINKNO").to_numpy()
    link_x = model.column("LINKNO").to_numpy()
    # Align the two tables on LINKNO rather than assuming row order matches.
    order = np.argsort(link_x)
    pos = order[np.searchsorted(link_x, link_m, sorter=order)]
    if not np.array_equal(link_x[pos], link_m):
        raise SystemExit("LINKNO sets differ between the metadata and model tables")

    return {
        "link": link_m,
        "lat": meta.column("lat").to_numpy(),
        "lon": meta.column("lon").to_numpy(),
        # DSContArea is m^2 in the source; km^2 is the readable unit.
        "area_km2": model.column("DSContArea").to_numpy()[pos] / 1e6,
        "order": model.column("strmOrder").to_numpy()[pos],
    }


def nearest_largest(net: dict, lat: float, lon: float, radius_km: float, top: int):
    dlat = radius_km / EARTH_KM_PER_DEG
    coslat = max(np.cos(np.radians(lat)), 0.01)
    dlon = radius_km / (EARTH_KM_PER_DEG * coslat)

    box = ((net["lat"] >= lat - dlat) & (net["lat"] <= lat + dlat)
           & (net["lon"] >= lon - dlon) & (net["lon"] <= lon + dlon))
    idx = np.flatnonzero(box)
    if idx.size == 0:
        return []

    dy = (net["lat"][idx] - lat) * EARTH_KM_PER_DEG
    dx = (net["lon"][idx] - lon) * EARTH_KM_PER_DEG * coslat
    dist = np.hypot(dx, dy)
    keep = dist <= radius_km
    idx, dist = idx[keep], dist[keep]
    if idx.size == 0:
        return []

    def describe(i: int, role: str) -> dict:
        d = float(np.hypot((net["lon"][i] - lon) * EARTH_KM_PER_DEG * coslat,
                           (net["lat"][i] - lat) * EARTH_KM_PER_DEG))
        return {
            "river_id": int(net["link"][i]),
            "role": role,
            "drainage_km2": round(float(net["area_km2"][i]), 1),
            "strahler": int(net["order"][i]),
            "dist_km": round(d, 1),
            # 25 km is about the precision of a town-level placement; beyond
            # that the reach is "somewhere in the region", not "at the flood".
            "confidence": "close" if d <= 25 else "regional" if d <= 75 else "distant",
            "lat": round(float(net["lat"][i]), 4),
            "lon": round(float(net["lon"][i]), 4),
        }

    out, seen = [], set()
    for i in idx[np.argsort(-net["area_km2"][idx])][:top]:
        if int(net["link"][i]) not in seen:
            seen.add(int(net["link"][i]))
            out.append(describe(int(i), "largest"))

    # The largest reach in a radius is the regional trunk river, which for a
    # flash or pluvial flood in a headwater is the wrong river entirely -- the
    # 2022 Appalachian floods match the Ohio at 148 km, not the North Fork
    # Kentucky that actually flooded. So also return the nearest real river
    # (Strahler 4+, to skip ditches), which is the better candidate for those.
    real = idx[net["order"][idx] >= 4]
    if real.size:
        j = int(real[np.argmin(dist[np.isin(idx, real)])])
        if int(net["link"][j]) not in seen:
            out.append(describe(j, "nearest"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=2)
    args = ap.parse_args()

    rows = list(csv.DictReader((ROOT / "flood-events-2021-2026.csv").open()))
    todo = [r for r in rows if r["coord_source"] in RADIUS_KM]
    print(f"{len(todo)} of {len(rows)} events are located precisely enough to match "
          f"(skipping {len(rows) - len(todo)} on country or basin centroids)")

    net = load_network()
    print(f"network loaded: {net['link'].size:,} reaches")

    matched: dict = {}
    empty = 0
    for r in todo:
        hits = nearest_largest(net, float(r["lat"]), float(r["lon"]),
                               RADIUS_KM[r["coord_source"]], args.top)
        if hits:
            matched[r["event"]] = {"coord_source": r["coord_source"],
                                   "radius_km": RADIUS_KM[r["coord_source"]],
                                   "reaches": hits}
        else:
            empty += 1

    OUT.write_text(json.dumps(matched, indent=1, sort_keys=True) + "\n")
    print(f"matched {len(matched)}, no reach in radius for {empty}")
    print(f"wrote {OUT}")

    areas = [h["drainage_km2"] for m in matched.values() for h in m["reaches"]]
    if areas:
        areas.sort()
        print(f"drainage area of matched reaches (km2): "
              f"min {areas[0]:,.0f} / median {areas[len(areas)//2]:,.0f} / "
              f"max {areas[-1]:,.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
