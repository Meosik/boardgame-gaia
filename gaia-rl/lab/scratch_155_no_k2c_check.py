"""155 replay with the E491 ranking (no knowledge -> credits before round 6): over every action decision before round 6, is any such
conversion left live, is every candidate blocked; and the top of the ranking at given rows.  Rank only, no rollouts, read only.
  scratch_155_no_k2c_check.py <game dir> [<row> ...]
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def main():
    game, want = Path(sys.argv[1]), {int(x) for x in sys.argv[2:]}
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_formtokens_creditpaths')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env = Environment(result['seed'], 2000)
    legal = live = empty = 0
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, act = snap['state'], [c['action'] for c in snap['candidates']]
        k2c = [j for j, a in enumerate(act) if a.get('kind') == 'KnowledgeToCredit']
        if snap.get('player') is not None and 'ActionPhase' in str(st['phase']) and (k2c and st['round'] < 6 or i in want):
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            legal += 1
            empty += all(blocked(s) for s in scores)
            if any(not blocked(scores[j]) for j in k2c) and st['round'] < 6:
                live += 1
                print('LIVE row', i, st['round'], [short(act[j]) for j in k2c if not blocked(scores[j])])
            if i in want:
                print(f"== row{i} played {short(act[row['index']])}")
                for j in sorted((j for j in range(len(act)) if not blocked(scores[j])), key=lambda j: -scores[j][0])[:6]:
                    print('   ', short(act[j]), round(scores[j][0], 2), str(scores[j][1])[:120])
        env.step(row['decision_id'], row['index'])
    print('decisions with the conversion legal', legal, 'left live', live, 'all blocked', empty)


main()
