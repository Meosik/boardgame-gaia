"""The user's order of a round (round-plan-design.md, E505-E506) against the moves of a game: per seat and round,
A. the first own turn with 4+ power in bowl III and a power action on offer: played then, later in the round, or never;
B. Gaia forming played in the round: at the first own turn it was on offer (2+ tokens left in the bowls), or later, with charges taken in between.
Reads the log and replays it; 'on offer' = legal in the engine, the teacher's bans are not asked.
  scratch_159_order.py <game dir>"""
import collections
import gzip
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python')]
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env, turns = Environment(result['seed'], 2000), collections.defaultdict(list)
for line in gzip.open(game/'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    snap = json.loads(env.snapshot_json())
    if snap['state'].get('round'):
        acts = [c['action'] for c in snap['candidates']]
        a, power = acts[r['index']], snap['state']['players'][snap['player']]['resources']['power']
        tokens = power['bowl1']+power['bowl2']+power['bowl3']
        turns[(snap['player'], snap['state']['round'])].append(
            {'row': r['step'], 'a': a, 'b3': power['bowl3'], 'full': power['bowl1']+power['bowl2'] == 0 and tokens > 0, 'tokens': tokens,
             'power': any(x['type'] == 'PowerAction' for x in acts), 'form': any(x['type'] == 'GaiaFormation' for x in acts),
             'own': not all('Charge' in x['type'] or x['type'] == 'ChooseIncomeOrder' for x in acts)})
    env.step(r['decision_id'], r['index'])
count, notes = collections.Counter(), []
for (seat, rnd), seq in sorted(turns.items()):
    own = [t for t in seq if t['own']]
    at = next((i for i, t in enumerate(own) if t['power'] and (t['b3'] >= 4 or t['full'])), None)
    if at is not None:
        later = next((i for i, t in enumerate(own) if i >= at and t['a']['type'] == 'PowerAction'), None)
        what = 'never' if later is None else 'then' if later == at else 'later'
        count['A '+what] += 1
        if what != 'then':
            notes.append(f"A {what:5} {result['factions'][seat]} R{rnd} row {own[at]['row']} bowl III {own[at]['b3']}: played "
                         + ' > '.join(t['a']['type'] for t in own[at:(later+1 if later is not None else at+4)]))
    done = next((i for i, t in enumerate(seq) if t['a']['type'] == 'GaiaFormation'), None)
    if done is not None:
        offer = next(i for i, t in enumerate(seq) if t['own'] and t['form'])
        charges = sum('Charge' in t['a']['type'] and t['a'].get('accept') is not False for t in seq[offer:done])
        count['B at once' if offer == done else 'B later, charged in between' if charges else 'B later, no charge in between'] += 1
        if offer != done:
            notes.append(f"B later {result['factions'][seat]} R{rnd} row {seq[offer]['row']} -> {seq[done]['row']}, tokens {seq[offer]['tokens']}, charges taken {charges}")
print(dict(count))
print('\n'.join(notes))
