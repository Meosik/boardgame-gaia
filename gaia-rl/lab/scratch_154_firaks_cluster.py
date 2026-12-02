"""154 Firaks R1-R3: what fed_cluster does to the real ranking (debate E470) - link delta per legal mine, scores before
and after the rule, the swap, and the final rank / compared slot of each mine.  Rank only, no rollouts, read only.
  scratch_154_firaks_cluster.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import teacher_patches as tp
from gaia_rl import Environment
from current_actions.conservation import blocked

seen = []
rule = tp.fed_cluster_scores


def traced(env, snapshot, scores):
    out = rule(env, snapshot, scores)
    seen.append((snapshot, list(scores), list(out), out is not scores))
    return out


tp.fed_cluster_scores = traced
game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
getattr(tp, next(n for n in dir(tp) if n.endswith('_fedup2_targetmine')))(result['seed'], bgg_openings=True, shared_factions=True)
from four_factions.preparation import Policies, PolicyCache
env = Environment(result['seed'], 2000)
seat = result['factions'].index('Firaks')
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row = json.loads(line)
    if row['round'] > 3:
        break
    snap = json.loads(env.snapshot_json())
    if snap.get('player') == seat and 'ActionPhase' in str(snap['state']['phase']):
        cands = snap['candidates']
        builds = [j for j, c in enumerate(cands) if c['action'].get('type') == 'Build']
        if builds:
            seen.clear()
            final = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            hits = [s for s in seen if s[0] is snap]
            p = snap['state']['players'][seat]
            print(f"row{i} R{row['round']} part on {bool(tp._part(p, 'fed_cluster'))} rule calls {len(hits)} of {len(seen)}")
            if hits:
                _, before, after, fired = hits[-1]
                link = tp._link_costs(snap['state'], [str(s['hex']) for s in p['structures']], set())
                order = sorted(range(len(final)), key=lambda j: (blocked(final[j]), -final[j][0], j))
                compared = {c.get('first') for c in row['compared']}
                print('   fired', fired)
                for j in sorted(builds, key=lambda j: -before[j][0]):
                    print(f"   {cands[j]['action']['coord']} delta {link(str(cands[j]['action']['coord']))} before {before[j][0]:.2f}{' BLOCKED' if blocked(before[j]) else ''} "
                          f"after {after[j][0]:.2f} final {final[j][0]:.2f} rank {order.index(j)}{' compared' if j in compared else ''}{' PLAYED' if j == row['index'] else ''}")
    env.step(row['decision_id'], row['index'])
