"""E516 on recorded games (ranking only, no rollouts, empty memory, read only): burn_short - every decision that loses a burn, whether the burn was
PLAYED or ranked first, the seat's next moves in the same round and what leads now; charge_tie - every tie, what was played and the bowls after.
  scratch_156_burn_charge_check.py <game dir> [<game dir> ...]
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


def short(a):
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def bowls(p):
    w = p['resources']['power']
    return f"{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"


def main():
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    from four_factions.preparation import Policies, PolicyCache, best_index
    factory = getattr(tp, next(n for n in dir(tp) if n.endswith('_fednext_passalt_tsonward')))
    total = Counter()
    for game in map(Path, sys.argv[1:]):
        result = json.loads((game/'result.json').read_text())
        factory(result['seed'], bgg_openings=True, shared_factions=True)
        env, facs, count = Environment(result['seed'], 2000), result['factions'], Counter()
        rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
        print('##', game.parts[-3])
        for i, row in enumerate(rows):
            snap = json.loads(env.snapshot_json())
            st, seat, act = snap['state'], snap.get('player'), [c['action'] for c in snap['candidates']]
            played = act[row['index']]
            burn, charge = any(tp._free_kind(a, 'BurnPower') for a in act), any(a['type'] == 'ChargePower' for a in act)
            if seat is not None and st['round'] >= 1 and (burn or charge):
                tp._guide.update(burn_short=False, charge_tie=False)
                off = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
                tp._guide.update(burn_short=True, charge_tie=True)
                on = tp.charge_tie_scores(env, snap, tp.burn_short_scores(env, snap, off))
                a, b = best_index(off, range(len(off))), best_index(on, range(len(on)))
                p = st['players'][seat]
                head = f"row{i} {facs[seat]} R{st['round']} {bowls(p)} o{p['resources']['ore']} c{p['resources']['credits']}"
                if burn:
                    out = [j for j in range(len(act)) if blocked(on[j]) and not blocked(off[j])]
                    count['burn open'] += any(tp._free_kind(x, 'BurnPower') and not blocked(off[j]) for j, x in enumerate(act))
                    count['burn blocked'] += bool(out)
                    count['burn played'] += tp._free_kind(played, 'BurnPower')
                    count['burn played, now blocked'] += row['index'] in out
                    count['burn first, now blocked'] += a in out
                    count['nothing but passes and conversions left'] += bool(out) and all(
                        act[j]['type'] in ('Pass', 'FreeAction') for j in range(len(act)) if not blocked(on[j]))
                    if row['index'] in out or a in out:
                        then = [short(r['chosen']['action']) for r in rows[i+1:] if r['seat'] == seat and r['round'] == st['round']
                                and r['chosen']['action']['type'] != 'ChargePower'][:3]
                        print(head, 'PLAYED' if row['index'] in out else 'played '+short(played)+' | ranked', short(act[a]), '| first now', short(act[b]),
                              '| really followed by', then)
                else:
                    count['charge decisions'] += 1
                    if a != b:
                        count['ties now accepted'] += 1
                        count['ties now accepted, declined then'] += played['accept'] is False
                        q = json.loads(env.fork(snap['decision_id'], b).snapshot_json())['state']['players'][seat]
                        print(head, 'TIE vp', q['vp']-p['vp'], bowls(p), '->', bowls(q), '| played accept', played['accept'])
            env.step(row['decision_id'], row['index'])
        print(dict(count))
        total += count
    print('all', dict(total))


main()
