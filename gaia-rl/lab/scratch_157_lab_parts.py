"""Why the quick ranking puts station -> lab low (E521).  Ranking only, read only, no rollouts, no teacher change.

  scratch_157_lab_parts.py parts <game dir> <faction> <row> [...]   the best open lab, the played move and the first-ranked move: score after every class of
                                                                    the old teacher (Xenos, HadschHallas), then the final rank
  scratch_157_lab_parts.py count <game dir> [...]                   per faction, rounds 2-6: decisions with an open station -> lab, whether the log compared
                                                                    one, how many different moves rank above it, and the same if a second lab had the
                                                                    first lab's base (strategy_teacher.py:124, 62 instead of 37; old teacher only)
Today's factory (157) ranks every game, so the open labs of an older game are today's; 'compared' is that game's log.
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
OLD = ('Xenos', 'HadschHallas')
KEYS = ('type', 'kind', 'count', 'coord', 'to', 'track', 'id', 'ship', 'booster_id')


def short(a):
    t = a.get('tech_tile_choice') or {}
    return ' '.join(str(a[k]) for k in KEYS if a.get(k) not in (None, ''))+(f" tile {t.get('tile')}" if t else '')


def is_lab(a):
    return a['type'] == 'TwilightFreeResearchLab' or (a['type'] == 'Upgrade' and a.get('to') == 'ResearchLab')


def labs_built(p):
    return sum((x['kind'] if isinstance(x['kind'], str) else next(iter(x['kind']))) == 'ResearchLab' for x in p['structures'])


def ahead(act, values, best, blocked_at):
    """Different moves (not labs) above the best lab; the search takes the families in turn, so the number of different types is kept too."""
    up = [act[j] for j in range(len(act)) if not blocked_at[j] and not is_lab(act[j]) and values[j] > values[best]]
    return len({json.dumps([a.get(k) for k in KEYS]) for a in up}), len({a['type'] for a in up})


def main():
    import teacher_patches as tp
    from gaia_rl import Environment
    from current_actions.conservation import blocked
    from current_actions.teacher import CurrentActionTeacher
    from four_factions.preparation import Policies, PolicyCache
    mode, games = sys.argv[1], [Path(sys.argv[2])] if sys.argv[1] == 'parts' else [Path(x) for x in sys.argv[2:]]
    name = next(n for n in dir(tp) if n.endswith('_fednext_passalt_tsonward'))
    trail = defaultdict(dict)
    if mode == 'parts':
        for cls in CurrentActionTeacher.__mro__:
            if 'score' in cls.__dict__:
                def wrap(inner, label):
                    def score(self, snapshot, action):
                        got = inner(self, snapshot, action)
                        trail[json.dumps(action, sort_keys=True)][label] = got[0]
                        return got
                    return score
                cls.score = wrap(cls.score, cls.__name__)
    total = defaultdict(Counter)
    for game in games:
        result = json.loads((game/'result.json').read_text())
        getattr(tp, name)(result['seed'], bgg_openings=True, shared_factions=True)
        facs, env = result['factions'], Environment(result['seed'], 2000)
        want = {int(x) for x in sys.argv[4:]} if mode == 'parts' else None
        tally = defaultdict(Counter)
        for i, line in enumerate(gzip.open(game/'decisions.jsonl.gz', 'rt')):
            row, s = json.loads(line), json.loads(env.snapshot_json())
            seat, act = s.get('player'), [c['action'] for c in s['candidates']]
            if seat is not None and s['state']['round'] >= 2 and any(map(is_lab, act)) and (want is None or i in want):
                trail.clear()
                p = s['state']['players'][seat]
                scores = Policies({}, cache=PolicyCache(), shared_factions=True).rank(env, s)
                out = [blocked(x) for x in scores]
                free = [j for j in range(len(act)) if is_lab(act[j]) and not out[j]]
                values = [x[0] for x in scores]
                if free and mode == 'parts':
                    best = max(free, key=lambda j: values[j])
                    first = max((j for j in range(len(act)) if not out[j]), key=lambda j: values[j])
                    print(f"\n## row{i} {facs[seat]} R{s['state']['round']} labs {labs_built(p)} o{p['resources']['ore']} c{p['resources']['credits']} "
                          f"different moves / types ahead {ahead(act, values, best, out)}")
                    for label, j in (('lab', best), ('played', row['index']), ('first', first)):
                        steps = trail[json.dumps(act[j], sort_keys=True)]
                        print(f"  {label:6} {short(act[j])}: "+' > '.join(f'{k} {v:.1f}' for k, v in steps.items())+f' > final {values[j]:.1f} | {str(scores[j][1])[:170]}')
                elif free:
                    best, f = max(free, key=lambda j: values[j]), facs[seat]
                    c, n = tally[f], ahead(act, values, best, out)
                    if is_lab(act[row['index']]):
                        c['lab played'] += 1
                    else:
                        seen = any(x.get('complete') and is_lab(act[x['first']]) for x in row.get('compared') or [])
                        c['not played, compared' if seen else 'not compared'] += 1
                        if not seen:
                            c['not compared: labs already '+('0' if not labs_built(p) else '1+')] += 1
                            c['not compared: types ahead '+('0' if n[1] == 0 else '1' if n[1] == 1 else '2+')] += 1
                            if f in OLD and labs_built(p):
                                more = [v+(25 if is_lab(a) else 0) for v, a in zip(values, act)]
                                m = ahead(act, more, best, out)
                                c['  with base 62: types ahead '+('0' if m[1] == 0 else '1' if m[1] == 1 else '2+')] += 1
            env.step(row['decision_id'], row['index'])
        if mode == 'count':
            print('##', game.parts[-3])
            for f, c in tally.items():
                print('  ', f, dict(sorted(c.items())))
                total[f] += c
    if mode == 'count':
        print('## all')
        for f, c in total.items():
            print('  ', f, dict(sorted(c.items())))


main()
