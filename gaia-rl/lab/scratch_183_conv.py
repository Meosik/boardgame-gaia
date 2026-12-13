import gzip, json, sys, glob, os, collections
run = sys.argv[1]
KINDS = {"OreToCredit", "QicToOre", "PowerToOre", "PowerToQic", "KnowledgeToCredit", "OreToPower", "CreditsToQic", "PowerToKnowledge"}
after = collections.Counter(); n = 0; idle = []
for g in sorted(glob.glob(os.path.join(run, "pair-*", "game-*"))):
    facs = json.load(open(os.path.join(g, "result.json")))["factions"]
    rows = [json.loads(l) for l in gzip.open(os.path.join(g, "decisions.jsonl.gz"), "rt")]
    rows.sort(key=lambda r: int(r["step"]))
    for i, d in enumerate(rows):
        a = (d.get("chosen") or {}).get("action") or {}
        if a.get("type") != "FreeAction" or a.get("kind") not in KINDS:
            continue
        nxt = None
        for e in rows[i + 1:]:
            if e["seat"] != d["seat"]:
                continue
            b = (e.get("chosen") or {}).get("action") or {}
            if b.get("type") == "FreeAction":
                continue
            nxt = b.get("type"); break
        n += 1
        after[(a["kind"], nxt)] += 1
        if nxt in ("Pass", None):
            idle.append((os.path.basename(os.path.dirname(g)), d["step"], d["round"], facs[d["seat"]], a["kind"], a.get("count")))
print("conversions", n)
for k, v in sorted(after.items(), key=lambda x: -x[1]): print(k, v)
print("followed by pass/end", len(idle))
for x in idle: print(x)
