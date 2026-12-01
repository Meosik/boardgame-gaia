"""152: BalTaks R6 — which pruning family removed each mine candidate (Build/Mine with a coord).
Replays the game, rebuilds prune_indices' families (same code path, families returned) and, for every
blocked mine candidate, names the families that list it as out (only families with a survivor count).

  scratch_152_baltaks_r6_prune.py <game dir> <faction> <round>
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


def families_of(tp, snapshot):
    """Copy of tp.prune_indices up to the blocked set, returning (families, fed_block, convs, blocked)."""
    state, actor = snapshot['state'], snapshot.get('player')
    player = state['players'][actor]
    candidates = snapshot['candidates']
    families = {'mine': (set(), set()), 'power_tf': (set(), set())}
    tiers = {i: t for i, c in enumerate(candidates) if (t := tp._prune_tile(state, player, c['action'])) is not None}
    groups = {}
    for i in tiers:
        base = {k: v for k, v in candidates[i]['action'].items() if k != 'tech_tile_choice'}
        groups.setdefault(json.dumps(base, sort_keys=True, default=str), []).append(i)
    tile_out = set()
    for idxs in groups.values():
        best = min(tiers[i] for i in idxs)
        tile_out |= {i for i in idxs if tiers[i] > best}
    families['tile'] = (set(tiers), tile_out)
    for i, c in enumerate(candidates):
        for name, test in (('mine', tp._prune_mine), ('power_tf', tp._prune_power_tf)):
            verdict = test(state, player, c['action'])
            if verdict is not None:
                families[name][0].add(i)
                if verdict:
                    families[name][1].add(i)
    feds = {i for i, c in enumerate(candidates) if c['action'].get('type') == 'FormFederation'}
    families['fed'] = (feds, tp._prune_feds(state, player, candidates))
    g = tp._guide
    if g.get('cut_bad'):
        adv, by_base = {}, {}
        for i, c in enumerate(candidates):
            if isinstance(c['action'], dict) and c['action'].get('tech_tile_choice') is not None:
                base = {k: v for k, v in c['action'].items() if k != 'tech_tile_choice'}
                by_base.setdefault(json.dumps(base, sort_keys=True, default=str), []).append(i)
                if (v := tp._bad_advanced(state, player, c['action'])) is not None:
                    adv[i] = v
        adv_out = set()
        for idxs in by_base.values():
            if any(not adv.get(i) for i in idxs):
                adv_out |= {i for i in idxs if adv.get(i)}
        families['cut_adv'] = ({i for idxs in by_base.values() for i in idxs}, adv_out)
    if g.get('fed_spread'):
        pre = set()
        for members, out in families.values():
            if members - out:
                pre |= out
        mm, mo, um, uo = tp._fed_spread_out(state, player, candidates, pre)
        families['fed_spread_mine'] = (mm, mo)
        families['fed_spread_up'] = (um, uo)
    if g.get('fed_gather'):
        pre = set()
        for members, out in families.values():
            if members - out:
                pre |= out
        families['fed_gather_mine'] = tp._fed_gather_out(state, player, candidates, g['fed_gather'], pre)
    blocked = set()
    for members, out in families.values():
        if members - out:
            blocked |= out
    fed_block, ore_keep = tp._fed_tokens_out(state, actor, candidates)
    return families, fed_block, blocked


def mine_rule(tp, state, player, action):
    """Which P-rule of tp._prune_mine fires (mirrors its order)."""
    from economy.teacher import RING, path_distance
    from four_factions.value import navigation
    coord = action['coord']
    kind = state['board']['hexes'][coord]['planet']['planet_type']
    starts = [s['hex'] for s in player['structures']]
    qic = max(0, (path_distance(state, starts, coord)-navigation(player)+1)//2) if starts else 0
    if kind == 'Gaia':
        return f'P4(gaia,qic{qic + 1},have{player["resources"]["qic"]})'
    if qic >= 2:
        return f'P2(qic{qic})'
    steps = tp._terraform_steps(state, player, kind) or 0
    return f'P1(steps{steps},tf{player["research_tracks"].get("terraforming", 0)})'


def main():
    game, want, rnd = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    facs = result['factions']
    d = tp._hex_distance
    total = Counter()
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        if (seat is not None and facs[seat] == want and state['round'] == rnd
                and 'ActionPhase' in str(state.get('phase'))):
            p = state['players'][seat]
            fed = {str(h) for h in p.get('federated_hexes') or []}
            outside = [s['hex'] for s in p['structures'] if str(s['hex']) not in fed]
            fams, fed_block, blocked = families_of(tp, snap)
            full = tp.prune_indices(snap)
            per = Counter()
            n_pre = n_post = 0
            for j, c in enumerate(cands):
                ca = c['action']
                if not isinstance(ca, dict) or not ca.get('coord') or 'Upgrade' in str(ca.get('type')):
                    continue
                if not any(w in str(ca.get('type')) for w in ('Build', 'Mine')):
                    continue
                k = 'J' if any(d(ca['coord'], h) <= 1 for h in fed) else (
                    'G' if any(d(ca['coord'], h) <= 2 for h in outside) else 'F')
                n_pre += 1
                if j not in full:
                    n_post += 1
                    continue
                who = [n for n, (m, o) in fams.items() if j in o and (m - o)]
                if 'mine' in who:
                    who[who.index('mine')] = 'mine/' + mine_rule(tp, state, p, ca)
                if j in fed_block and j not in blocked:
                    who.append('fed_tokens')
                if not who:
                    who = ['other(convs?)']
                key = k + ':' + '+'.join(who)
                per[key] += 1
                total[key] += 1
            a = cands[row['index']]['action']
            t = a.get('type') if isinstance(a, dict) else str(a)
            print(f"R{rnd} row{i} {t} | mine pre {n_pre} post {n_post} | cut {dict(per)}")
        env.step(row['decision_id'], row['index'])
    print('TOTAL', dict(total))


if __name__ == '__main__':
    main()
