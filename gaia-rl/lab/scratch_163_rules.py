"""163: the list of the queue note that the scripts of 162 do not print.  Own moves only, replay of the log, read only.
① own moves (not the pass) in rounds 1-5 that leave fewer than 2 tokens in the bowls; power offers declined, with the bowls at that moment
② comparisons named qic-ore, qic-kept, knowledge-four: value beside the best other one, and whether the move was played
③ every QIC -> ore played: how it was chosen and the seat's next own moves in the round
④ decisions where one QIC was the last ore of a legal, unpruned mine or trading station: compared, banned (why), or no comparison
⑤ Nevlas' 4 power -> 1 ore + 1 credit: decisions where it was a candidate, and why it was not played
⑥ stock at every pass (credits and ore left) and new building places per round.
Run with scratch_163_run.py.   scratch_163_rules.py <game dir>"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import qic_ore as qo  # noqa: E402
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402

tp._guide['qic_ore'] = True
game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
facs, env = result['factions'], Environment(result['seed'], 2000)


def bowls(p):
    w = p['resources']['power']
    return w['bowl1']+w['bowl2']+w['bowl3']


def stock(p):
    r, w = p['resources'], p['resources']['power']
    return f"o{r['ore']} c{r['credits']} k{r['knowledge']} q{r['qic']} pw{w['bowl1']}/{w['bowl2']}/{w['bowl3']}"


def short(a):
    to = a.get('to')
    return ' '.join(str(x) for x in (a['type'], a.get('kind') or '', a.get('id') or '', to if to else '', a.get('coord') or '', a.get('count') or '') if x != '')


def why(row, index):
    """The reasons of the log that name this candidate."""
    return [k for k, v in (row.get('blocked_reasons') or {}).items() if isinstance(v, list) and index in v]


low, declined, compared, last, converts, moves = [], [], [], Counter(), [], defaultdict(list)
both, places, passes, reason_shape = defaultdict(Counter), defaultdict(int), {}, None
for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
    row, s = json.loads(line), json.loads(env.snapshot_json())
    st, seat = s['state'], s['player']
    rnd, p, acts = st['round'], st['players'][seat], [c['action'] for c in s['candidates']]
    a, who, own = acts[row['index']], facs[seat], 'ActionPhase' in str(st.get('phase'))
    if reason_shape is None and row.get('blocked_reasons'):
        reason_shape = str(next(iter(row['blocked_reasons'].items())))[:80]
    if 'Charge' in a['type'] and not a.get('accept', True):
        declined.append(f"{i} R{rnd} {who} {stock(p)}")
    goals = {c['goal']: c for c in row.get('compared') or []}
    for name in (qo.NAME, qo.KEEP_NAME, 'knowledge-four', 'power-first'):
        if name in goals:
            rest = [c['value'] for n, c in goals.items() if n != name and c['value'] is not None]
            compared.append((name, f"{i} R{rnd} {who} {stock(p)} value {goals[name]['value']} best other {max(rest, default=None)} selected {row['selected']} "
                                   f"its move played {goals[name]['first'] == row['index']}"))
    if own and a['type'] != 'ChargePower':
        moves[seat, rnd].append((i, short(a), stock(p), row['selected']))
        index = qo.conversion(s)
        if index is not None and tp._qic_last_ore(st, p, acts and s['candidates']) and tp._qic_opens(env, s, index):
            state = 'compared' if qo.NAME in goals or qo.KEEP_NAME in goals else 'a comparison without it' if goals else 'no comparison (queue or baseline)'
            last[who, state] += 1
            print(f"④ {i} R{rnd} {who} {stock(p)} {state}: compared {list(goals)} | played {short(a)}")
        for j, b in enumerate(acts):
            if b.get('kind') == 'PowerToOreAndCredit':
                both[rnd]['decisions' if j == min(k for k, x in enumerate(acts) if x.get('kind') == 'PowerToOreAndCredit') else 'more counts'] += 1
                if j == row['index']:
                    both[rnd]['played'] += 1
                print(f"⑤ {i} R{rnd} {stock(p)} count {b.get('count')} banned {why(row, j)} pruned {j in (tp.prune_indices(s) or ())} | played {short(a)}")
    if own and a['type'] == 'Pass':
        passes[who, rnd] = stock(p)
    before = len(p['structures'])
    env.step(row['decision_id'], row['index'])
    q = json.loads(env.snapshot_json())['state']['players'][seat]
    places[who, rnd] += len(q['structures'])-before
    if 1 <= rnd <= 5 and own and a['type'] not in ('Pass', 'ChargePower') and bowls(q) < 2:
        low.append(f"{i} R{rnd} {who} {short(a)} {bowls(p)} -> {bowls(q)}")
print('reason shape', reason_shape)
print('① below 2 tokens after an own move, R1-5:', len(low), *low, sep='\n  ')
print('   declined offers', len(declined), *declined, sep='\n  ')
print('② comparisons', *compared, sep='\n  ')
print('③ QIC -> ore')
for (seat, rnd), ms in sorted(moves.items()):
    for k, (i, text, held, chosen) in enumerate(ms):
        if 'QicToOre' in text:
            print(f"  {i} R{rnd} {facs[seat]} [{held}] {chosen} > " + ' > '.join(f"{x[1]} [{x[2]}]" for x in ms[k+1:k+6]))
print('④', dict(last))
print('⑤', {k: dict(v) for k, v in both.items()})
print('⑥ new places | stock at the pass')
for who in facs:
    print('  ', who, [places[who, r] for r in range(1, 7)], [passes.get((who, r)) for r in range(1, 7)])
