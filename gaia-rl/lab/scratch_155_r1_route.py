"""BalTaks round 1 from a given row, always playing the top live move of the E491 ranking (no search); the opponents repeat their recorded
moves, or pass a charge / take the first recorded-type move when theirs is not legal (then the line says so).  Read only.
  scratch_155_r1_route.py <game dir> <row>
"""
import gzip
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
if len(sys.argv) > 3:           # a folder with another teacher_patches.py (the version before the change)
    sys.path.insert(0, sys.argv[3])


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'tech_tile_choice') if a.get(k) not in (None, ''))


def main():
    game, start = Path(sys.argv[1]), int(sys.argv[2])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_formtokens_creditpaths')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    env = Environment(result['seed'], 2000)
    for row in rows[:start]:
        env.step(row['decision_id'], row['index'])
    me = result['factions'].index('BalTaks')
    queue = {s: [r['chosen']['action'] for r in rows[start:] if r['seat'] == s and r['chosen']['action'].get('type') != 'ChargePower'] for s in range(4)}
    pol = Policies({}, cache=PolicyCache(), shared_factions=True)
    for _ in range(60):
        snap = json.loads(env.snapshot_json())
        st, seat, act = snap['state'], snap.get('player'), [c['action'] for c in snap['candidates']]
        if st['round'] != 1 or (seat == me and st['players'][me]['passed']):
            break
        if any(a.get('type') == 'ChargePower' for a in act):
            j = next(j for j, a in enumerate(act) if a.get('type') == 'ChargePower' and a.get('accept'))
        elif seat == me:
            scores = pol.rank(env, snap)
            live = [j for j in range(len(act)) if not blocked(scores[j])]
            j = max(live, key=lambda j: scores[j][0])
            p = st['players'][me]
            r, w = p['resources'], p['resources']['power']
            print(f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']} gaia {p['research_tracks']['gaia']} "
                  f"| live {len(live)} | {short(act[j])}")
        else:
            want = queue[seat].pop(0) if queue[seat] else None
            j = next((j for j, a in enumerate(act) if a == want), None)
            if j is None:
                print('   opponent', seat, 'recorded move not legal', short(want or {}))
                j = next((j for j, a in enumerate(act) if a.get('type') == 'Pass'), 0)
        env.step(snap['decision_id'], j)
    p = json.loads(env.snapshot_json())['state']['players'][me]
    print('END', [s['kind'] for s in p['structures']], 'gaia', p['research_tracks']['gaia'], {k: p['resources'][k] for k in ('ore', 'credits', 'knowledge', 'qic')})


main()
