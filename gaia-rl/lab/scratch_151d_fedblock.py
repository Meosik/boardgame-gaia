"""151d: action turns before a seat's first federation where building power >= threshold but no FormFederation is
legal. Per turn: distance-1 components (power), the cheapest way to reach the threshold by joining components
(Prim from each component, satellites per join = hex distance - 1, straight-line estimate ignoring planets),
power tokens in bowls 1-3, and how many legal mines (after pruning) would cut that satellite count. Read only.

  scratch_151d_fedblock.py <game dir>
"""
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]

POWER = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 2, 'Academy': 3, 'PlanetaryInstitute': 3}
MINE_TYPES = ('Build', 'RoundBoosterRangeBuild', 'RoundBoosterTerraformBuild', 'TwilightRangeBuild',
              'SpaceshipCreditTerraform', 'EclipseAsteroidMine')


def kind(s):
    k = s['kind']
    return next(iter(k)) if isinstance(k, dict) else str(k)


def components(blds, d):
    comps, seen = [], set()
    for i in range(len(blds)):
        if i in seen:
            continue
        comp, todo = [], [i]
        seen.add(i)
        while todo:
            j = todo.pop()
            comp.append(blds[j])
            for k in range(len(blds)):
                if k not in seen and d(blds[j][0], blds[k][0]) == 1:
                    seen.add(k)
                    todo.append(k)
        comps.append(comp)
    return comps


def cheapest(blds, need, d):
    """Fewest satellites to gather >= need power (Prim from every component). (satellites, power) or None."""
    comps = components(blds, d)
    best = None
    for start in range(len(comps)):
        inside, power, sats = {start}, sum(p for _, p in comps[start]), 0
        while power < need:
            options = [(min(d(a, b) for a, _ in comps[c] for k in inside for b, _ in comps[k]) - 1, c)
                       for c in range(len(comps)) if c not in inside]
            if not options:
                break
            cost, c = min(options)
            inside.add(c)
            sats += cost
            power += sum(p for _, p in comps[c])
        if power >= need and (best is None or sats < best[0]):
            best = (sats, power)
    return best


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    d = tp._hex_distance
    shown = False
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        rnd = state.get('round') or 0
        if seat is not None and 1 <= rnd <= 5 and 'ActionPhase' in str(state.get('phase')) \
                and any(isinstance(c['action'], dict) and 'Pass' in str(c['action'].get('type')) for c in cands):
            p = state['players'][seat]
            if not shown:
                print('resources keys', sorted(p['resources']))
                shown = True
            need = tp._fed_threshold(p)
            blds = [(str(s['hex']), POWER.get(kind(s), 0)) for s in p['structures']]
            bp = sum(x for _, x in blds)
            legal = any(isinstance(c['action'], dict) and c['action'].get('type') == 'FormFederation' for c in cands)
            if not p.get('federated_hexes') and bp >= need and not legal:
                res = p['resources']
                tokens = sum(v for k, v in res.items() if 'power' in k.lower() and isinstance(v, int))
                cost = cheapest(blds, need, d)
                blocked = tp.prune_indices(snap)
                cut = 0
                for j, c in enumerate(cands):
                    a = c['action']
                    if j in blocked or not isinstance(a, dict) or a.get('type') not in MINE_TYPES or not a.get('coord'):
                        continue
                    after = cheapest(blds + [(str(a['coord']), 1)], need, d)
                    if cost is None or (after and after[0] < cost[0]):
                        cut += 1
                print(f"{facs[seat]} R{rnd} row{i} power {bp}/{need} comps "
                      f"{[sum(x for _, x in c) for c in components(blds, d)]} cheapest(sats,power) {cost} "
                      f"tokens {tokens} {dict((k, v) for k, v in res.items() if 'power' in k.lower())} "
                      f"mines-that-cut {cut}")
        env.step(row['decision_id'], row['index'])


if __name__ == '__main__':
    main()
