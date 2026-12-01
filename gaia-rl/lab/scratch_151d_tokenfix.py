"""151d: at action turns before a seat's first federation where building power >= threshold but no FormFederation
is legal: (1) the fewest extra bowl-1 power tokens (state edit, from_state_json) that make a FormFederation legal;
(2) whether paid token supply was on the menu (OreToPower / power-action token candidates: legal, pruned, compared)
and the fewest OreToPower steps (engine forks) after which a FormFederation is legal. Read only.

  scratch_151d_tokenfix.py <game dir>
"""
import copy
import gzip
import json
import os
import sys
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python'), str(LAB/'baseline-teacher-20260917'), str(LAB/'tools')]

POWER = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 2, 'Academy': 3, 'PlanetaryInstitute': 3}


def kind(s):
    k = s['kind']
    return next(iter(k)) if isinstance(k, dict) else str(k)


def atype(c):
    a = c['action']
    if isinstance(a, dict) and a.get('type') == 'FreeAction':
        return f"{a.get('kind')}{a.get('count')}"
    return a.get('type') if isinstance(a, dict) else str(a)


def has_fed(cands):
    return any(atype(c) == 'FormFederation' for c in cands)


def token_supply(cands):
    """Indices of candidates that add power tokens: OreToPower* free actions, power action 7 (3 power -> 2 tokens,
    engine.rs:10320)."""
    out = []
    for j, c in enumerate(cands):
        t = atype(c) or ''
        a = c['action']
        if t.startswith('OreToPower') or (t == 'PowerAction' and a.get('id') == 7):
            out.append(j)
    return out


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
    types_shown = False
    for i, row in enumerate(rows):
        snap = json.loads(env.snapshot_json())
        cands = snap['candidates']
        if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
            sys.exit(f'row {i}: replay diverged')
        state, seat = snap['state'], snap.get('player')
        rnd = state.get('round') or 0
        if seat is not None and 1 <= rnd <= 5 and 'ActionPhase' in str(state.get('phase')) \
                and any('Pass' in str(atype(c)) for c in cands):
            p = state['players'][seat]
            need = tp._fed_threshold(p)
            bp = sum(POWER.get(kind(s), 0) for s in p['structures'])
            if not p.get('federated_hexes') and bp >= need and not has_fed(cands):
                if not types_shown:
                    print('action types', sorted({str(atype(c)) for c in cands}))
                    print('free actions', sorted({json.dumps(c['action'])[:80] for c in cands if atype(c) == 'FreeAction'}))
                    types_shown = True
                pw = p['resources']['power']
                tokens = pw['bowl1'] + pw['bowl2'] + pw['bowl3']
                # (1) extra tokens by state edit
                extra = None
                for k in range(1, 11):
                    st = copy.deepcopy(state)
                    st['players'][seat]['resources']['power']['bowl1'] += k
                    try:
                        e2 = Environment.from_state_json(json.dumps(st), 2000)
                    except Exception as ex:  # noqa: BLE001
                        extra = f'err {ex}'[:60]
                        break
                    if has_fed(json.loads(e2.snapshot_json())['candidates']):
                        extra = k
                        break
                # (2) paid supply on the menu and OreToPower chain
                sup = token_supply(cands)
                blocked = tp.prune_indices(snap)
                comp = {c.get('first') for c in row.get('compared') or []}
                sup_desc = [f"{atype(cands[j])}{'/pruned' if j in blocked else ''}{'/compared' if j in comp else ''}"
                            for j in sup]
                ore_steps = None
                e3 = env
                for n in range(1, p['resources']['ore'] + 1):
                    s3 = json.loads(e3.snapshot_json())
                    js = [j for j, c in enumerate(s3['candidates']) if atype(c) == 'OreToPower1']
                    if not js:
                        break
                    e3 = e3.fork(s3['decision_id'], js[0])
                    if has_fed(json.loads(e3.snapshot_json())['candidates']):
                        ore_steps = n
                        break
                print(f"{facs[seat]} R{rnd} row{i} bp {bp}/{need} tokens {tokens} ore {p['resources']['ore']} "
                      f"+tokens-to-legal {extra} ore-steps-to-legal {ore_steps} supply {sup_desc}")
        env.step(row['decision_id'], row['index'])


if __name__ == '__main__':
    main()
