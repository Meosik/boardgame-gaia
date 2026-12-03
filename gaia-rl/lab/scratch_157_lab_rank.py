"""157: where the quick ranking puts the best station -> lab move, at every decision (round >= 2) of one faction where it is legal and was not played.
Ranking only, empty memory, no rollouts, read only.  scratch_157_lab_rank.py <game dir> <faction>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    from four_factions.preparation import Policies, PolicyCache
    game, faction = Path(sys.argv[1]), sys.argv[2]
    result = json.loads((game/'result.json').read_text())
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fednext_passalt_tsonward')))(result['seed'], bgg_openings=True, shared_factions=True)
    env, seat = Environment(result['seed'], 2000), result['factions'].index(faction)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row, s = json.loads(line), json.loads(env.snapshot_json())
        act = [c['action'] for c in s['candidates']]
        labs = [j for j, a in enumerate(act) if a['type'] == 'TwilightFreeResearchLab' or (a['type'] == 'Upgrade' and a.get('to') == 'ResearchLab')]
        if s.get('player') == seat and s['state']['round'] >= 2 and labs and row['index'] not in labs:
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, s)
            free = [j for j in labs if not blocked(scores[j])]
            r = s['state']['players'][seat]['resources']
            head = f"row{i} R{s['state']['round']} o{r['ore']} c{r['credits']} labs {len(labs)} open {len(free)}"
            if free:
                best = max(free, key=lambda j: scores[j][0])
                ahead = {json.dumps({k: v for k, v in act[j].items() if k in ('type', 'coord', 'to', 'id', 'track', 'kind')}) for j in range(len(act))
                         if not blocked(scores[j]) and scores[j][0] > scores[best][0]}
                print(head, '| score', [str(x)[:70] for x in scores[best][:2]], '| different moves ahead', len(ahead), '| played', [str(x)[:70] for x in scores[row['index']][:2]])
            else:
                print(head, '| why blocked', {str(scores[j][1])[:90] for j in labs})
        env.step(row['decision_id'], row['index'])


main()
