"""155 (E493): power tokens of one or more seats from the first federation on.  Per own action decision: bowls, the satellites the next
federation may use, whether power action 7 (3 power -> 2 tokens) is legal now, legal after one burn, taken by whom, and the move played;
every pass: the boosters offered and taken (booster 2 = 1 ore + 2 tokens); every change of the token count and its cause.
Engine replay only, read only.
  scratch_155_tokens.py <game dir> <faction> [<faction> ...]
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
    return ' '.join(str(a[k]) for k in ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'booster_id') if a.get(k) not in (None, ''))


def main():
    game, want = Path(sys.argv[1]), sys.argv[2:]
    result = json.loads((game/'result.json').read_text())
    import teacher_patches as tp
    from gaia_rl import Environment
    env, facs = Environment(result['seed'], 2000), result['factions']
    out, taken = {f: [] for f in want}, {}
    for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
        row = json.loads(line)
        snap = json.loads(env.snapshot_json())
        st, seat = snap['state'], snap.get('player')
        act = [c['action'] for c in snap['candidates']]
        a, rnd = act[row['index']], st['round']
        if a.get('type') == 'PowerAction' and a.get('id') == 7:
            taken[rnd] = f'{facs[seat]} row{i}'
        if seat is not None and facs[seat] in want and 'ActionPhase' in str(st['phase']) and a.get('type') != 'ChargePower':
            p = st['players'][seat]
            w = p['resources']['power']
            if rnd >= 2:
                legal = any(x.get('type') == 'PowerAction' and x.get('id') == 7 for x in act)
                burn = []
                if not legal:
                    for j, x in enumerate(act):
                        if tp._free_kind(x, 'BurnPower') and not burn:
                            after = json.loads(env.fork(snap['decision_id'], j).snapshot_json())
                            if any(c['action'].get('type') == 'PowerAction' and c['action'].get('id') == 7 for c in after['candidates']):
                                burn.append(x.get('count'))
                inside = {str(h) for h in p['federated_hexes']}
                power = sum(tp._fed_power(p, s) for s in p['structures'] if str(s['hex']) not in inside)
                extra = f" | boosters {sorted({x['booster_id'] for x in act if x.get('type') == 'Pass' and x.get('booster_id') is not None})}" if a.get('type') == 'Pass' else ''
                out[facs[seat]].append(
                    f"row{i} R{rnd} bowls {w['bowl1']}/{w['bowl2']}/{w['bowl3']} gaia {w['gaia_forming']} fed {len(inside) > 0} outside {power} "
                    f"sat limit {tp._fed_satellite_limit(st, p)} | action7 {'LEGAL' if legal else f'after burn {burn[0]}' if burn else 'no'}"
                    f"{' taken by '+taken[rnd] if rnd in taken else ''} | {short(a)}{extra}")
        before = [tp._power_tokens(p) for p in st['players']]
        env.step(row['decision_id'], row['index'])
        after = json.loads(env.snapshot_json())['state']
        for s, p in enumerate(after['players']):
            if facs[s] in want and tp._power_tokens(p) != before[s] and after['round'] >= 2:
                out[facs[s]].append(f"    tokens {before[s]} -> {tp._power_tokens(p)} at row{i} R{rnd}->{after['round']} by {short(a)} ({facs[seat] if seat is not None else '-'})")
    for f in want:
        print('##', f)
        print('\n'.join(out[f]))


main()
