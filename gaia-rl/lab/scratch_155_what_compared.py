"""155: what the deep comparisons look at: plan family, action type of the distinct first moves, per round group (engine replay, read only)."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

GAME = Path.home()/'projects/gaia-lab/gaia-rl/runs/lab-155-openingneeds-one-game/pair-000/game-0-A02'
env = Environment(json.loads((GAME/'result.json').read_text())['seed'], 2000)
family, goals, new_by_family = collections.Counter(), collections.Counter(), collections.Counter()
first, legal, chosen = (collections.defaultdict(collections.Counter) for _ in range(3))
decisions = collections.Counter()


def name(a):
    kind = a['type']
    return f"{kind}:{a.get('to') or a.get('kind') or ''}" if kind in ('Upgrade', 'FreeAction') else kind


for line in gzip.open(GAME/'decisions.jsonl.gz', 'rt'):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    cands = snap['candidates']
    compared = row.get('compared') or []
    if row['round'] >= 1 and len(compared) >= 4:
        group = 'R1-3' if row['round'] <= 3 else 'R4-6'
        decisions[group] += 1
        seen = set()
        for c in compared:
            family[c['family']] += 1
            goals[str(c['goal']).split('@')[0].rstrip('0123456789-')] += 1
            if c['first'] not in seen:
                new_by_family[c['family']] += 1
            seen.add(c['first'])
        first[group].update({name(cands[i]['action']) for i in seen})          # decisions in which the type was looked at
        legal[group].update({name(c['action']) for c in cands})                # decisions in which the type was legal
        chosen[group][name(cands[row['index']]['action'])] += 1
    env.step(snap['decision_id'], row['index'])
print('decisions', dict(decisions))
print('family', family.most_common())
print('new first move by family', new_by_family.most_common())
print('goals', goals.most_common(22))
for group in decisions:
    print(group, 'type: looked at / legal / chosen (decisions)')
    for kind, n in legal[group].most_common():
        print('   ', kind, first[group][kind], n, chosen[group][kind])
