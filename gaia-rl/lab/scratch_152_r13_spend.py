"""152: R1-R3 chosen actions per seat by type, credits/ore spent per type. Read only.

  scratch_152_r13_spend.py <game dir>
"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def main():
    global want
    game = Path(sys.argv[1])
    want = sys.argv[2] if len(sys.argv) > 2 else 'Xenos'
    last_round = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    tp.guide_r1_charge3_lf_more_vm_lf_ts_ships_menu1_all_tier_prune_fedplan_balance_formedmine_fednav_cutbad_fedspread_gather3_fedprog2_fedfirst_fedtokens(
        result['seed'], bgg_openings=True, shared_factions=True)
    env = Environment(result['seed'], 2000)
    rows = [json.loads(line) for line in gzip.open(game/'decisions.jsonl.gz', 'rt')]
    count = defaultdict(Counter)
    spent = defaultdict(lambda: defaultdict(Counter))
    end = {}
    for row in rows:
        snap = json.loads(env.snapshot_json())
        st = snap['state']
        if st['round'] > last_round:
            break
        seat = snap.get('player')
        if seat is None or 'ActionPhase' not in str(st['phase']):
            env.step(row['decision_id'], row['index'])
            continue
        p = st['players'][seat]
        a = snap['candidates'][row['index']]['action']
        kind = a.get('type')
        if kind == 'Upgrade':
            kind += '-' + str(a.get('to') or a.get('target') or a.get('building'))
        if kind == 'Build' and want in ('all', p['faction']):
            own = [s['hex'] for s in p['structures']]
            alts = sorted({(min(tp._hex_distance(c['action']['coord'], o) for o in own), c['action']['coord'])
                           for c in snap['candidates'] if c['action'].get('type') == 'Build'})
            print('   alts (dist to own, coord):', alts, '| n cand', len(snap['candidates']))
        before = dict(p['resources'])
        env.step(row['decision_id'], row['index'])
        after = json.loads(env.snapshot_json())['state']['players'][seat]['resources']
        name = p['faction']
        count[name][(st['round'], kind)] += 1
        delta = {}
        for k in ('credits', 'ore', 'knowledge', 'qic', 'power_tokens'):
            d = before.get(k, 0) - after.get(k, 0)
            if d:
                delta[k] = -d
            if d > 0:
                spent[name][kind][k] += d
        if want in ('all', name):
            short = {k: v for k, v in a.items() if k != 'type'}
            print(f"R{st['round']} row{rows.index(row)} {name} {kind} {json.dumps(short)[:90]} {delta}")
    for name in (sorted(count) if want == 'summary' else []):
        print(name)
        byk = Counter()
        for (_, k), v in count[name].items():
            byk[k] += v
        print('  actions', dict(byk.most_common()))
        print('  spent', {k: dict(v) for k, v in spent[name].items()})
    snap = json.loads(env.snapshot_json())
    for p in snap['state']['players']:
        r = p['resources']
        print('R4 start', p['faction'], {k: r.get(k) for k in ('credits', 'ore', 'knowledge', 'qic')},
              'power', sum(tp._structure_power(s) for s in p['structures']), 'n', len(p['structures']),
              dict(Counter(next(iter(s['kind'])) if isinstance(s['kind'], dict) else s['kind'] for s in p['structures'])))


main()
