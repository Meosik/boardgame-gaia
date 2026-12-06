"""172 observation: per seat charges R1-3, buildings/federations at R4 start and final, fill-short activation.
Run with the 172 engine copy imported first (see the cycle doc)."""
import gzip, json, sys, collections
from pathlib import Path
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools']
import charge_rounds as cr
import teacher_patches as tp
from four_factions.value import production
from gaia_rl import Environment

game = Path(sys.argv[1])
result = json.loads((game/'result.json').read_text())
env = Environment(result['seed'], 2000)
rows = [json.loads(l) for l in gzip.open(game/'decisions.jsonl.gz', 'rt')]


def summary(state):
    out = {}
    for s, p in enumerate(state['players']):
        kinds = collections.Counter(str(x.get('kind', x.get('type', x.get('structure', '?')))) for x in p.get('structures', []))
        feds = p.get('federations', p.get('federation_tokens', []))
        out[s] = (p['faction'], sum(kinds.values()), dict(kinds), len(feds) if isinstance(feds, list) else feds)
    return out


start = r4 = None
fill = collections.Counter()
for row in rows:
    snap = json.loads(env.snapshot_json())
    state = snap['state']
    if start is None and cr.round_started(state, 1):
        start = {s: cr.charges(state, s) for s in range(4)}
    if r4 is None and cr.round_started(state, 4):
        r4 = ({s: cr.charges(state, s) - start[s] for s in range(4)}, summary(state))
    actor = snap.get('player')
    if actor is not None and 'ActionPhase' in str(state.get('phase')) and state['round'] < 6:
        p = state['players'][actor]
        inc = production(state, p, include_booster=False)
        ore, cred = p['resources']['ore']+inc[0], p['resources']['credits']+inc[1]
        short = 'credits' if cred < ore else 'ore' if cred > 2*ore else None
        if short and short not in tp.BALANCE_SKIP.get(p['faction'], ()):
            fill[(p['faction'], state['round'], short, 'short')] += 1
            idx = next((i for i, c in enumerate(snap.get('candidates', [])) if c['action'].get('type') == 'PowerAction'
                        and c['action'].get('id') == tp.BALANCE_POWER[short]), None)
            if idx is not None:
                fill[(p['faction'], state['round'], short, 'open')] += 1
                if int(row['index']) == idx:
                    fill[(p['faction'], state['round'], short, 'taken')] += 1
    env.step(row['decision_id'], row['index'])
final = json.loads(env.snapshot_json())['state']
print('charges R1-3', {k: round(v, 1) for k, v in r4[0].items()})
print('R4 start', r4[1])
print('final', summary(final), 'vp', [p['vp'] for p in final['players']])
print('fill', sorted(fill.items()))
print('player keys', sorted(final['players'][0].keys()))
