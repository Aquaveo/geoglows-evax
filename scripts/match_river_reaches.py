"""Pick the RFS reach that flooded, for forecast verification.

For each event located well enough to support it, this chooses a stream segment
to verify RFS against, and returns a small set of candidates best-first.

The choice depends on how precisely the event is located, and the two cases are
different questions:

  at-location    The event has a specific point (a town, a site, a GloFAS
                 centroid). The reach that flooded is the main channel AT that
                 point, so the pick is the largest reach by drainage area
                 within a tight radius. The radius is small deliberately: it is
                 there to find the main stem rather than a roadside ditch, not
                 to go looking for a bigger river elsewhere.

  largest-in-area  The event is a province or a region, with no point to stand
                 on. Then the biggest river in the region is the best available
                 proxy, and it is explicitly a proxy. These picks are weaker and
                 are labelled so they can be filtered out.

An earlier version used a wide radius for everything and ranked by size. That
is wrong for precise locations and the errors were obvious once checked: the
2022 Appalachian floods matched a 177,972 km2 reach 148 km away, the Ohio
rather than the North Fork Kentucky that actually flooded.

Reaches come from the public GEOGLOWS v2 S3 bucket, two global tables joined on
LINKNO across 6,838,900 reaches:
  tables/package-metadata-table.parquet  LINKNO -> lat, lon
  tables/v2-model-table.parquet          LINKNO -> DSContArea, strmOrder

This does NOT touch src/data/reachMetadata.ts, which is a stub by user
direction of 2026-05-22. Nothing here changes the app.

Run:  python3 scripts/match_river_reaches.py [--candidates 3]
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
POINTS = ROOT / "scripts" / "flood_event_river_points.json"
NOAA = ROOT / "scripts" / "noaa_flood_events.json"
EARTH_KM_PER_DEG = 111.195

# Radius ladder per coord_source: try the tightest first, widen only if the
# tight search finds nothing at all. Country and basin centroids are absent
# on purpose -- they name no river.
LADDER = {
    "place": [10.0, 25.0],
    "gdacs": [20.0, 40.0],
    "area": [100.0],
}
BASIS = {"place": "at-location", "gdacs": "at-location", "area": "largest-in-area"}
# A hand-placed channel point is searched tightest of all: it is already on the
# river that flooded, so anything but the local main stem would be wrong.
CHANNEL_LADDER = [5.0, 12.0]


def fetch(name: str) -> Path:
    CACHE.mkdir(exist_ok=True)
    dest = CACHE / name
    if not dest.exists():
        print(f"  downloading {name} (large, once)", file=sys.stderr)
        req = urllib.request.Request(
            f"{BUCKET}/{name}", headers={"User-Agent": "geoglows-evax-flood-research/1.0"})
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
    order = np.argsort(link_x)
    pos = order[np.searchsorted(link_x, link_m, sorter=order)]
    if not np.array_equal(link_x[pos], link_m):
        raise SystemExit("LINKNO sets differ between the metadata and model tables")
    return {
        "link": link_m,
        "lat": meta.column("lat").to_numpy(),
        "lon": meta.column("lon").to_numpy(),
        "area_km2": model.column("DSContArea").to_numpy()[pos] / 1e6,
        "order": model.column("strmOrder").to_numpy()[pos],
    }


def within(net: dict, lat: float, lon: float, radius_km: float):
    dlat = radius_km / EARTH_KM_PER_DEG
    coslat = max(np.cos(np.radians(lat)), 0.01)
    dlon = radius_km / (EARTH_KM_PER_DEG * coslat)
    idx = np.flatnonzero(
        (net["lat"] >= lat - dlat) & (net["lat"] <= lat + dlat)
        & (net["lon"] >= lon - dlon) & (net["lon"] <= lon + dlon))
    if idx.size == 0:
        return idx, idx
    dist = np.hypot((net["lat"][idx] - lat) * EARTH_KM_PER_DEG,
                    (net["lon"][idx] - lon) * EARTH_KM_PER_DEG * coslat)
    keep = dist <= radius_km
    return idx[keep], dist[keep]


def pick(net: dict, lat: float, lon: float, coord_source: str, n: int):
    ladder = CHANNEL_LADDER if coord_source == "_channel" else LADDER[coord_source]
    for radius in ladder:
        idx, dist = within(net, lat, lon, radius)
        if idx.size == 0:
            continue
        # Largest drainage area wins. Inside a tight radius that is the main
        # channel at the site; inside a wide one it is the regional trunk.
        rank = np.argsort(-net["area_km2"][idx])[:n]
        return radius, [{
            "river_id": int(net["link"][idx[i]]),
            "drainage_km2": round(float(net["area_km2"][idx[i]]), 1),
            "strahler": int(net["order"][idx[i]]),
            "dist_km": round(float(dist[i]), 1),
            "lat": round(float(net["lat"][idx[i]]), 4),
            "lon": round(float(net["lon"][idx[i]]), 4),
        } for i in rank]
    return None, []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", type=int, default=3)
    args = ap.parse_args()

    rows = list(csv.DictReader((ROOT / "flood-events-2021-2026.csv").open()))
    points = {k: v for k, v in json.loads(POINTS.read_text()).items()
              if not k.startswith("_")} if POINTS.exists() else {}
    # NOAA episodes carry the coordinate of their worst single event, which
    # beats an episode centroid that may lie between counties on no river.
    # A hand placement still wins where one exists.
    if NOAA.exists():
        for ep in json.loads(NOAA.read_text()):
            if ep.get("focus_lat") is not None and ep["name"] not in points:
                points[ep["name"]] = {"lat": ep["focus_lat"], "lon": ep["focus_lon"],
                                      "river": "NOAA worst-event location"}
    todo = [r for r in rows if r["coord_source"] in LADDER or r["event"] in points]
    print(f"{len(todo)} of {len(rows)} events have a usable location "
          f"({len(rows) - len(todo)} are country or basin centroids and are skipped)")

    net = load_network()
    print(f"network loaded: {net['link'].size:,} reaches")

    matched, empty = {}, 0
    for r in todo:
        chan = points.get(r["event"])
        radius, hits, basis, note = None, [], "", ""
        if chan:
            radius, hits = pick(net, chan["lat"], chan["lon"], "_channel",
                                args.candidates)
            basis, note = "channel-point", chan.get("river", "")
        if not hits and r["coord_source"] in LADDER:
            # A channel point can land where the network has nothing -- an
            # offshore worst-event coordinate, say. Fall back to the event's
            # own location rather than losing the row.
            radius, hits = pick(net, float(r["lat"]), float(r["lon"]),
                                r["coord_source"], args.candidates)
            basis, note = BASIS[r["coord_source"]], ""
        if not hits:
            empty += 1
            continue
        matched[r["event"]] = {
            "coord_source": r["coord_source"],
            "basis": basis,
            "placed_on": note,
            "radius_km": radius,
            "candidates": hits,
        }

    OUT.write_text(json.dumps(matched, indent=1, sort_keys=True) + "\n")
    print(f"matched {len(matched)}, no reach found for {empty}")

    by_basis: dict[str, int] = {}
    for m in matched.values():
        by_basis[m["basis"]] = by_basis.get(m["basis"], 0) + 1
    print("  by basis:", by_basis)
    d = sorted(m["candidates"][0]["dist_km"] for m in matched.values()
               if m["basis"] in ("at-location", "channel-point"))
    if d:
        print(f"  at-location pick distance: median {d[len(d)//2]:.1f} km, "
              f"<=10 km on {sum(1 for x in d if x <= 10)} of {len(d)}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
