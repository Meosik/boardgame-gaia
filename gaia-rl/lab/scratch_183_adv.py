import gzip, json, sys, glob, os, collections
run = sys.argv[1]
adv = collections.Counter(); ex = []
for g in sorted(glob.glob(os.path.join(run, "pair-*", "game-*"))):
    facs = json.load(open(os.path.join(g, "result.json")))["factions"]
    with gzip.open(os.path.join(g, "decisions.jsonl.gz"), "rt") as f:
        for line in f:
            d = json.loads(line)
            s = json.dumps(d.get("chosen"))
            if "Advanced" in s or "advanced" in s:
                ch = (d.get("chosen") or {}).get("action") or {}
                adv[((ch.get("tech_tile_choice") or {}).get("kind"), ch.get("type"))] += 1
                if len(ex) < 3: ex.append(s[:300])
            if any("advanced_lead" in str(h) for h in d.get("switch_hits") or []):
                print("hit", facs[d["seat"]], d["round"], str(d["switch_hits"])[:300], s[:200])
print(sum(adv.values()), adv.most_common())
for e in ex: print(e)
