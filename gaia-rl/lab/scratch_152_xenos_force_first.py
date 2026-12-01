"""152 Xenos: replay with the first R1 mine forced to another coord, every other move followed by action match (stop
where a recorded move is not legal). Collect engine mine candidates at each later Xenos mine decision in R1-R3,
list the coords not in the original record, and run the exact <= cap satellite search over all combinations.
Read only.

  scratch_152_xenos_force_first.py <game dir> <forced coord> [faction] [cap]
"""
import gzip
import itertools
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'),
                str(ROOT/'tools'), str(ROOT/'lab')]


def is_mine(a):
    return (isinstance(a, dict) and a.get('coord') and 'Upgrade' not in str(a.get('type'))
            and any(w in str(a.get('type')) for w in ('Build', 'Mine')))


def run(game, forced, want, record):
    """Replay; forced=None keeps the record. Returns (decisions [(chosen, opts)], final state, stop note)."""
    result = json.loads((game/'result.json').read_text())
    from gaia_rl import Environment
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    seat_of = result['factions'].index(want)
    decisions, done, note = [], forced is None, 'R4 start reached'
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if st['round'] > 3:
            break
        cands = snap['candidates']
        want_action = row['chosen']['action']
        idx = next((j for j, c in enumerate(cands) if c['action'] == want_action), None)
        xen_main = seat == seat_of and 'ActionPhase' in str(st['phase'])
        if xen_main and is_mine(want_action):
            opts = sorted({str(c['action']['coord']) for c in cands if is_mine(c['action'])})
            if not done:
                idx = next((j for j, c in enumerate(cands) if is_mine(c['action']) and str(c['action']['coord']) == forced
                            and c['action'].get('type') == want_action.get('type')), None)
                if idx is None:
                    return decisions, st, f'row{i}: forced {forced} not legal, opts {opts}'
                done = True
            if idx is not None:
                decisions.append((str(cands[idx]['action']['coord']), opts))
        if idx is None:
            note = f'row{i} R{st["round"]} seat {result["factions"][seat] if seat is not None else seat}: recorded {want_action.get("type")} {want_action.get("coord", "")} not legal; res {st["players"][seat]["resources"]}'
            if xen_main and is_mine(want_action):
                decisions.append((None, opts))
            return decisions, st, note
        env.step(snap['decision_id'], idx)
    return decisions, json.loads(env.snapshot_json())['state'], note


def main():
    game, forced = Path(sys.argv[1]), sys.argv[2]
    want = sys.argv[3] if len(sys.argv) > 3 else 'Xenos'
    cap = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    import teacher_patches as tp
    from scratch_152_xenos_r13_combo import min_sats
    orig, _, _ = run(game, None, want, True)
    seen = {c for _, opts in orig for c in opts}
    dec, st, note = run(game, forced, want, False)
    print('stop:', note)
    for k, (chosen, opts) in enumerate(dec):
        new = [c for c in opts if c not in seen]
        print(f'  decision {k}: played {chosen} | engine mine cands {len(opts)} | new vs record {new}')
    result = json.loads((game/'result.json').read_text())
    p = st['players'][result['factions'].index(want)]
    own = {str(s['hex']): tp._structure_power(s) for s in p['structures']}
    hexes = st['board']['hexes']
    ships = {str(c) for c in (st['board'].get('spaceship_tiles') or {}).values()}

    def room(c):
        cell = hexes.get(c)
        return cell is not None and not cell.get('planet') and not cell.get('structures') and c not in ships
    nb = {h: [n for n in map(str, tp._hex_neighbors(h)) if n in hexes] for h in hexes}
    print('state round', st['round'], 'own', own, '| played layout <=%d sats:' % cap, min_sats(nb, room, own, cap))
    played = [c for c, _ in dec if c is not None]
    fixed = {h: v for h, v in own.items() if h not in played[1:]}
    moving = [own.get(c, 1) for c in played[1:]]
    alts = [opts for c, opts in dec[1:] if c is not None]
    found, n = [], 0
    for combo in itertools.product(*alts):
        if len(set(combo)) < len(combo) or any(c in fixed for c in combo):
            continue
        n += 1
        alt = dict(fixed)
        alt.update(zip(combo, moving))
        k = min_sats(nb, room, alt, cap)
        if k is not None:
            found.append((k, combo))
    found.sort()
    print(f'combos of later decisions {n} | <= {cap} sats: {len(found)}', found[:5])


main()
