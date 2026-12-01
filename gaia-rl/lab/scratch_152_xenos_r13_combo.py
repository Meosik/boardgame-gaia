"""152 Xenos R1-R3: every combination of the recorded mine candidates (all 6 mine decisions changed together, start
mines and upgrades kept; an upgraded building moves with its mine), exact search for a 7-power group linked with
<= CAP satellites in the R4-start board. Read only.

Exact within its model: satellites only on empty space (no planet, structure, spaceship tile), own buildings
adjacent = linked; grown from each group by adding satellites next to the component (any connected federation
can be grown this way). Not modelled: later candidate sets changing with earlier choices, power tokens.

  scratch_152_xenos_r13_combo.py <game dir> [faction] [cap]
"""
import gzip
import itertools
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def min_sats(nb, room, own, cap):
    """Fewest satellites (<= cap) giving a connected own-building set of power >= 7; None if more."""
    seeds = set(own)
    gid, groups = {}, []
    for h in own:
        if h in gid:
            continue
        g, st = {h}, [h]
        while st:
            for n in nb[st.pop()]:
                if n in seeds and n not in g:
                    g.add(n)
                    st.append(n)
        for x in g:
            gid[x] = len(groups)
        groups.append(g)
    power = [sum(own[h] for h in g) for g in groups]
    if max(power) >= 7:
        return 0
    seen = set()
    level = []
    for i in range(len(groups)):
        level.append((frozenset([i]), frozenset()))
    for k in range(1, cap + 1):
        nxt = []
        for comp, sats in level:
            cells = set(sats).union(*(groups[i] for i in comp))
            for c in cells:
                for s in nb[c]:
                    if s in sats or not room(s):
                        continue
                    new_sats = sats | {s}
                    joined = set(comp) | {gid[n] for n in nb[s] if n in gid}
                    key = (new_sats, min(joined))
                    if key in seen:
                        continue
                    seen.add(key)
                    if sum(power[i] for i in joined) >= 7:
                        return k
                    nxt.append((frozenset(joined), new_sats))
        level = nxt
    return None


def main():
    game = Path(sys.argv[1])
    want = sys.argv[2] if len(sys.argv) > 2 else 'Xenos'
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    seat_of = result['factions'].index(want)
    decisions = []    # (chosen coord, [candidate coords])
    for row in rows:
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        if st['round'] > 3:
            break
        cands = snap['candidates']
        if seat == seat_of and 'ActionPhase' in str(st['phase']):
            ch = cands[row['index']]['action']
            if ch.get('coord') and 'Upgrade' not in str(ch.get('type')):
                opts = sorted({str(c['action']['coord']) for c in cands
                               if isinstance(c['action'], dict) and c['action'].get('coord')
                               and 'Upgrade' not in str(c['action'].get('type'))
                               and any(w in str(c['action'].get('type')) for w in ('Build', 'Mine'))})
                decisions.append((str(ch['coord']), opts))
        env.step(row['decision_id'], row['index'])
    st = json.loads(env.snapshot_json())['state']
    p = st['players'][seat_of]
    own = {str(s['hex']): tp._structure_power(s) for s in p['structures']}
    hexes = st['board']['hexes']
    ships = {str(c) for c in (st['board'].get('spaceship_tiles') or {}).values()}

    def room(c):
        cell = hexes.get(c)
        return cell is not None and not cell.get('planet') and not cell.get('structures') and c not in ships
    nb = {h: [str(n) for n in tp._hex_neighbors(h)] for h in hexes}
    for h in list(nb):
        nb[h] = [n for n in nb[h] if n in hexes]
    fixed = dict(own)
    moving = []
    for chosen, _ in decisions:
        moving.append(fixed.pop(chosen, 1))
    print(want, 'decisions', [(c, len(o)) for c, o in decisions], 'fixed', fixed, 'moving power', moving)
    t0 = time.time()
    played = min_sats(nb, room, own, cap)
    print('played layout: <=%d sats?' % cap, played)
    found, tried, layouts = [], 0, set()
    for combo in itertools.product(*(o for _, o in decisions)):
        if len(set(combo)) < len(combo) or any(c in fixed for c in combo):
            continue
        key = frozenset(zip(combo, moving))
        if key in layouts:
            continue
        layouts.add(key)
        alt = dict(fixed)
        alt.update(zip(combo, moving))
        tried += 1
        k = min_sats(nb, room, alt, cap)
        if k is not None:
            found.append((k, combo))
    found.sort()
    print(f'layouts {tried} | with <= {cap} sats: {len(found)} | {time.time()-t0:.1f}s')
    for k, combo in found[:10]:
        print('  ', k, combo)


if __name__ == '__main__':
    main()
