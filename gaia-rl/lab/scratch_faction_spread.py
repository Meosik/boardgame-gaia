"""E565: every seat of recorded games beside the targets (3 federations, power 11 at the end of R3 and 22 at the end), then the same by faction.
Power = buildings' own power value; the Bescods' big buildings count 4 with their institute (rulebook).  Replay of the logs, read only.
Run with scratch_162_run.py (engine copy).   scratch_faction_spread.py <run dir> [...]"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import charge_rounds as cr  # noqa: E402
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402

tp._guide.update(qic_reach=False, track_income=False, lf_tables=True)      # the settings of charge_rounds.main (E565 debate)

POWER = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 2, 'PlanetaryInstitute': 3, 'Academy': 3}


def kinds(p):
    return Counter(next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind'] for s in p['structures'])


def power(p):
    k = kinds(p)
    tile = 6 in set(p.get('tech_tiles') or ())-set(p.get('covered_tech_tiles') or ())      # standard tile: big buildings count 4
    big = 4 if tile or (p['faction'] == 'Bescods' and k['PlanetaryInstitute']) else 3
    return sum(n*(big if POWER.get(b) == 3 else POWER.get(b, 0)) for b, n in k.items())


seats = []
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        result = json.loads(file.read_text())
        if not result.get('complete', True):
            continue
        env, rows = Environment(result['seed'], 2000), defaultdict(lambda: {'feds': [], 'sat': [], 'at': {}, 'big': None})
        snap = json.loads(env.snapshot_json())
        for line in gzip.open(file.parent/'decisions.jsonl.gz', 'rt'):
            row = json.loads(line)
            seat, rnd, a = snap['player'], snap['state']['round'], snap['candidates'][row['index']]['action']
            if a['type'] == 'FormFederation':
                rows[seat]['feds'].append(rnd)
                rows[seat]['sat'].append(len(a['satellite_hexes']))
            to = next(iter(a['to'])) if isinstance(a.get('to'), dict) else a.get('to')
            if a['type'] == 'Upgrade' and to in ('PlanetaryInstitute', 'Academy') and not rows[seat]['big']:
                rows[seat]['big'] = f'{to[:2]}{rnd}'
            env.step(row['decision_id'], row['index'])
            snap = json.loads(env.snapshot_json())
            for i, p in enumerate(snap['state']['players']):
                rows[i]['at'][rnd] = (power(p), sum(kinds(p).values()), p['resources']['ore'], p['resources']['credits'])
        try:
            charges = {int(s): v[1]-v[0] for s, v in cr.game_charges(file.parent)[1].items()}
        except Exception as error:  # an old game the charge table cannot read
            print(run.name, 'no charges:', type(error).__name__, error)
            charges = {}
        for i, p in enumerate(snap['state']['players']):
            r = rows[i]
            seats.append({'game': run.name[4:8].strip('-'), 'who': p['faction'], 'feds': len(r['feds']), 'first': r['feds'][0] if r['feds'] else None,
                          'sat': r['sat'], 'r3': r['at'].get(3, (0, 0, 0, 0)), 'end': r['at'][max(r['at'])], 'big': r['big'], 'charges': charges.get(i)})

for s in sorted(seats, key=lambda s: (s['who'], s['game'])):
    print(s['who'], s['game'], 'feds', s['feds'], 'first R', s['first'], 'sat', s['sat'], 'big', s['big'],
          'R3 power/buildings', s['r3'][:2], 'end power/buildings/ore/credits', s['end'], 'charges', s['charges'] and round(s['charges'], 1))
print()
by = defaultdict(list)
for s in seats:
    by[s['who']].append(s)
avg = lambda group, f: round(mean(v), 1) if (v := [f(s) for s in group if f(s) is not None]) else None
for who, g in sorted(by.items(), key=lambda kv: -mean(s['feds'] for s in kv[1])):
    print(f"{who}: games {len(g)} feds {avg(g, lambda s: s['feds'])} (3+: {sum(s['feds'] >= 3 for s in g)}) first R {avg(g, lambda s: s['first'])} "
          f"first sat {avg(g, lambda s: s['sat'][0] if s['sat'] else None)} R3 power {avg(g, lambda s: s['r3'][0])} buildings {avg(g, lambda s: s['r3'][1])} "
          f"end power {avg(g, lambda s: s['end'][0])} charges {avg(g, lambda s: s['charges'])}")
