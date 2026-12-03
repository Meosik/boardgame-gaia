"""154: could a seat get its missing credits / ore from a power action or a federation token instead of converting?
For one faction, every action decision: stock, bowls, power a burn could still bring to bowl 3, power actions 3 (2 ore) and
4 (7 credits) - legal / taken by (seat, row) / too little power, rank and score when legal, compared or not, what was played.
At each federation: the token choices with rank and compared values.  Then, for all seats, who took which power action per round.
Ranking = today's common rules with fresh memory (not the game's own scores); compared values are the game's log. Read only.
  scratch_154_power_fed_money.py <game dir> <faction>
"""
import gzip
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    game, who = Path(sys.argv[1]), sys.argv[2]
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fedtokens_fedup2_targetmine')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    env, facs = Environment(result['seed'], 2000), result['factions']
    taken, used = {}, defaultdict(list)
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        a = snap['candidates'][row['index']]['action']
        rnd = st['round']
        if seat is not None and 'ActionPhase' in str(st['phase']):
            if facs[seat] == who:
                cands, r = snap['candidates'], st['players'][seat]['resources']
                w = r['power']
                compared = {c.get('first'): c.get('value') for c in row.get('compared') or []}
                scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                live = sorted((j for j in range(len(scores)) if not blocked(scores[j])), key=lambda j: (-scores[j][0], j))

                def place(j):
                    s = f"score {scores[j][0]:.1f} rank {live.index(j)}/{len(live)}" if not blocked(scores[j]) else f'BLOCKED {scores[j][1]}'
                    return s + (f' COMPARED {compared[j]}' if j in compared else '')
                notes = []
                for pid, name in ((4, '7c'), (3, '2o')):
                    js = [j for j, c in enumerate(cands) if c['action'].get('type') == 'PowerAction' and c['action'].get('id') == pid]
                    if js:
                        notes.append(f'{name}: legal {place(js[0])}')
                    elif pid in st['used_power_actions']:
                        notes.append(f'{name}: taken {taken.get((rnd, pid))}')
                    else:
                        notes.append(f'{name}: free, not enough power')
                played = {k: v for k, v in a.items() if k in ('type', 'id', 'kind', 'coord', 'to', 'track', 'count')}
                print(f"row{i} R{rnd} c{r['credits']} o{r['ore']} k{r['knowledge']} q{r['qic']} bowls {w['bowl1']}/{w['bowl2']}/{w['bowl3']} "
                      f"(with burning {w['bowl3']+w['bowl2']//2}) | {' | '.join(notes)} | played {played}")
                if a.get('type') == 'FormFederation':
                    print('   supply', st['research_board'].get('federation_tokens'), 'taken token', a.get('token'))
                    for j, c in enumerate(cands):
                        b = c['action']
                        if b.get('type') == 'FormFederation' and b['hexes'] == a['hexes'] and b['satellite_hexes'] == a['satellite_hexes']:
                            print('   token', b.get('token'), place(j), 'PLAYED' if j == row['index'] else '')
            if a.get('type') == 'PowerAction':
                taken[rnd, a['id']] = facs[seat], i
                used[rnd].append((i, facs[seat], a['id']))
        env.step(row['decision_id'], row['index'])
    for rnd in sorted(used):
        print(f'R{rnd} power actions (row, seat, id):', used[rnd])


main()
