"""197: at ore_terraform decisions with no cheap Build mine: which other mine-making candidates (coord, not Build/Upgrade)
were legal, what was chosen, terraforming/navigation level, booster held."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
os.environ['GAIA_FEDERATION_SATELLITE_CAP'] = '4,5'
os.environ['GAIA_FEDERATION_ONE_ROUTE'] = '1'
ROOT = Path('/home/sohegi/projects/gaia-work/gaia-rl')
sys.path[:0] = [str(ROOT / 'python'), str(ROOT / 'baseline-teacher-20260917'), str(ROOT / 'tools')]
from gaia_rl import Environment  # noqa: E402

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
alt_types = collections.Counter()
chosen = collections.Counter()
levels = collections.Counter()
boosters = collections.Counter()
n = with_alt = 0
for g in sorted((RUNS / 'lab-197-planbalance-oreterra-183seeds-r3').glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    env = Environment(res['seed'], 2000)
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        if 'ore_terraform' in (row.get('switch_hits') or []):
            state, seat = snap['state'], snap['player']
            p = state['players'][seat]
            ore0 = p['resources'].get('ore', 0)
            cheap = 0
            alts = set()
            for i, c in enumerate(snap['candidates']):
                a = c['action']
                t = a.get('type')
                if t == 'Build' and a.get('coord') is not None:
                    o1 = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']['players'][seat]['resources'].get('ore', 0)
                    if ore0 - o1 < 4:
                        cheap += 1
                elif a.get('coord') is not None and t not in ('Upgrade', 'FormFederation'):
                    alts.add(t + (':%s' % a.get('id') if t == 'PowerAction' else ''))
            if cheap == 0:
                n += 1
                with_alt += bool(alts)
                alt_types.update(alts)
                act = snap['candidates'][row['index']]['action']
                ct = act.get('type') + (':%s' % act.get('id') if act.get('type') == 'PowerAction' else '')
                chosen[(ct, 'alt' if alts else 'noalt')] += 1
                rt = p['research_tracks']
                levels['tf%d nav%d' % (rt.get('terraforming', 0), rt.get('navigation', 0))] += 1
                boosters[p.get('booster')] += 1
        env.step(row['decision_id'], row['index'])
print('no-cheap decisions', n, 'with another mine-making candidate', with_alt)
print('alt types', dict(alt_types.most_common()))
print('chosen', dict(chosen.most_common()))
print('levels', dict(levels.most_common()))
print('booster held', dict(boosters.most_common()))
