"""153 BalTaks: 1-step score tuples of mine-build vs upgrade candidates at chosen rows, plus legality/cost of both orders.
Memory is empty (Policies({})) - results are a no-memory rebuild. Read only.
  scratch_153_score_parts.py <game dir> <row,row,...> [faction]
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
    if not isinstance(a, dict):
        return str(a)[:30]
    extra = a.get('coord') or a.get('to') or a.get('track') or ''
    return f"{a.get('type')}:{extra}"[:40]


def is_mine(a):
    return (isinstance(a, dict) and a.get('coord') and 'Upgrade' not in str(a.get('type'))
            and any(w in str(a.get('type')) for w in ('Build', 'Mine')))


def is_upgrade(a):
    return isinstance(a, dict) and 'Upgrade' in str(a.get('type'))


def res(snap, seat):
    r = snap['state']['players'][seat]['resources']
    return {k: r.get(k) for k in ('ore', 'credits', 'knowledge', 'qic')}


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def follow(env_cls, seed, rows, i, first, second_pred, seat):
    """Replay to row i, play `first`, then pass through until seat's next own decision; is an action equal to second legal?"""
    env = env_cls(seed, 2000)
    for row in rows[:i]:
        env.step(row['decision_id'], row['index'])
    snap = json.loads(env.snapshot_json())
    env.step(snap['decision_id'], first)
    for _ in range(40):
        snap = json.loads(env.snapshot_json())
        if snap.get('player') == seat and 'ActionPhase' in str(snap['state']['phase']):
            break
        # opponents and own sub-decisions: first candidate (approximation; opponents may differ from the game)
        env.step(snap['decision_id'], 0)
    hit = [j for j, c in enumerate(snap['candidates']) if second_pred(c['action'])]
    return bool(hit), res(snap, seat)


def main():
    game = Path(sys.argv[1])
    want_rows = [int(x) for x in sys.argv[2].split(',')]
    want = sys.argv[3] if len(sys.argv) > 3 else 'BalTaks'
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    from four_factions.preparation import Policies, PolicyCache, blocked
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    seat = result['factions'].index(want)
    for i, row in enumerate(rows):
        if i > max(want_rows):
            break
        if i in want_rows:
            snap = json.loads(env.snapshot_json())
            cands = snap['candidates']
            scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, snap)
            order = sorted(range(len(scores)), key=lambda j: (blocked(scores[j]), -scores[j][0], j))
            print(f"== row{i} R{snap['state']['round']} res {res(snap, seat)} chose #{row['index']} {short(cands[row['index']]['action'])}")
            for rank, j in enumerate(order):
                a = cands[j]['action']
                if 'quiet' in sys.argv:
                    break
                if rank < 3 or is_mine(a) or is_upgrade(a):
                    print(f"  rank{rank} #{j} {short(a):40} blocked={blocked(scores[j])} score={str(scores[j])[:260]}")
            k = 1 if 'quiet' in sys.argv else 2
            mines = [j for j in order if is_mine(cands[j]['action']) and not blocked(scores[j])][:k]
            ups = [j for j in order if is_upgrade(cands[j]['action']) and not blocked(scores[j])][:k]
            if not mines or not ups:
                print(f"  no pair: unblocked mines {len(mines)} upgrades {len(ups)}")
            for m in mines:
                for u in ups:
                    ma, ua = cands[m]['action'], cands[u]['action']
                    ok1, r1 = follow(Environment, result['seed'], rows, i, m, lambda a, ua=ua: same(a, ua), seat)
                    ok2, r2 = follow(Environment, result['seed'], rows, i, u, lambda a, ma=ma: same(a, ma), seat)
                    print(f"  pair mine {short(ma)} / up {short(ua)}: mine->up legal-next-own-turn {ok1} res {r1} | up->mine {ok2} res {r2}")
        env.step(row['decision_id'], row['index'])


main()
