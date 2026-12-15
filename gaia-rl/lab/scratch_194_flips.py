"""194 review: seats whose first-federation-by-R3 flipped between 193 and 194, with 194 new-switch hits per seat."""
import collections
import gzip
import json
from pathlib import Path

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
NEW = ('approach', 'fed_adjacent', 'fed_sat5')


def load(name):
    out = {}
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        fed, hits = {}, collections.defaultdict(collections.Counter)
        for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
            r = json.loads(line)
            s = int(r['seat'])
            for h in r.get('switch_hits') or []:
                if h in NEW:
                    hits[s][h] += 1
            a = (r.get('chosen') or {}).get('action') or {}
            if a.get('type') == 'FormFederation':
                fed.setdefault(s, int(r['round']))
        for i, f in enumerate(res['factions']):
            out[(res['seed'], f)] = (fed.get(i), dict(hits[i]))
    return out


old, new = load('lab-193-fedroom-183seeds-r3'), load('lab-194-approach-fedadj-183seeds-r3')
tot = collections.Counter()
for k in sorted(new):
    fo, fn = old[k][0], new[k][0]
    oo, on = fo is not None and fo <= 3, fn is not None and fn <= 3
    h = new[k][1]
    grp = 'lost' if oo and not on else 'gained' if on and not oo else 'same'
    tot[(grp, bool(h))] += 1
    if grp != 'same' or h:
        print('%-6s %-22s %-13s 193 R%s -> 194 R%s hits %s' % (grp, k[0], k[1], fo, fn, h))
print(dict(tot))
