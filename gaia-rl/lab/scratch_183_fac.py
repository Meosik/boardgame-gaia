import gzip, json, sys, glob, os, collections
run, want = sys.argv[1], set(sys.argv[2].split(","))
for g in sorted(glob.glob(os.path.join(run, "pair-*", "game-*"))):
    facs = json.load(open(os.path.join(g, "result.json")))["factions"]
    for s, fac in enumerate(facs):
        if fac not in want:
            continue
        seq = collections.defaultdict(list)
        with gzip.open(os.path.join(g, "decisions.jsonl.gz"), "rt") as f:
            for line in f:
                d = json.loads(line)
                if d["seat"] != s:
                    continue
                a = (d.get("chosen") or {}).get("action") or {}
                t = a.get("type")
                if t in ("ChargePower", "FreeAction", "Pass"):
                    continue
                tag = {"ResearchAdvance": "R:" + str(a.get("track"))[:4], "PowerAction": "P:" + str(a.get("action") or a.get("kind"))[:10],
                       "Upgrade": "U:" + str(a.get("to"))[:5], "Build": "M"}.get(t, t[:12])
                seq[d["round"]].append(tag)
        print(os.path.basename(os.path.dirname(g)), fac, dict(seq))
