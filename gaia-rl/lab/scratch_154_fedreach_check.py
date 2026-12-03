"""154 replay with the real ranking of the ..._fedseed_fedreach_formtokens factory (E475), rank only, no rollouts, read only:
  every action before a seat's first federation - the fed_seed move, its place in the rebuilt task list, whether 154 compared it,
  and the leading move with fed_reach off / on; every formation form_tokens blocks that 154 played - what leads instead;
  the time of the rankings off / on.
  scratch_154_fedreach_check.py <game dir>
"""
import gzip
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def short(a):
    return f"{a.get('type')} {a.get('coord') or a.get('track') or a.get('ship') or ''} {a.get('to') or ''}".strip()


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    getattr(tp, next(n for n in dir(tp) if n.endswith('_fedseed_fedreach_formtokens')))(result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache
    import parallel_search as ps
    env, facs, count, spent = Environment(result['seed'], 2000), result['factions'], Counter(), Counter()

    def rank(snap, **guide):
        tp._guide.update(guide)
        pol = Policies({}, cache=PolicyCache(), shared_factions=True)
        t = time.perf_counter()
        scores = pol.rank(env, snap)
        spent[str(guide)] += time.perf_counter()-t
        return pol, scores, sorted((j for j in range(len(scores)) if not blocked(scores[j])), key=lambda j: (-scores[j][0], j))

    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if seat is not None and 'ActionPhase' in str(st['phase']):
            cands, who, played = snap['candidates'], facs[seat], row['chosen']['action']
            if played.get('type') in tp.FORM_TOKENS_TYPES:
                _, _, off = rank(snap, form_tokens=False, fed_reach=True)
                _, scores, on = rank(snap, form_tokens=True, fed_reach=True)
                if blocked(scores[row['index']]):
                    print(f"FORM row{i} {who} R{st['round']} {short(played)} blocked | led {short(cands[off[0]]['action'])} -> "
                          f"{[(short(cands[j]['action']), round(scores[j][0], 1)) for j in on[:3]]}")
            if not st['players'][seat].get('federated_hexes'):
                _, _, off = rank(snap, form_tokens=False, fed_reach=False)
                pol, scores, on = rank(snap, form_tokens=False, fed_reach=True)
                tp._guide['form_tokens'] = True
                count[who, 'decisions'] += 1
                count[who, 'leader changes'] += off[0] != on[0]
                pick = tp.fed_seed_index(snap, scores)
                text = ''
                if pick is not None:
                    tasks, _ = ps._planned_tasks(env, snap, pol.memory, scores, pol, {'shared_factions': True, 'bgg_openings': True})
                    place = next((k for k, t in enumerate(tasks) if t.first == pick), None)
                    new = pick not in {c.get('first') for c in row.get('compared') or []}
                    count[who, 'pick'] += 1
                    count[who, 'new'] += new
                    count[who, 'place>3'] += place is None or place > 3
                    text = f"seed {short(cands[pick]['action'])} rank {on.index(pick)} task {place}{' NEW' if new else ''}{' PLAYED' if pick == row['index'] else ''}"
                lead = f" | leader {short(cands[off[0]]['action'])} -> {short(cands[on[0]]['action'])}" if off[0] != on[0] else ''
                if text or lead:
                    print(f"row{i} {who} R{st['round']} played {short(played)} | {text}{lead}")
                if i in (100, 112):
                    for j in on:
                        a = cands[j]['action']
                        if a.get('type') in tp.TARGET_MINE_TYPES or a.get('type') == 'Upgrade':
                            print(f"      {short(a)} rank off {off.index(j)} on {on.index(j)} score {scores[j][0]:.2f}")
        env.step(row['decision_id'], row['index'])
    for key in sorted(count):
        print(*key, count[key])
    for key, t in spent.items():
        print(key, f'{t:.1f} s')


main()
