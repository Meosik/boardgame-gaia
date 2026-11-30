"""150b R1-3: main actions chosen while a mine was legal (now, or only earlier in the same turn's conversions).
Per turn: category of the chosen action X, mine legal at the X decision itself, and whether X is still on the menu at
the next own main turn in a fork that builds the first legal mine instead (other seats replay their recorded action
when it is on the menu; a record not on the menu is consumed, candidate 0 is played and the comparison is reported
'unknown'; extra decisions (charge offers from the mine) take candidate 0). Read only, lab build.

  scratch_150b_alt.py <game dir> [max_round]
"""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]
from scratch_150b_mines import is_mine  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))


def main_turn(snap):
    return 'ActionPhase' in str(snap['state'].get('phase')) and any(
        isinstance(c['action'], dict) and 'Pass' in str(c['action'].get('type')) for c in snap['candidates'])


def category(a):
    t = str(a.get('type'))
    s = json.dumps(a).lower()
    if 'Pass' in t:
        return 'pass'
    if 'Upgrade' in t:
        return 'upgrade'
    if 'Research' in t or 'Advance' in t or 'research' in s:
        return 'research-terraform-nav' if ('terraform' in s or 'navigation' in s) else 'research-other'
    if t in ('PowerAction', 'QicAction') or 'tech' in s or 'Tile' in t:
        return 'contested-candidate'
    return 'unverified'


def same(a, b):
    if 'Pass' in str(a.get('type')):
        return 'Pass' in str(b.get('type'))
    return a == b


def x_after_mine(env, did, mine_idx, seat, x, rows, i, actors):
    branch = env.fork(did, mine_idx)
    j = i + 1
    subst = False
    for _ in range(120):
        snap = json.loads(branch.snapshot_json())
        if not snap.get('candidates'):
            return 'end'
        if snap['player'] == seat and main_turn(snap):
            if subst:
                return 'unknown'
            return 'yes' if any(isinstance(c['action'], dict) and same(x, c['action']) for c in snap['candidates']) else 'no'
        while j < len(rows) and actors[j] == seat:
            j += 1
        pick = 0
        if j < len(rows) and actors[j] == snap['player']:
            m = [k for k, c in enumerate(snap['candidates']) if c['action'] == rows[j]['chosen']['action']]
            if m:
                pick = m[0]
            else:
                subst = True
            j += 1
        branch.step(snap['decision_id'], pick)
    return 'limit'


def main():
    game = Path(sys.argv[1])
    last = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3(
        result['seed'], bgg_openings=True, shared_factions=True)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    env = Environment(result['seed'], 2000)
    actors = []
    for row in rows:
        actors.append(json.loads(env.snapshot_json()).get('player'))
        env.step(row['decision_id'], row['index'])
    env = Environment(result['seed'], 2000)
    pend = {}
    table = {f: Counter() for f in facs}
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands, seat = snap['candidates'], snap.get('player')
        if cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        rnd = snap['state'].get('round') or 0
        if seat is not None and 1 <= rnd <= last and main_turn(snap):
            a = cands[row['index']]['action']
            blocked = tp.prune_indices(snap)
            live = [j for j, c in enumerate(cands) if is_mine(c['action']) and j not in blocked]
            t = a.get('type') if isinstance(a, dict) else str(a)
            if t == 'FreeAction':
                if live:
                    pend[seat] = True
                env.step(row['decision_id'], row['index'])
                continue
            before = pend.pop(seat, False)
            if not is_mine(a) and (live or before):
                f, cat = facs[seat], category(a)
                after = x_after_mine(env, snap['decision_id'], live[0], seat, a, rows, i, actors) if live else 'n/a'
                table[f][(cat, 'now' if live else 'only-before', after)] += 1
                print(f"{f} R{rnd} {t} {cat} mine_now={bool(live)} x_after_mine={after} "
                      f"{json.dumps(a, separators=(',', ':'))[:110]}")
        env.step(row['decision_id'], row['index'])
    for f in facs:
        print('==', f, sum(table[f].values()))
        for k, v in sorted(table[f].items()):
            print('  ', k, v)


if __name__ == '__main__':
    main()
