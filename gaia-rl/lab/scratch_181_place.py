import gzip, json, glob, sys

R = '/home/sohegi/projects/gaia-lab/gaia-rl/runs/'
for f in sorted(glob.glob(R + (sys.argv[1] if len(sys.argv) > 1 else 'lab-181-place-own3-one-game') + '/pair-*/game-*/decisions.jsonl.gz')):
    for l in gzip.open(f):
        d = json.loads(l)
        if str(d['round']) != '0':
            continue
        ch = d.get('chosen')
        cands = d.get('candidates') or []
        act = None
        if isinstance(ch, int) and ch < len(cands):
            act = cands[ch]
        print(d['seat'], d.get('switch_hits'), str(ch)[:80], '|', json.dumps(act)[:140])
