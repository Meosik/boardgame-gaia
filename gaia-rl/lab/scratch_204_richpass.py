"""204: (1) rich passes (R5 Itars, R5 Taklons, R6 Geodens): which candidates the pruning tables blocked, by family;
(2) every Itars standard-tile choice: tiles offered, their _tile_class / tier, the one taken.

  scratch_204_richpass.py [run name]
"""
import ast
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

RUNS = Path.home()/'projects/gaia-lab/gaia-rl/runs'
RUN = sys.argv[1] if len(sys.argv) > 1 else 'lab-204-gimt-e823-one-game'
os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_RESOURCE_BALANCE='1', GAIA_FEDERATION_SATELLITE_CAP='4,5',
                  GAIA_FEDERATION_ONE_ROUTE='1')
HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RUNS/(RUN + '-engine')), str(HERE/'baseline-teacher-20260917'), str(HERE/'tools')]
sys.path.insert(3, str(HERE/'python'))

import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402
sys.path.insert(0, str(HERE/'lab'))


def families_of(tp, snapshot):
    """prune_indices up to `blocked`, keeping the families (current code: _fed_spread_out returns (members, out))."""
    state, actor = snapshot['state'], snapshot.get('player')
    player, candidates = state['players'][actor], snapshot['candidates']
    families = {'mine': (set(), set()), 'power_tf': (set(), set())}
    tiers = {i: t for i, c in enumerate(candidates) if (t := tp._prune_tile(state, player, c['action'])) is not None}
    groups = {}
    for i in tiers:
        groups.setdefault(json.dumps(tp._prune_tile_base(candidates[i]['action']), sort_keys=True, default=str), []).append(i)
    tile_out = set()
    for idxs in groups.values():
        best = min(tiers[i] for i in idxs)
        tile_out |= {i for i in idxs if tiers[i] > best}
    families['tile'] = (set(tiers), tile_out)
    for i, c in enumerate(candidates):
        for name, test in (('mine', tp._prune_mine), ('power_tf', tp._prune_power_tf)):
            v = test(state, player, c['action'])
            if v is not None:
                families[name][0].add(i)
                if v:
                    families[name][1].add(i)
    feds = {i for i, c in enumerate(candidates) if c['action'].get('type') == 'FormFederation'}
    families['fed'] = (feds, tp._prune_feds(state, player, candidates))
    if tp._guide.get('cut_bad'):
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
    if tp._guide.get('fed_spread'):
        pre = set()
        for members, out in families.values():
            if members - out:
                pre |= out
        families['fed_spread_mine'] = tp._fed_spread_out(state, player, candidates, pre)
    blocked = set()
    for members, out in families.values():
        if members - out:
            blocked |= out
    fed_block, _ = tp._fed_tokens_out(state, actor, candidates)
    families['fed_tokens'] = (set(range(len(candidates))), fed_block)
    families['fed_up'] = (set(range(len(candidates))), tp._fed_up_out(state, actor, candidates))
    if tp._guide.get('prune_convs', True):
        families['convs'] = (set(range(len(candidates))), tp._prune_convs(state, player, candidates))
    return families, fed_block, blocked

game = sorted((RUNS/RUN).glob('pair-*/game-*'))[0]
res = json.loads((game/'result.json').read_text())
F = res['factions']
spec = json.load(open(HERE/'tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json'))
kw = spec['kwargs'] if isinstance(spec['kwargs'], dict) else ast.literal_eval(spec['kwargs'])
tp.teacher_current(res['seed'], **kw)
env = Environment(res['seed'], 2000)
rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
RICH = {(5, 'Itars'), (5, 'Taklons'), (6, 'Geodens')}


def short(a):
    if not isinstance(a, dict):
        return str(a)[:40]
    t = a.get('type', '?')
    extra = a.get('coord') or a.get('to') or a.get('track') or a.get('action') or a.get('tile') or ''
    tc = a.get('tech_tile_choice')
    if isinstance(tc, dict):
        extra = f"{extra} tile{tc.get('tile')}"
    return f'{t}:{extra}'[:50]


for i, row in enumerate(rows):
    snap = json.loads(env.snapshot_json())
    cands = snap['candidates']
    if row['index'] >= len(cands) or cands[row['index']]['action'] != row['chosen']['action']:
        sys.exit(f'row {i}: replay diverged')
    state, seat = snap['state'], snap.get('player')
    if seat is not None:
        fac, rnd, chosen = F[seat], state['round'], row['chosen']['action']
        p = state['players'][seat]
        if (rnd, fac) in RICH and isinstance(chosen, dict) and chosen.get('type') == 'Pass':
            fams, fed_block, blocked = families_of(tp, snap)
            full = tp.prune_indices(snap)
            r = p['resources']
            print(f"\n== R{rnd} step {row['step']} {fac} pass ore{r['ore']} cr{r['credits']} kn{r['knowledge']} qic{r['qic']}: "
                  f"cands {len(cands)}, blocked {len(full)}")
            per = Counter()
            for j in sorted(full):
                who = [n for n, (m, o) in fams.items() if j in o and (m - o)] or (['fed_tokens'] if j in fed_block else ['convs/other'])
                per[('+'.join(who), short(cands[j]['action']).split(':')[0])] += 1
            for k, v in per.most_common():
                print(f'  blocked {v:2d}  {k[0]:20s} {k[1]}')
            kept = Counter(short(c['action']).split(':')[0] for j, c in enumerate(cands) if j not in full)
            print('  left:', dict(kept))
            for j, c in enumerate(cands):
                a = c['action']
                if j not in full and isinstance(a, dict) and a.get('type') in ('Build', 'Upgrade') and a.get('coord'):
                    h = state['board']['hexes'].get(a['coord'], {}).get('planet') or {}
                    kind = h.get('planet_type')
                    steps = tp._terraform_steps(state, p, kind) if kind else None
                    print(f"    left {a['type']} {a['coord']} {kind} tf_steps {steps} {json.dumps(a)[:90]}")
        if fac == 'Itars' and isinstance(chosen, dict) and ('Tile' in chosen.get('type', '') or 'Gaia' in chosen.get('type', '')):
            print(f"R{rnd} step {row['step']} Itars chose {json.dumps(chosen)[:120]}")
        if fac == 'Itars':
            tiers = {j: tp._prune_tile(state, p, c['action']) for j, c in enumerate(cands)}
            tiers = {j: t for j, t in tiers.items() if t is not None}
            if tiers:
                def tile_of(a):
                    tc = a.get('tech_tile_choice')
                    return tc.get('tile') if isinstance(tc, dict) else a.get('tile')
                offered = sorted({(tile_of(cands[j]['action']), tp._tile_class(state, p, tile_of(cands[j]['action'])), t)
                                  for j, t in tiers.items()}, key=lambda x: (x[2], str(x[0])))
                ch = tile_of(chosen) if isinstance(chosen, dict) else None
                print(f"R{rnd} step {row['step']} Itars {chosen.get('type') if isinstance(chosen, dict) else chosen}"
                      f" took tile {ch}; offered (tile, class, tier): {offered}")
    env.step(row['decision_id'], row['index'])
