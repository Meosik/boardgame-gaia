"""150b R1-3 diagnosis (E409, theory phase, no weight conclusion):
(1) at each main-action decision with a legal unpruned mine, how many legal mine sites were neighbour / contested / far;
(2) per seat over R1-3: main actions by kind, research levels gained, base building power R1 start -> R4 start.

Neighbour: within 2 of an opponent mine/trading station that none of my buildings already covers (distance <= 2).
Contested (approximation): an opponent reaches it now (distance to its sites <= its navigation) and can pay the
terraforming ore (3/3/2/1 ore per step by terraforming level) plus 2 credits; Gaia needs 1 QIC, Transdim excluded.
"Needed first for the opponent's next build/upgrade/federation" is NOT checked. Far: the rest.

  scratch_150b_minesites.py <game dir>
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

MINE_TYPES = {'Build', 'RoundBoosterRangeBuild', 'RoundBoosterTerraformBuild', 'TwilightRangeBuild',
              'SpaceshipCreditTerraform', 'EclipseAsteroidMine'}
POWER = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 2, 'PlanetaryInstitute': 3, 'Academy': 3}


def is_mine(a):
    return isinstance(a, dict) and a.get('coord') and (a.get('type') in MINE_TYPES or a.get('type') == 'PowerAction')


def kind(s):
    k = s.get('kind')
    return next(iter(k)) if isinstance(k, dict) else k    # e.g. {'Academy': side}


def bpower(p):
    return sum(POWER.get(kind(s), 0) for s in p['structures'])


def rsum(p):
    return sum(p['research_tracks'].values())


def main():
    game = Path(sys.argv[1])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    dist = tp._hex_distance

    def contested(state, opp, coord):
        cell = state['board']['hexes'].get(coord) or {}
        kind = (cell.get('planet') or {}).get('planet_type')
        sites = tp._sites(opp)
        if not sites or kind is None or kind == 'Transdim':
            return False
        if min(dist(s, coord) for s in sites) > tp._reach(opp):
            return False
        r = opp['resources']
        if kind == 'Gaia':
            return r.get('qic', 0) >= 1 and r.get('credits', 0) >= 2 and r.get('ore', 0) >= 1
        steps = tp._terraform_steps(state, opp, kind) or 0
        per = {0: 3, 1: 3, 2: 2}.get(opp['research_tracks'].get('terraforming', 0), 1)
        return r.get('ore', 0) >= 1 + steps*per and r.get('credits', 0) >= 2

    dists = {f: [] for f in facs}
    acts = {f: Counter() for f in facs}
    pre = {f: [] for f in facs}
    start, end = {}, {}
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        rnd = state.get('round') or 0
        if rnd == 1 and not start:
            start = {facs[k]: (bpower(p), rsum(p)) for k, p in enumerate(state['players'])}
        if rnd >= 4 and not end:
            end = {facs[k]: (bpower(p), rsum(p)) for k, p in enumerate(state['players'])}
        if seat is not None and 1 <= rnd <= 3 and 'ActionPhase' in str(state.get('phase')) \
                and any(isinstance(c['action'], dict) and 'Pass' in str(c['action'].get('type')) for c in cands):
            f = facs[seat]
            me = state['players'][seat]
            a = cands[row['index']]['action']
            t = a.get('type') if isinstance(a, dict) else str(a)
            if t != 'FreeAction':
                acts[f]['mine' if is_mine(a) else t] += 1
                blocked = tp.prune_indices(snap)
                coords = {cands[j]['action']['coord'] for j, c in enumerate(cands) if is_mine(c['action']) and j not in blocked}
                allc = {c['action']['coord'] for c in cands if is_mine(c['action'])}    # before pruning (debate 1/1)
                if allc:
                    mine0 = tp._sites(me)
                    opps0 = [p for k, p in enumerate(state['players']) if k != seat]
                    tg0 = [s['hex'] for p in opps0 for s in p['structures'] if kind(s) in ('Mine', 'TradingStation')
                           and s.get('hex') and not any(dist(m, s['hex']) <= 2 for m in mine0)]
                    pre[f].append(sum(1 for c in allc if any(dist(c, h) <= 2 for h in tg0)
                                      or any(contested(state, p, c) for p in opps0)))
                if coords:
                    mine = tp._sites(me)
                    opps = [p for k, p in enumerate(state['players']) if k != seat]
                    targets = [s['hex'] for p in opps for s in p['structures'] if kind(s) in ('Mine', 'TradingStation')
                               and s.get('hex') and not any(dist(m, s['hex']) <= 2 for m in mine)]
                    n = c_ = far = 0
                    for c in coords:
                        if any(dist(c, h) <= 2 for h in targets):
                            n += 1
                        elif any(contested(state, p, c) for p in opps):
                            c_ += 1
                        else:
                            far += 1
                    dists[f].append((rnd, n, c_, far, 'chose_mine' if is_mine(a) else t))
        env.step(row['decision_id'], row['index'])
        if end:
            break
    for f in facs:
        d = dists[f]
        print('==', f, 'decisions with legal mine:', len(d))
        print('   neighbour counts', Counter(x[1] for x in d), 'contested', Counter(x[2] for x in d),
              'far', Counter(x[3] for x in d), 'neigh+cont', Counter(x[1]+x[2] for x in d))
        for x in d:
            print('     R%d n%d c%d f%d %s' % x)
        print('   PRE-PRUNE decisions with any mine', len(pre[f]), 'neigh+cont', Counter(pre[f]))
        print('   actions R1-3', dict(acts[f].most_common()))
        print('   power R1->R4', start.get(f, ('?',))[0], '->', end.get(f, ('?',))[0],
              ' research', start.get(f, (0, '?'))[1], '->', end.get(f, (0, '?'))[1])


if __name__ == '__main__':
    main()
