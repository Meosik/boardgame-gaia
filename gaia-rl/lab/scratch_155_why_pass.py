"""Experiment 155 (its ONE game): the decisions in which a comparison started with a pass - which place brought it in, the quick score of the
pass against the best other move, what won.  Re-ranked with today's code and an empty memory (no rollouts), read only.
  scratch_155_why_pass.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_formtokens_creditpaths')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env, count, gaps = Environment(result['seed'], 2000), Counter(), []
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        compared = row.get('compared') or []
        if row['round'] >= 1 and len(compared) >= 4:
            snap = json.loads(env.snapshot_json())
            act = [c['action'] for c in snap['candidates']]
            passes = [c for c in compared if act[c['first']]['type'] == 'Pass']
            if passes:
                scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                best = {}
                for j, s in enumerate(scores):
                    if not blocked(s):
                        best[act[j]['type']] = max(best.get(act[j]['type'], -1e9), s[0])
                order = sorted(best, key=lambda k: -best[k])
                others = [c for c in compared if act[c['first']]['type'] != 'Pass' and c['value'] is not None]
                won = act[row['index']]['type'] == 'Pass'
                place = passes[0]['family']
                count['decisions'] += 1
                count[f'brought in by {place}'] += 1
                count[f'brought in by {place}, pass played'] += won
                count['boosters compared > 1'] += len({c['first'] for c in passes}) > 1
                count[f'pass is kind no. {order.index("Pass")+1 if "Pass" in order else "blocked"} by quick score'] += 1
                rest = [best[k] for k in order if k != 'Pass']
                count['only the pass is open'] += not rest
                count['every other open move scores below 0'] += bool(rest) and max(rest) < 0
                if others and passes[0]['value'] is not None:
                    gap = max(c['value'] for c in others)-max(c['value'] for c in passes if c['value'] is not None)
                    gaps.append(round(gap, 1))
                r = snap['state']['players'][snap['player']]['resources']
                print(f"row{i} R{row['round']} seat{row['seat']} o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} {place} played {act[row['index']]['type']}"
                      f" | {[(k, round(best[k], 1)) for k in order[:3]]} gap {gaps[-1] if others else None}")
        env.step(row['decision_id'], row['index'])
    print(json.dumps(count, indent=0))
    print('best other value - pass value', sorted(gaps))


main()
