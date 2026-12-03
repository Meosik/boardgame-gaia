"""155 check of round-plan-design.md (E507): for the first turn of every seat in rounds 2 and 3, search the engine itself for the building sets
that seat can finish in that round, then play one queue per direction against the opponents' recorded moves and count how often it breaks.
Read only: no teacher, no rollout, no values.

Search: the opponents pass at once, so there is no charge and nothing is taken (the budget is what the seat has plus its own actions). A step is one
main action, after at most two conversions and only when the action was not possible without them. Beam: a set that was found is possible,
a set that was not found is not proven impossible ('cut' tells if the beam or the time limit dropped states).

  scratch_155_queues.py [beam] [seconds per position] [only row]
"""
import gzip
import json
import os
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

LAB = Path.home()/'projects/gaia-lab/gaia-rl'
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(LAB/'python')]
GAME = LAB/'runs/lab-155-openingneeds-one-game/pair-000/game-0-A02'
from gaia_rl import Environment  # noqa: E402

LEVEL = {'Mine': 1, 'TradingStation': 2, 'ResearchLab': 3, 'Academy': 4, 'PlanetaryInstitute': 4}
CONVERT = {'PowerToCredit', 'PowerToOre', 'PowerToQic', 'BurnPower', 'GaiaformerToQic', 'QicToOre'}  # never knowledge to credits, never ore away
SKIP = {'Pass', 'FreeAction', 'GaiaFormation', 'RoundBoosterRangeGaiaFormation', 'TwilightRangeGaiaFormation', 'ChargePower', 'ChooseIncomeOrder'}
FIRST = {'PowerAction': 0, 'TechTileSpecialAction': 1, 'AcademyQicAction': 1, 'RebellionCreditsAndQic': 1}
BIG = ('ResearchLab', 'Academy', 'PlanetaryInstitute')


def dump(x):
    return json.dumps(x, sort_keys=True)


def kind(k):
    return next(iter(k)) if isinstance(k, dict) else k


def snap(env):
    return json.loads(env.snapshot_json())


def settle(env, me, rnd):
    """Opponents decline charges and pass. Returns (env, snapshot), or None when the round is over."""
    while True:
        s = snap(env)
        if s['state']['round'] != rnd or not s['candidates']:
            return None
        acts = [c['action'] for c in s['candidates']]
        if s['player'] == me and acts[0]['type'] != 'ChargePower':
            return None if acts[0]['type'] == 'ChooseIncomeOrder' else (env, s)
        i = next((i for i, a in enumerate(acts) if a['type'] == 'ChargePower' and a.get('accept') is False), None)
        if i is None:
            i = next((i for i, a in enumerate(acts) if a['type'] == 'Pass'), 0)
        env = env.fork(s['decision_id'], i)


def sites(player):
    return {dump(x['hex']): kind(x['kind']) for x in player['structures'] if kind(x['kind']) in LEVEL}


def feds(player):
    return len(player['federation_tokens'])


def key(s, me):
    st, p = s['state'], s['state']['players'][me]
    t = p['research_tracks']
    drop = ('vp', 'nickname', 'booster', 'research_tracks', 'tech_tiles', 'covered_tech_tiles', 'advanced_tech_tiles', 'passed')
    return dump([{k: v for k, v in p.items() if k not in drop}, {k: v for k, v in t.items() if k in ('Terraforming', 'Navigation', 'GaiaProject')}
                 if isinstance(t, dict) else t, any(x.get('tile') == 10 for x in p['tech_tiles'] if isinstance(x, dict)),
                 st['used_power_actions'], st['used_spaceship_actions']])


def signature(a):
    return dump({k: v for k, v in a.items() if k in ('type', 'coord', 'to', 'id', 'ship', 'track', 'tile')})


def mains(s, known):
    """Candidates worth a step, new against `known` signatures; one federation per token kind (fewest satellites)."""
    out, fed = [], {}
    for i, c in enumerate(s['candidates']):
        a = c['action']
        if a['type'] in SKIP or signature(a) in known:
            continue
        if a['type'] == 'FormFederation':
            k = dump(a['token'])
            if k not in fed or len(a['satellite_hexes']) < len(fed[k][1]['satellite_hexes']):
                fed[k] = (i, a)
            continue
        out.append((i, a))
    out.extend(fed.values())
    return sorted(out, key=lambda x: FIRST.get(x[1]['type'], 2))


def big(a):
    return a['type'] in ('Upgrade', 'TwilightFreeResearchLab') and kind(a.get('to', 'ResearchLab')) in BIG


def steps(env, s):
    """(conversions, main action, child env) for one state."""
    known = {signature(c['action']) for c in s['candidates'] if c['action']['type'] not in SKIP}
    for i, a in mains(s, ()):
        yield [], a, env.fork(s['decision_id'], i)
    layer = [([], env, s)]
    seen = set()
    for _ in range(2):
        nxt = []
        for conv, e, t in layer:
            for i, c in enumerate(t['candidates']):
                a = c['action']
                if a['type'] != 'FreeAction' or a['kind'] not in CONVERT:
                    continue
                e2 = e.fork(t['decision_id'], i)
                t2 = snap(e2)
                r = dump(t2['state']['players'][t2['player']]['resources'])
                if t2['player'] != s['player'] or r in seen:
                    continue
                seen.add(r)
                conv2 = conv + [a]
                for j, m in mains(t2, known):
                    if any(x['kind'] == 'QicToOre' for x in conv2) and not big(m):
                        continue
                    yield conv2, m, e2.fork(t2['decision_id'], j)
                nxt.append((conv2, e2, t2))
        layer = nxt


def search(env, me, rnd, beam, seconds):
    """Every reached (sites changed, federations) → first queue that reached it. Also: was anything cut."""
    began = time.time()
    start = settle(env, me, rnd)
    if start is None:
        return {}, False
    p0 = start[1]['state']['players'][me]
    base, fed0 = sites(p0), feds(p0)
    found, seen, cut = {}, {key(start[1], me)}, False
    layer = [(start[0], start[1], [])]
    for _ in range(9):
        groups = defaultdict(list)
        for env1, s, path in layer:
            if time.time()-began > seconds:
                return found, True
            for conv, a, child in steps(env1, s):
                got = settle(child, me, rnd)
                if got is None:
                    continue
                e, t = got
                p, q = t['state']['players'][me], s['state']['players'][me]
                if a['type'] == 'ResearchAdvance' and a['track'] in ('Economy', 'Science', 'GaiaProject') \
                        and p['resources']['power'] == q['resources']['power']:
                    continue  # no effect inside the round
                k = key(t, me)
                if k in seen:
                    continue
                seen.add(k)
                now = sites(p)
                new = tuple(sorted((h, x) for h, x in now.items() if base.get(h) != x))
                path2 = path + [conv + [a]]
                if new or feds(p) > fed0:
                    found.setdefault((new, feds(p)-fed0), path2)
                r = p['resources']
                wealth = 3*r['ore']+r['credits']+3*r['qic']+2*r['knowledge']+2*r['power']['bowl3']+r['power']['bowl2']
                groups[dump(sorted(Counter(now.values()).items())), feds(p)].append((-wealth, len(groups), e, t, path2))
        size = sum(map(len, groups.values()))
        if not size:
            break
        for g in groups.values():
            g.sort(key=lambda x: x[0])
        layer, depth = [], 0
        while len(layer) < min(beam, size):
            for g in groups.values():
                if depth < len(g) and len(layer) < beam:
                    layer.append(g[depth][2:])
            depth += 1
        cut = cut or size > beam
    else:
        cut = True
    return found, cut


def covers(y, x, base):
    """Set y has everything of set x, or further along the same building chain."""
    ys, xs = dict(y[0]), dict(x[0])
    up = {'Mine': ('Mine', 'TradingStation', 'ResearchLab', 'Academy', 'PlanetaryInstitute'), 'TradingStation': ('TradingStation', 'ResearchLab', 'Academy', 'PlanetaryInstitute'),
          'ResearchLab': ('ResearchLab', 'Academy'), 'Academy': ('Academy',), 'PlanetaryInstitute': ('PlanetaryInstitute',)}
    return y[1] >= x[1] and all(ys.get(h, base.get(h)) in up[k] for h, k in xs.items())


def added(new, base):
    """(mines on new planets, building steps, big buildings) of a set."""
    return (sum(h not in base for h, _ in new), sum(LEVEL[k]-LEVEL.get(base.get(h), 0) for h, k in new),
            sum(k in ('Academy', 'PlanetaryInstitute') for _, k in new))


def label(x, base):
    c = Counter(k for _, k in x[0])
    moved = Counter(f'{base[h]}→{k}' if h in base else f'new {k}' for h, k in x[0])
    return ' + '.join(f'{n} {k}' for k, n in sorted(moved.items())) + (f' + {x[1]} fed' if x[1] else '') if c or x[1] else 'nothing'


def directions(found, base):
    """Best set per direction; the rule of the representative is this script's choice (the design leaves it open)."""
    out = {}
    if not found:
        return out
    stat = {x: added(x[0], base) for x in found}
    pick = {'mines': lambda x: (stat[x][0], stat[x][1], x[1], -len(found[x])), 'big': lambda x: (stat[x][2], stat[x][1], x[1], -len(found[x])),
            'fed': lambda x: (x[1], stat[x][1], stat[x][0], -len(found[x]))}
    for name, f in pick.items():
        best = max(found, key=f)
        if f(best)[0] > 0:
            out[name] = best
    if not out:
        out['other'] = max(found, key=lambda x: stat[x][1])
    return out


def play(env, me, rnd, queue, rest, want, beam, seconds, slots):
    """The queue against the recorded opponents: breaks (a left step is impossible), federation not in the queue, refills of an empty queue."""
    n = Counter()
    notes = []
    rest = {k: list(v) for k, v in rest.items()}
    fed_legal = None
    while True:
        s = snap(env)
        if s['state']['round'] != rnd or not s['candidates']:
            break
        acts = [c['action'] for c in s['candidates']]
        if acts[0]['type'] == 'ChooseIncomeOrder':
            break
        if acts[0]['type'] == 'ChargePower':
            i = next(i for i, a in enumerate(acts) if a['accept'])
            n['my charges'] += s['player'] == me
        elif s['player'] != me:
            i = None
            while rest[s['player']] and i is None:
                want_a = dump(rest[s['player']].pop(0))
                i = next((i for i, a in enumerate(acts) if dump(a) == want_a), None)
                n['opponent moves not possible'] += i is None
            if i is None:
                i = next((i for i, a in enumerate(acts) if a['type'] == 'Pass'), 0)
        else:
            legal = any(a['type'] == 'FormFederation' for a in acts)
            why = None
            if fed_legal is False and legal and queue and not any(m[-1]['type'] == 'FormFederation' for m in queue):
                why = 'federation'
            fed_legal = legal
            if not queue:
                why = 'empty'
            elif not why:
                bad = follow(env, me, rnd, queue)
                if bad:
                    why = 'break'
                    notes.append(f'{n["turns"]+1}: {short(bad)}')
            if why:
                found, _ = search(env, me, rnd, beam, seconds)
                base = sites(s['state']['players'][me])
                d = directions(found, base)
                best = d.get('fed' if why == 'federation' else want) or next(iter(d.values()), None)
                queue = list(found[best]) if best else []
                queue = slots_first(env, me, rnd, queue) if slots else queue
                n[why if queue or why != 'empty' else 'end'] += 1
                if not queue:
                    break
            n['turns'] += 1
            env = do(env, queue.pop(0))
            continue
        env = env.fork(s['decision_id'], i)
    return dict(n), notes


def short(a):
    return ' '.join(str(kind(a[k])) for k in ('type', 'kind', 'to', 'coord', 'id', 'ship', 'track') if a.get(k) is not None)


def do(env, macro):
    """The env after the main action, with as few of the step's conversions as it takes (a charge can make one unnecessary), or None."""
    conv, main = macro[:-1], macro[-1]
    for mask in sorted(range(2**len(conv)), key=lambda m: m.bit_count()):
        e = env
        for a in [c for n, c in enumerate(conv) if mask >> n & 1] + [main]:
            s = snap(e)
            i = next((i for i, c in enumerate(s['candidates']) if dump(c['action']) == dump(a)), None)
            if i is None:
                e = None
                break
            e = e.fork(s['decision_id'], i)
        if e is not None:
            return e
    s = snap(env)  # a charge changes how many tokens to burn or convert: the same main action after any other conversions
    if s['candidates'] and s['candidates'][0]['action']['type'] not in ('ChargePower', 'ChooseIncomeOrder'):
        return next((e for _, m, e in steps(env, s) if dump(m) == dump(main)), None)
    return None


def follow(env, me, rnd, queue):
    """Main action of the first step of the queue that is not possible any more, or None."""
    for macro in queue:
        got = settle(env, me, rnd)
        env = got and do(got[0], macro)
        if env is None:
            return macro[-1]
    return None


def slots_first(env, me, rnd, queue):
    """Part C of the design: shared slots (power actions, ship actions) as early as the whole queue stays possible."""
    queue, at = list(queue), 0
    for m in [m for m in queue if m[-1]['type'].startswith(('PowerAction', 'Rebellion', 'Twilight', 'Eclipse', 'TFMars', 'SpaceshipCredit'))]:
        now = next(i for i, x in enumerate(queue) if x is m)
        for to in range(at, now):
            q = queue[:now] + queue[now+1:]
            q.insert(to, m)
            if follow(env, me, rnd, q) is None:
                queue, at = q, to+1
                break
    return queue


def position(job):
    row, beam, seconds = job
    rows = [json.loads(x) for x in gzip.open(GAME/'decisions.jsonl.gz', 'rt')]
    env = Environment(json.loads((GAME/'result.json').read_text())['seed'], 2000)
    for r in rows[:row]:
        assert dump(snap(env)['candidates'][r['index']]['action']) == dump(r['chosen']['action'])  # the record replays on this engine
        env.step(r['decision_id'], r['index'])
    s = snap(env)
    me, rnd, st = rows[row]['seat'], s['state']['round'], s['state']
    assert s['player'] == me
    base, fed0 = sites(st['players'][me]), feds(st['players'][me])
    rest, end = defaultdict(list), env.fork(rows[row]['decision_id'], rows[row]['index'])
    real = None
    for r in rows[row+1:]:
        t = snap(end)
        if t['state']['round'] != rnd or r['chosen']['action']['type'] == 'ChooseIncomeOrder':
            break
        if r['seat'] != me and r['chosen']['action']['type'] != 'ChargePower':
            rest[r['seat']].append(r['chosen']['action'])
        real = t['state']['players'][me]
        end = end.fork(r['decision_id'], r['index'])
    for p in range(4):
        rest[p]
    now = sites(real)
    actual = (tuple(sorted((h, k) for h, k in now.items() if base.get(h) != k)), feds(real)-fed0)
    began = time.time()
    found, cut = search(env, me, rnd, beam, seconds)
    spent = time.time()-began
    top = [x for x in found if not any(y != x and covers(y, x, base) and not covers(x, y, base) for y in found)]
    out = [f'\n### row {row} R{rnd} seat {me} {st["players"][me]["faction"]}  next round tile {json.dumps(st["round_tiles"][rnd])}  booster {st["players"][me]["booster"]}',
           f'found {len(found)} sets, not covered by another {len(top)} (kinds only {len({label(x, base) for x in top})}), cut {cut}, {spent:.0f}s',
           f'  by direction (not covered; a set can be in several): new mine {sum(added(x[0], base)[0] > 0 for x in top)}, '
           f'academy or institute {sum(added(x[0], base)[2] > 0 for x in top)}, federation {sum(x[1] > 0 for x in top)}',
           f'real: {label(actual, base)}  steps {added(actual[0], base)[1]}']
    more = [x for x in top if covers(x, actual, base) and not covers(actual, x, base)]
    other = [x for x in top if not covers(x, actual, base) and not covers(actual, x, base)]
    out.append(f'found sets with all of the real one and more: {len(more)} {sorted({label(x, base) for x in more})[:4]}')
    kinds = Counter(label(x, base) for x in other)
    out.append(f'other sets: {len(other)}, kinds {len(kinds)}, of these steps ≥ real {sum(added(x[0], base)[1] >= added(actual[0], base)[1] for x in other)}')
    same = {}
    for name, x in directions(found, base).items():
        out.append(f'  [{name}] {label(x, base)}  steps {added(x[0], base)[1]}: ' + ' | '.join(' , '.join(short(a) for a in m) for m in found[x]))
        if x in same:
            out.append(f'      same queue as {same[x]}')
            continue
        same[x] = name
        for slots in (False, True):
            q = slots_first(env, me, rnd, found[x]) if slots else list(found[x])
            n, notes = play(env, me, rnd, q, rest, name, 30, 8, slots)
            out.append(f'      {"slots first" if slots else "as found   "}: {n} {notes}')
    return '\n'.join(out)


def main():
    beam = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 60
    at = [61, 63, 64, 65, 85, 87, 89, 90]
    if len(sys.argv) > 3:
        at = [int(sys.argv[3])]
    with Pool(min(4, len(at))) as pool:
        for text in pool.imap(position, [(r, beam, seconds) for r in at], chunksize=1):
            print(text, flush=True)


if __name__ == '__main__':
    main()
