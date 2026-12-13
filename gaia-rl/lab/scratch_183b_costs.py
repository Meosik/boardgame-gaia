"""183b explain: replay one 183 game; print every TS upgrade with credits paid, every build/move that spent QIC
(with navigation level and knowledge before). Usage: {python} lab/scratch_183b_costs.py <game dir> [--engine PATH] [--keys]"""
import gzip, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['GAIA_ENGINE_FIXES_2'] = '1'
sys.path[:0] = [str(ROOT/'python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
args = sys.argv[1:]
if '--engine' in args:
    sys.path.insert(0, args[args.index('--engine') + 1])
from gaia_rl import Environment

g = Path(args[0])
res = json.loads((g/'result.json').read_text())
env = Environment(res['seed'], 2000)
rows = sorted((json.loads(l) for l in gzip.open(g/'decisions.jsonl.gz', 'rt')), key=lambda r: int(r['step']))


def res_of(p):
    r = p['resources']
    return {k: r.get(k) for k in ('credits', 'ore', 'knowledge', 'qic')}


for row in rows:
    snap = json.loads(env.snapshot_json())
    seat = snap.get('player')
    act = snap['candidates'][row['index']]['action']
    st = snap['state']
    if '--keys' in args and seat is not None:
        p = st['players'][seat]
        print(list(p.keys())); print(p['resources']); print({k: str(v)[:120] for k, v in p.items() if 'research' in k or 'track' in k})
        break
    before = st['players'][seat] if seat is not None else None
    env.step(row['decision_id'], row['index'])
    if seat is None:
        continue
    after = json.loads(env.snapshot_json())['state']['players'][seat]
    b, a = res_of(before), res_of(after)
    t = act.get('type')
    dq = (b['qic'] or 0) - (a['qic'] or 0)
    is_ts = t == 'Upgrade' and act.get('to') == 'TradingStation'
    if is_ts or (dq > 0 and t not in ('FreeAction', 'ResearchAdvance', 'TechTileSpecialAction')):
        nav = before.get('research_tracks', {}).get('navigation')
        print(row['step'], 'R%s' % st['round'], before['faction'], t, act.get('coord'), act.get('to', ''),
              'credits -%s' % ((b['credits'] or 0) - (a['credits'] or 0)), 'qic -%s' % dq,
              'know %s' % b['knowledge'], 'nav %s' % nav, flush=True)
