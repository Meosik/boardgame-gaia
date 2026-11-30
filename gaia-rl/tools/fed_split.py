#!/usr/bin/env python3
"""Per-seat federation power split, read from decision logs only (no engine replay).

Usage: fed_split.py [--summary-only] <run dir> [<run dir> ...]
Run dir layout: pair-*/game-*/{result.json, decisions.jsonl.gz}. Incomplete games are skipped.
Rebuilds each seat's structures from chosen.action, then for each FormFederation records
buildings, power inside, excess over 7, satellites and power left outside. Buildings placed
next to a federation join it. After the first federation, tracks power added inside vs outside.
"""
import argparse
import glob
import gzip
import json
import os
from statistics import mean

NEW_MINE = {
    "PlaceStartingStructure", "Build", "RoundBoosterTerraformBuild", "TwilightRangeBuild",
    "EclipseAsteroidMine", "SpaceGiantsBuildMine", "GleensBuildMine",
    "SpaceshipCreditTerraform", "PlaceLostPlanet",
}
BASE_POWER = {"Mine": 1, "TradingStation": 2, "ResearchLab": 2, "PlanetaryInstitute": 3,
              "Academy": 3, "SpaceStation": 1}
PI_START = {"Ivits", "HiveMind", "Hivemind"}


def parse_q(c):
    q, r = c.split(",")
    return int(q), int(r)


def dist(a, b):
    dq, dr = a[0] - b[0], a[1] - b[1]
    return max(abs(dq), abs(dr), abs(dq + dr))


def adjacent(c, fed):
    p = parse_q(c)
    return any(dist(p, parse_q(f)) == 1 for f in fed)


def power(kind, tile6):
    p = BASE_POWER.get(kind, 1)
    if tile6 and kind in ("PlanetaryInstitute", "Academy"):
        p += 1
    return p


class Seat:
    def __init__(self, faction):
        self.faction = faction
        self.st = {}
        self.fed = set()
        self.tile6 = False
        self.feds = []
        self.in_added = 0
        self.out_added = 0

    def split(self):
        i = sum(power(k, self.tile6) for c, k in self.st.items() if c in self.fed)
        o = sum(power(k, self.tile6) for c, k in self.st.items() if c not in self.fed)
        return i, o


def apply(seat, a):
    """Apply an action to the seat; return (new_coord or None)."""
    t = a.get("type")
    tc = a.get("tech_tile_choice")
    if isinstance(tc, dict) and tc.get("kind") == "Standard" and tc.get("tile") == 6:
        seat.tile6 = True
    c = a.get("coord")
    new = None
    if t == "PlaceStartingStructure":
        if c and c not in seat.st:
            seat.st[c] = "PlanetaryInstitute" if seat.faction in PI_START else "Mine"
            new = c
    elif t in NEW_MINE or (t == "PowerAction" and c):
        if c:
            seat.st[c] = "Mine"
            new = c
    elif t == "IvitsPlaceSpaceStation" and c:
        seat.st[c] = "SpaceStation"
        new = c
    elif t == "Upgrade" and c:
        to = a.get("to")
        if isinstance(to, dict):
            to = next(iter(to))
        seat.st[c] = to
    elif t == "RebellionFreeTradingStation" and c:
        seat.st[c] = "TradingStation"
    elif t == "TwilightFreeResearchLab" and c:
        seat.st[c] = "ResearchLab"
    elif t == "FiraksDowngradeResearchLab" and c:
        seat.st[c] = "TradingStation"
    return new


def bonus_coords(o):
    """All non-null bonus_build_coord values found anywhere in the action."""
    found = []
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "bonus_build_coord" and v:
                found.append(v)
            else:
                found.extend(bonus_coords(v))
    elif isinstance(o, list):
        for v in o:
            found.extend(bonus_coords(v))
    return found


def add_bonus(s, a):
    for c in bonus_coords(a):
        if c not in s.st:
            s.st[c] = "Mine"
            if s.fed and c not in s.fed and adjacent(c, s.fed):
                s.fed.add(c)


UNKNOWN = []


def process_game(gdir, run, out_rows, factions_seen):
    try:
        res = json.load(open(os.path.join(gdir, "result.json")))
    except (OSError, ValueError):
        return
    if not res.get("complete"):
        return
    facs = res["factions"]
    factions_seen.update(facs)
    seats = [Seat(f) for f in facs]
    with gzip.open(os.path.join(gdir, "decisions.jsonl.gz"), "rt") as fh:
        for step, line in enumerate(fh):
            d = json.loads(line)
            s = seats[d["seat"]]
            a = d["chosen"]["action"]
            if not isinstance(a, dict):
                continue
            before = s.split()
            if a.get("type") == "FormFederation":
                add_bonus(s, a)
                hexes = a.get("hexes") or []
                for h in hexes:
                    if h not in s.st:
                        UNKNOWN.append((os.path.basename(gdir), step, d["seat"], s.faction, h))
                inside = sum(power(s.st[h], s.tile6) for h in hexes if h in s.st)
                s.fed.update(hexes)
                s.fed.update(a.get("satellite_hexes") or [])
                _, out = s.split()
                s.feds.append((d["round"], len(hexes), inside, inside - 7,
                               len(a.get("satellite_hexes") or []), out))
                continue
            new = apply(s, a)
            if new and s.fed and new not in s.fed and adjacent(new, s.fed):
                s.fed.add(new)
            add_bonus(s, a)
            if s.feds:
                after = s.split()
                s.in_added += after[0] - before[0]
                s.out_added += after[1] - before[1]
    for i, s in enumerate(seats):
        ins, out = s.split()
        out_rows.append({
            "run": os.path.basename(run.rstrip("/")), "game": os.path.basename(gdir), "seat": i,
            "faction": s.faction, "feds": s.feds, "total": ins + out, "inside": ins,
            "outside": out, "in_added": s.in_added, "out_added": s.out_added,
            "groups": outside_groups(s),
        })


def outside_groups(s):
    """Connected components (distance 1) of non-federated structures."""
    left = [c for c in s.st if c not in s.fed]
    groups = []
    while left:
        comp, stack = [], [left.pop()]
        while stack:
            c = stack.pop()
            comp.append(c)
            near = [o for o in left if dist(parse_q(c), parse_q(o)) == 1]
            for o in near:
                left.remove(o)
            stack.extend(near)
        groups.append(sorted(comp))
    groups.sort()
    res = [(len(g), sum(power(s.st[c], s.tile6) for c in g), g) for g in groups]
    gaps = [min(dist(parse_q(a), parse_q(b)) for a in g1 for b in g2)
            for i, (_, _, g1) in enumerate(res) for (_, _, g2) in res[i + 1:]]
    return res, gaps


def fmt(r):
    f = " ".join("R%d b%d p%d %+d s%d out%d" % x for x in r["feds"])
    return "%s %s s%d %s feds=%d [%s] total=%d inside=%d outside=%d in_add=%d out_add=%d" % (
        r["run"], r["game"], r["seat"], r["faction"], len(r["feds"]), f, r["total"],
        r["inside"], r["outside"], r["in_added"], r["out_added"])


def m(xs):
    return "%.2f" % mean(xs) if xs else "n/a"


def summary(rows):
    n = len(rows)
    by = {0: 0, 1: 0, 2: 0, 3: 0}
    for r in rows:
        by[min(len(r["feds"]), 3)] += 1
    first = [r["feds"][0][3] for r in rows if r["feds"]]
    big = [r for r in rows if r["total"] >= 14]
    one = [r for r in rows if len(r["feds"]) == 1]
    print("SUMMARY seats=%d federations=%d" % (n, sum(len(r["feds"]) for r in rows)))
    print("seats by fed count: 0=%d 1=%d 2=%d 3+=%d" % (by[0], by[1], by[2], by[3]))
    print("mean excess at first federation: %s (n=%d)" % (m(first), len(first)))
    print("seats total>=14: %d, of which >=2 feds: %d" % (
        len(big), sum(1 for r in big if len(r["feds"]) >= 2)))
    print("1-fed seats (n=%d): mean total %s inside %s outside %s in_add_after_first %s "
          "out_add_after_first %s" % (
              len(one), m([r["total"] for r in one]), m([r["inside"] for r in one]),
              m([r["outside"] for r in one]), m([r["in_added"] for r in one]),
              m([r["out_added"] for r in one])))
    print("1-fed seats with end outside>=7: %d; outside 4-6: %d" % (
        sum(1 for r in one if r["outside"] >= 7),
        sum(1 for r in one if 4 <= r["outside"] <= 6)))


def report_unknown():
    print("unknown fed hexes: %d" % len(UNKNOWN))
    for u in UNKNOWN[:5]:
        print("  game %s step %d seat %d %s coord %s" % u)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--summary-only", action="store_true")
    args = ap.parse_args()
    rows, facs = [], set()
    for run in args.runs:
        for gdir in sorted(glob.glob(os.path.join(run, "pair-*", "game-*"))):
            process_game(gdir, run, rows, facs)
    if not args.summary_only:
        for r in rows:
            print(fmt(r))
    for r in rows:
        if len(r["feds"]) == 1 and r["outside"] >= 7:
            groups, gaps = r["groups"]
            print("OUT7 %s %s s%d %s outside_groups=%s min_gap=%s" % (
                r["run"], r["game"], r["seat"], r["faction"],
                [(b, p, c) for b, p, c in groups], gaps))
    print("factions seen: %s" % sorted(facs))
    summary(rows)
    report_unknown()


if __name__ == "__main__":
    main()
