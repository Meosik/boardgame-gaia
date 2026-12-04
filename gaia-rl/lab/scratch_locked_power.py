"""E572: power that stands in formed federations beyond their need: every own move that adds it, and what else was legal at that decision.
At the declaration: power used - need, and the least power / satellites of the legal federations.  Later: an upgrade in, or a building joined to, a federation;
alternative = a legal move that adds power outside: the same kind of move (an upgrade to the same building, or a new building), or any.
Legality only: not whether the alternative was as good, nor where it leads.  Replay of the logs, read only.
Run with scratch_162_run.py (161, 162) or scratch_163_run.py (163).   scratch_locked_power.py <run dir> [...]"""
import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
import fed_plan  # noqa: E402
import teacher_patches as tp  # noqa: E402
from gaia_rl import Environment  # noqa: E402


def split(state, seat):
    """(power in federations, power outside) with the engine's own hex power."""
    p = state['players'][seat]
    inside = set(p.get('federated_hexes') or ())
    power = {h: fed_plan.hex_power(state, p, h, False) for h in state['board']['hexes']}
    return sum(v for h, v in power.items() if h in inside), sum(v for h, v in power.items() if h not in inside)


def name(a):
    to = a.get('to')
    to = 'Academy' if isinstance(to, dict) else to
    return ' '.join(str(x) for x in (a['type'], to, a.get('coord')) if x)


def group(a):
    if a['type'] == 'Upgrade':
        return 'Upgrade '+('Academy' if isinstance(a['to'], dict) else a['to'])
    return 'new building' if a.get('coord') else a['type']


total = Counter()
for run in map(Path, sys.argv[1:]):
    for file in sorted(run.glob('**/result.json')):
        result = json.loads(file.read_text())
        env, feds, extra = Environment(result['seed'], 2000), Counter(), defaultdict(list)
        needs = defaultdict(int)
        snap = json.loads(env.snapshot_json())
        print('##', run.name[4:7])
        for i, line in enumerate(gzip.open(file.parent/'decisions.jsonl.gz', 'rt')):
            row, st, seat = json.loads(line), snap['state'], snap['player']
            acts, rnd = [c['action'] for c in snap['candidates']], st['round']
            a, who = acts[row['index']], result['factions'][seat]
            before = split(st, seat)
            need = tp._fed_threshold(st['players'][seat])
            parent = env.fork(row['decision_id'], row['index'])
            after_snap = json.loads(parent.snapshot_json())
            after = split(after_snap['state'], seat)
            grown = after[0]-before[0]
            if a['type'] == 'FormFederation':
                feds[seat] += 1
                needs[seat] += need
                options = []
                for j, b in enumerate(acts):
                    if b['type'] == 'FormFederation':
                        key = (tuple(sorted(b['hexes'])), tuple(sorted(b['satellite_hexes'])))
                        if key not in [o[0] for o in options]:
                            options.append((key, split(json.loads(env.fork(row['decision_id'], j).snapshot_json())['state'], seat)[0]-before[0], len(b['satellite_hexes'])))
                least = min(o[1] for o in options)
                cheap = min((o[2] for o in options if o[1] == least))
                if grown > need:
                    extra[seat].append(('declaration', grown-need, least < grown))
                print(f"  {i} R{rnd} {who} federation {feds[seat]}: power {grown} need {need} satellites {len(a['satellite_hexes'])} | least power legal {least} with {cheap} satellites")
            elif grown > 0:
                same, other, seen = set(), set(), set()
                for j, b in enumerate(acts):
                    if not (b['type'] == 'Upgrade' or b.get('coord')) or (name(b)) in seen:
                        continue
                    seen.add(name(b))
                    s = split(json.loads(env.fork(row['decision_id'], j).snapshot_json())['state'], seat)
                    if s[1] > before[1] and s[0] == before[0]:
                        (same if group(b) == group(a) else other).add(name(b))
                kind = 'upgrade inside' if a['type'] == 'Upgrade' else 'building joined' if a.get('coord') else a['type']
                extra[seat].append((kind, grown, 'same kind' if same else 'other kind' if other else 'none'))
                p = st['players'][seat]
                print(f"  {i} R{rnd} {who} after federation {feds[seat]}: {name(a)} +{grown} inside ({kind}), outside {before[1]} -> {after[1]}, o{p['resources']['ore']} c{p['resources']['credits']}"
                      f" | same kind outside {sorted(same)[:5]} of {len(same)} | other {sorted(other)[:4]} of {len(other)} | {row['selected']}")
            env.step(row['decision_id'], row['index'])
            snap = json.loads(env.snapshot_json())
        for seat, who in enumerate(result['factions']):
            inside, outside = split(snap['state'], seat)
            over = sum(x[1] for x in extra[seat])
            need = tp._fed_threshold(snap['state']['players'][seat])
            print(f"  end {who}: federations {feds[seat]}, inside {inside}, outside {outside}, beyond the need {over} {[x for x in extra[seat]]}"
                  f" | one more with that power outside: {outside+over >= need} (need {need})")
            for kind, n, alt in extra[seat]:
                total['3+' if feds[seat] >= 3 else 'fewer', kind, str(alt)] += n
                total['moves', '3+' if feds[seat] >= 3 else 'fewer', kind, str(alt)] += 1
for k, v in sorted(total.items(), key=str):
    print(k, v)
