"""197: every R1-R3 mine that paid >= 3 extra ore: game, step, round, faction, tf level, extra ore,
switch_hits of that decision, Darkanian terraforming supply, blocked reasons on the chosen candidate."""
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
import teacher_patches as tp  # noqa: E402

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
name = sys.argv[1] if len(sys.argv) > 1 else 'lab-197-planbalance-oreterra-183seeds-r3'
for g in sorted((RUNS / name).glob('pair-*/game-*')):
    result = json.loads((g / 'result.json').read_text())
    if not result.get('complete'):
        continue
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
    for row in rows:
        snap = json.loads(env.snapshot_json())
        state, seat = snap['state'], snap['player']
        p = state['players'][seat]
        act = snap['candidates'][row['index']]['action']
        if act.get('type') in ('Build', 'PowerAction') and act.get('coord') is not None and 1 <= state['round'] <= 3:
            ore0 = p['resources'].get('ore', 0)
            env.step(row['decision_id'], row['index'])
            ore1 = json.loads(env.snapshot_json())['state']['players'][seat]['resources'].get('ore', 0)
            extra = ore0 - ore1 - (1 if act.get('type') == 'Build' else 0)
            if extra >= 3:
                sup = None
                if p['faction'] == 'Darkanians':
                    try:
                        sup = tp.darkanian_terraforming(snap)
                    except Exception as e:  # noqa: BLE001
                        sup = 'err:' + type(e).__name__
                print(g.parent.name, g.name, 'step', row['step'], 'R%d' % state['round'], p['faction'], act.get('type'),
                      'tf', p['research_tracks'].get('terraforming', 0), 'extra', extra, 'ore', ore0,
                      'hits', row.get('switch_hits'), 'supply', sup,
                      'blocked', (row.get('blocked_reasons') or {}) if isinstance(row.get('blocked_reasons'), dict) else str(row.get('blocked_reasons'))[:120])
            continue
        env.step(row['decision_id'], row['index'])
