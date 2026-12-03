"""Why fed_refill (E498) stays off in 155: after the first federation, rounds 3-5, per seat and round the decisions with the planned next
federation complete / not, its satellites, the tokens, and how often the tokens are short under three counts of the satellites.
  scratch_155_refill_why.py <game dir>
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
import teacher_patches as tp
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
getattr(tp, next(n for n in dir(tp) if n.endswith('_creditpaths_fednext')))(result['seed'], bgg_openings=True, shared_factions=True)
env, facs, rows = Environment(result['seed'], 2000), result['factions'], defaultdict(Counter)
for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
    row = json.loads(line)
    snap = json.loads(env.snapshot_json())
    st, seat = snap['state'], snap.get('player')
    if seat is not None and st['players'][seat]['federated_hexes'] and st['round'] < 6 and row['chosen']['action'].get('type') != 'ChargePower':
        p = st['players'][seat]
        fed = {str(h) for h in p['federated_hexes']}
        out = {str(s['hex']): tp._fed_power(p, s) for s in p['structures'] if tp._structure_power(s) and str(s['hex']) not in fed}
        tokens = tp._power_tokens(p)
        held, sat, _ = tp._fed_next(st, p, out, max(tokens, tp.FED_SITE_SATELLITES), 1) if out else (0, 0, 0)
        done, left = held >= tp._fed_threshold(p), tp._fed_tokens_left(p)
        legal7 = any(c['action'].get('type') == 'PowerAction' and c['action'].get('id') == 7 for c in snap['candidates'])
        reach = tp._fed_refill_power(p)[1] >= 3
        c = rows[facs[seat], st['round']]
        c['decisions'] += 1
        c[f'tokens {tokens}, outside power {sum(out.values())}, planned {held} with {sat} satellites'] += 1
        c['plan complete'] += done
        c['3 power reachable'] += reach
        c['SHORT now (E498)'] += tp._fed_refill_short(st, p)
        c['SHORT without reward'] += bool(out) and sat+left > tokens
        c['SHORT without reward, 5 satellites while incomplete'] += (sat if done else 5)+left > tokens
        c['  same and reachable'] += (sat if done else 5)+left > tokens and reach
        c['  same and action 7 legal'] += (sat if done else 5)+left > tokens and legal7
    env.step(row['decision_id'], row['index'])
for k, c in sorted(rows.items()):
    print(*k, {a: b for a, b in c.items() if b})
