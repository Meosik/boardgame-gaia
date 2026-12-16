"""197: ore_terraform decisions with no allowed mine and no other mine-making candidate: used power actions,
bowl III power, ore, chosen; and for each such seat-round the seat's first action next round and whether the
1-step (id 6) / 2-step (id 2) terraform power actions were still free at that first turn."""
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
stats = collections.Counter()
for g in sorted((RUNS / 'lab-197-planbalance-oreterra-183seeds-r3').glob('pair-*/game-*')):
    res = json.loads((g / 'result.json').read_text())
    env = Environment(res['seed'], 2000)
    watch = {}   # seat -> round in which it was stuck
    for line in gzip.open(g / 'decisions.jsonl.gz', 'rt'):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        state, seat = snap['state'], snap['player']
        p = state['players'][seat]
        act = snap['candidates'][row['index']]['action']
        rd = state['round']
        if seat in watch and rd == watch[seat] + 1 and state.get('phase') and act.get('type') not in (None,):
            if 'Booster' not in str(act.get('type')) or True:
                used = state.get('used_power_actions')
                live = {c['action'].get('id') for c in snap['candidates'] if c['action'].get('type') == 'PowerAction'}
                pw = p['resources'].get('power') or {}
                print('   next R%d first: %s %s | terraform PA live: 1step=%s 2step=%s | used %s | bowl2 %s bowl3 %s ore %s' % (
                    rd, act.get('type'), act.get('id', ''), 6 in live, 2 in live, used,
                    pw.get('bowl2'), pw.get('bowl3'), p['resources'].get('ore')))
                stats['next_first_tfPA' if act.get('type') == 'PowerAction' and act.get('id') in (2, 6) else 'next_first_other'] += 1
                stats['next_tfPA_live' if (6 in live or 2 in live) else 'next_tfPA_not_live'] += 1
            del watch[seat]
        if 'ore_terraform' in (row.get('switch_hits') or []) and rd <= 2:
            ore0 = p['resources'].get('ore', 0)
            cheap, alts = 0, False
            for i, c in enumerate(snap['candidates']):
                a = c['action']
                if a.get('type') == 'Build' and a.get('coord') is not None:
                    o1 = json.loads(env.fork(snap['decision_id'], i).snapshot_json())['state']['players'][seat]['resources'].get('ore', 0)
                    cheap += ore0 - o1 < 4
                elif a.get('coord') is not None and a.get('type') not in ('Upgrade', 'FormFederation'):
                    alts = True
            if cheap == 0 and not alts:
                print('%s %s R%d %s chose %s%s | used PA %s | res %s | tf%d nav%d' % (
                    g.parent.name, g.name, rd, p['faction'], act.get('type'), act.get('id', ''),
                    state.get('used_power_actions'), {k: v for k, v in p['resources'].items() if v},
                    p['research_tracks'].get('terraforming', 0), p['research_tracks'].get('navigation', 0)))
                stats['stuck'] += 1
                watch[seat] = rd
        env.step(row['decision_id'], row['index'])
print(dict(stats))
