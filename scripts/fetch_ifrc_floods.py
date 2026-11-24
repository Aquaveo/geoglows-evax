"""Fetch IFRC GO flood emergencies into scripts/ifrc_flood_events.json.

GO is the IFRC's operations register, so it covers places a wire-service or
encyclopaedia list thins out -- but it is driven by Red Cross operations, so it
is weak wherever no appeal is launched. It complements the curated list rather
than superseding it. Public API, no key.

Run:  python3 scripts/fetch_ifrc_floods.py
"""

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://goadmin.ifrc.org/api/v2/event/"
UA = "geoglows-evax-flood-research/1.0"
DTYPE_FLOOD = 12
WINDOW = ("2021-10-26", "2026-10-26")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "scripts" / "ifrc_flood_events.json"


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(5):
        try:
            time.sleep(0.4)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if attempt == 4:
                raise
            time.sleep(4 * (attempt + 1))
    raise RuntimeError("unreachable")


MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")


def strip_html(s: str) -> str:
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = (s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"')
          .replace("&#39;", "'").replace("&lt;", "<").replace("&gt;", ">"))
    return re.sub(r"\s+", " ", s).strip()
# Names that say nothing once the country and date are in their own columns.
GENERIC = re.compile(r"^(flood|floods|flooding|inondations?|inundaciones?)$", re.I)


def clean_name(name: str, countries: list[str], start: str) -> str:
    """'ARG: Flood - 10-2026 - Floods La Plata Basin' -> 'Floods La Plata Basin'.

    GO names are inconsistent and some carry no information at all ('Flood').
    Those are replaced with a composed '<Country> flood, <Month Year>' so the
    merged table stays readable.
    """
    parts = [p.strip() for p in name.split(" - ")]
    if len(parts) >= 3 and re.fullmatch(r"\d{1,2}-\d{4}|\d{4}-\d{1,2}", parts[1]):
        tail = " - ".join(parts[2:])
    else:
        tail = re.sub(r"^[A-Z]{2,3}\s*:\s*", "", name).strip()
    tail = re.sub(r"\s+", " ", tail).strip(" -")
    tail = re.sub(r"^Flood\s*-\s*", "", tail).strip(" -")
    if not tail or GENERIC.match(tail):
        where = ", ".join(countries) if countries else "Unknown"
        y, m, _ = start.split("-")
        return f"{where} flood, {MONTHS[int(m) - 1]} {y}"
    return tail


def main() -> int:
    url = API + "?" + urllib.parse.urlencode({
        "dtype": DTYPE_FLOOD,
        "disaster_start_date__gte": WINDOW[0],
        "disaster_start_date__lte": WINDOW[1],
        "limit": 100,
        "ordering": "disaster_start_date",
    })
    events, page = [], 0
    while url:
        doc = get(url)
        page += 1
        for r in doc.get("results", []):
            start = (r.get("disaster_start_date") or "")[:10]
            if not (WINDOW[0] <= start <= WINDOW[1]):
                continue
            names = sorted({c["name"] for c in r.get("countries") or [] if c.get("name")})
            events.append({
                "ifrc_id": r["id"],
                "name": clean_name(r.get("name") or "", names, start),
                "raw_name": r.get("name"),
                "start": start,
                "iso3": sorted({c["iso3"] for c in r.get("countries") or [] if c.get("iso3")}),
                "countries": names,
                "glide": (r.get("glide") or "").strip() or None,
                "num_affected": r.get("num_affected"),
                "severity": r.get("ifrc_severity_level_display"),
                # Truncated: enough prose to classify the flood mechanism,
                # without committing a megabyte of HTML to the repo.
                "summary": strip_html(r.get("summary") or "")[:500],
            })
        url = doc.get("next")
        print(f"  page {page}: {len(events)} events so far", file=sys.stderr)

    events.sort(key=lambda e: (e["start"], e["name"]))
    OUT.write_text(json.dumps(events, indent=1, sort_keys=True) + "\n")

    with_glide = sum(1 for e in events if e["glide"])
    with_aff = sum(1 for e in events if e["num_affected"])
    multi = sum(1 for e in events if len(e["iso3"]) > 1)
    print(f"\nwrote {len(events)} events -> {OUT}")
    print(f"  with GLIDE number : {with_glide}")
    print(f"  with num_affected : {with_aff}")
    print(f"  multi-country     : {multi}")
    sev: dict[str, int] = {}
    for e in events:
        sev[e["severity"] or "none"] = sev.get(e["severity"] or "none", 0) + 1
    print("  severity:", dict(sorted(sev.items(), key=lambda kv: -kv[1])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
