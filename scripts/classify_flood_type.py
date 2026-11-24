"""Infer a flood mechanism from IFRC GO free text.

GO records only "Flood" as a disaster type, so the 331 merged rows arrived
unclassified. Their `summary` prose, however, usually names the mechanism
outright -- "the extraordinary rise of the Parana River" is fluvial, "clogging
of stormwater collectors ... and runoff" is pluvial. This module turns that
prose into the same flood_type vocabulary the rest of the dataset uses.

Two things to keep in view when reading the output:

  * This is keyword matching, not comprehension. It is weaker evidence than a
    curated classification and much weaker than NOAA's own FLOOD_CAUSE field.
    Rows classified this way stay marked source=ifrc so they can be excluded.
  * Where the text names no mechanism, the answer stays "unclassified". An
    unevidenced guess would be indistinguishable from a real classification
    once it is in the column, which is worse than a gap.

GO summaries are written in English, French, Spanish and Portuguese depending
on the national society filing them, so every rule carries its translations.

Run `python3 scripts/classify_flood_type.py --validate` to score the rules
against IFRC records that matched a curated event of known type.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Each rule is (flood_type, regex). Hits are counted per type; see decide().
RULES: list[tuple[str, str]] = [
    # --- decisive mechanisms: a single hit settles it -------------------
    ("dam-failure", r"dam (?:burst|break|broke|fail|collaps|breach)"),
    ("dam-failure", r"(?:levee|dike|dyke|embankment) (?:burst|break|broke|fail|collaps|breach)"),
    ("dam-failure", r"(?:rupture|effondrement|rompue?) d[eu'’ ]*(?:la )?(?:barrage|digue)"),
    ("dam-failure", r"barrage (?:a c[ée]d[ée]|s'est rompu|rompu)"),
    ("dam-failure", r"(?:ruptura|rotura|colapso|falla) de (?:la |el )?(?:presa|represa|dique|embalse)"),
    ("dam-failure", r"\b(?:dam|reservoir) (?:release|spill)"),
    ("glof", r"glacial lake outburst|\bGLOF\b|glacier (?:collaps|burst|lake burst)"),
    ("glof", r"lac glaciaire|lago glaciar|vidange glaciaire"),
    # --- coastal --------------------------------------------------------
    ("coastal", r"storm surge|tidal surge|sea surge|coastal flood|king tide|sea[- ]level rise"),
    ("coastal", r"mar[ée]e de temp[êe]te|onde de temp[êe]te|submersion marine"),
    ("coastal", r"marejada|marea de tormenta|inundaci[óo]n costera"),
    # --- snowmelt -------------------------------------------------------
    ("snowmelt", r"snow ?melt|melting snow|rain[- ]on[- ]snow|thaw"),
    ("snowmelt", r"fonte (?:des|de la) neiges?|deshielo|derretimiento de nieve"),
    # --- flash ----------------------------------------------------------
    ("flash", r"flash[- ]flood|sudden flood|flash flooding|cloud ?burst"),
    ("flash", r"crue[s]? [ée]clair|crue[s]? soudaine|inondation[s]? soudaine|torrentielle"),
    ("flash", r"riada|crecida (?:repentina|s[úu]bita)|enxurrada|inundaci[óo]n repentina"),
    ("flash", r"\bwadi\b|torrent\b|debris flow|lahar"),
    # --- riverine / fluvial ---------------------------------------------
    ("riverine", r"burst (?:its|their) banks|overflow(?:ed|ing)? (?:its|their|the) banks"),
    ("riverine", r"(?:river|stream)s? (?:burst|overflow|rose|rising|swell|breach)"),
    ("riverine", r"(?:rise|rising|swelling|level) of the \w+ river|river (?:level|discharge)s? (?:rose|rising|high)"),
    ("riverine", r"\briverine\b|river basin flood|fluvial"),
    ("riverine", r"(?:rivi[èe]re|fleuve|cours d'eau)s? (?:en crue|d[ée]bord|sorti[es]? de (?:son|leur) lit)"),
    ("riverine", r"crue du (?:fleuve|\w+)|mont[ée]e des eaux"),
    ("riverine", r"(?:r[íi]o|r[íi]os) (?:se )?(?:desbord|crecid|aument|sali[óo])|desbordamiento del r[íi]o|creciente del r[íi]o"),
    ("riverine", r"rio[s]? transbord|transbordamento"),
    # --- pluvial / urban -------------------------------------------------
    ("pluvial-urban", r"urban flood|water ?logg|poor drainage|blocked drain|clogg\w* (?:drain|collector|sewer)"),
    ("pluvial-urban", r"storm ?water|drainage (?:system|network|capacity|channel)|sewer|runoff|run-off"),
    ("pluvial-urban", r"flooded (?:streets|roads|neighbourhoods|neighborhoods)|streets (?:were )?(?:flooded|submerged)"),
    ("pluvial-urban", r"ruissellement|eaux pluviales|collecteurs|drainage urbain|canalisations? (?:bouch|obstru)"),
    ("pluvial-urban", r"drenaje|alcantarillado|anegamiento|encharcamiento|escorrent[íi]a"),
]

# A tropical system makes a flood multi-mechanism by default -- surge, runoff
# and channel response arrive together -- so it pushes toward 'compound'
# unless the text names one mechanism clearly above the others.
CYCLONE = re.compile(
    r"\b(?:cyclone|typhoon|hurricane|tropical storm|tropical depression|"
    r"ouragan|typhon|temp[êe]te tropicale|hurac[áa]n|tormenta tropical|cicl[óo]n)\b",
    re.I)

DECISIVE = ("dam-failure", "glof")
COMPILED = [(t, re.compile(p, re.I)) for t, p in RULES]


def classify(text: str) -> tuple[str, list[str]]:
    """Return (flood_type, evidence). flood_type is '' when nothing matched."""
    if not text or not text.strip():
        return "", []
    scores: Counter = Counter()
    evidence: list[str] = []
    for ftype, rx in COMPILED:
        m = rx.search(text)
        if m:
            scores[ftype] += 1
            evidence.append(f"{ftype}:{m.group(0)[:40].strip().lower()}")

    for d in DECISIVE:
        if scores.get(d):
            return d, evidence

    cyclone = bool(CYCLONE.search(text))
    if not scores:
        return ("compound", evidence + ["cyclone"]) if cyclone else ("", [])

    ranked = scores.most_common()
    top, top_n = ranked[0]
    second_n = ranked[1][1] if len(ranked) > 1 else 0
    dominant = top_n >= 2 * max(second_n, 1) or second_n == 0

    if cyclone and not dominant:
        return "compound", evidence + ["cyclone"]
    if not dominant:
        return "compound", evidence
    if cyclone and top_n < 2:
        return "compound", evidence + ["cyclone"]
    return top, evidence


def validate() -> int:
    """Score the rules against IFRC records that restate a curated event.

    The curated types are my own readings, so this measures agreement with the
    curated list rather than against ground truth. It still catches rules that
    fire on the wrong mechanism, which is what it is for.
    """
    import csv

    events = {e["ifrc_id"]: e for e in json.loads(
        (ROOT / "scripts" / "ifrc_flood_events.json").read_text())}
    audit = json.loads((ROOT / "scripts" / "ifrc_merge_audit.json").read_text())
    truth = {r["event"]: r["flood_type"] for r in csv.DictReader(
        (ROOT / "flood-events-2021-2026.csv").open()) if r["source"] == "curated"}

    agree = disagree = silent = 0
    misses: list[str] = []
    for a in audit:
        dup = a.get("duplicate_of")
        if not dup or dup not in truth:
            continue
        ev = events.get(a["ifrc_id"])
        if not ev:
            continue
        got, why = classify(f"{ev.get('name', '')}. {ev.get('summary', '')}")
        want = truth[dup]
        if not got:
            silent += 1
        elif got == want:
            agree += 1
        else:
            disagree += 1
            misses.append(f"  {got:<14} != {want:<14} {ev['name'][:40]:<42} [{', '.join(why[:3])}]")

    scored = agree + disagree
    print(f"validation against {scored + silent} IFRC records with a curated twin")
    print(f"  classified   : {scored}")
    print(f"  no evidence  : {silent}")
    if scored:
        print(f"  agreed       : {agree} ({100 * agree // scored}% of classified)")
        print(f"  disagreed    : {disagree}")
    if misses:
        print("\ndisagreements (classifier != curated):")
        print("\n".join(misses[:20]))
    return 0


def main() -> int:
    if "--validate" in sys.argv:
        return validate()
    events = json.loads((ROOT / "scripts" / "ifrc_flood_events.json").read_text())
    out = Counter()
    for e in events:
        ftype, _ = classify(f"{e.get('name', '')}. {e.get('summary', '')}")
        out[ftype or "unclassified"] += 1
    print(f"{len(events)} IFRC records")
    for k, v in out.most_common():
        print(f"  {k:<14} {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
