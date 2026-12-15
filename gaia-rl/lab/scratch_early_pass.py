"""Early pass check: at every Pass decision, replay the state and list the legal non-pass main actions
(build/upgrade/federation/power action/research/ship) and the seat's resources. Args: run names."""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
from gaia_rl import Environment

RUNS = Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs')
SKIP = {'Pass', 'FreeAction', 'ChargePower', 'PassAndBooster'}
names = sys.argv[1:] or ['lab-192e-formedmine-all-seed2-one-game']
first = True
for name in names:
    for g in sorted((RUNS / name).glob('pair-*/game-*')):
        res = json.loads((g / 'result.json').read_text())
        fac = res['factions']
        env = Environment(res['seed'], 2000)
        rows = [json.loads(l) for l in gzip.open(g / 'decisions.jsonl.gz', 'rt')]
        for r in rows:
            a = (r.get('chosen') or {}).get('action') or {}
            if a.get('type') == 'Pass' and r['round'] >= 1:
                snap = json.loads(env.snapshot_json())
                if first:
                    p0 = snap['state']['players'][r['seat']]
                    print('player keys', list(p0.keys()))
                    print('cand0', str(snap['candidates'][0])[:300])
                    first = False
                cands = snap.get('candidates') or []
                kinds = collections.Counter()
                for c in cands:
                    act = (c.get('action') if isinstance(c, dict) else None) or c
                    act = act.get('action', act) if isinstance(act, dict) else act
                    t = act.get('type') if isinstance(act, dict) else str(act)[:20]
                    if t not in SKIP:
                        kinds[t] += 1
                p = snap['state']['players'][r['seat']]
                if not kinds:
                    env.step(r['decision_id'], r['index'])
                    continue
                print(name[4:9], 'R%d step%d %-12s' % (r['round'], r['step'], fac[r['seat']]),
                      json.dumps(p.get('resources'))[:160], dict(kinds.most_common(6)))
                print('   ', [json.dumps(c.get('action'))[:70] for c in cands if c.get('action', {}).get('type') not in SKIP][:4])
                print('    blocked', {k[:50]: v for k, v in (r.get('blocked_reasons') or {}).items()})
            env.step(r['decision_id'], r['index'])
