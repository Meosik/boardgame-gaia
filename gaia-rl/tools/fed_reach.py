"""How much power one federation can hold for a number of satellites (E472-E475, research/strategy/federation-mix-design.md).

Rulebook p.14: a federation is one connected set of own buildings and satellites, a satellite takes an empty space hex. What
counts is the number of satellites of the whole federation, not a gap between two buildings (user 2026-12-03).
Exact node-weighted Steiner trees (Dreyfus-Wagner) over the groups of touching buildings: own building 0, empty space 1,
everything else closed. Empty space does not change in a game, so its distances are computed once per board.
"""
import heapq

import numpy as np

FAR = 99
MAX_GROUPS = 9          # exact up to here; beyond, the weakest and then most remote groups are left out
CACHE = 20000
_space = {}             # frozenset of empty hexes -> (index by hex, distance matrix)
_subsets = {}           # (empty hexes, buildings, two-power cap) -> subsets
_fronts = {}            # the same key -> front
_plans = {}             # arguments of plan -> its result


def neighbors(hex_):
    q, r = (int(x) for x in hex_.split(','))
    return [f'{q+dq},{r+dr}' for dq, dr in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1))]


def distance(a, b):
    (q1, r1), (q2, r2) = (tuple(int(x) for x in h.split(',')) for h in (a, b))
    return (abs(q1-q2) + abs(r1-r2) + abs(q1+r1-q2-r2))//2


def _space_distances(space):
    """(index by hex, satellites on the shortest path between two empty hexes, both ends counted)."""
    if space not in _space:
        if len(_space) > 64:        # one per board, and one per set of own federations (plan)
            _space.clear()
        at = {h: i for i, h in enumerate(sorted(space))}
        near = {h: [n for n in neighbors(h) if n in at] for h in at}
        dist = np.full((len(at), len(at)), FAR, dtype=np.int16)
        for start, i in at.items():
            seen, edge, step = {start}, [start], 1
            while edge:
                dist[i, [at[h] for h in edge]] = step
                edge = list(dict.fromkeys(n for h in edge for n in near[h] if n not in seen))
                seen.update(edge)
                step += 1
        _space[space] = at, dist
    return _space[space]


def _groups(power):
    """Groups of touching buildings, the strongest MAX_GROUPS of them."""
    groups, left = [], set(power)
    while left:
        group, todo = [], [min(left)]
        left.discard(todo[0])
        while todo:
            h = todo.pop()
            group.append(h)
            near = [n for n in neighbors(h) if n in left]
            left.difference_update(near)
            todo.extend(near)
        groups.append(group)

    def keep(group):
        others = [h for g in groups if g is not group for h in g]
        return -sum(power[h] for h in group), min((distance(a, b) for a in group for b in others), default=0), min(group)
    return sorted(groups, key=keep)[:MAX_GROUPS]


def _key(space, power, two_cap):
    return frozenset(space) - set(power), tuple(sorted(power.items())), two_cap


def subsets(space, power, two_cap=None):
    """[(satellites, power, hexes)] of every federation that can be made of the groups of touching buildings.
    two_cap: None, how many two-power buildings count, or (that, frozenset of the hexes it applies to); the strongest count."""
    key = _key(space, power, two_cap)
    if key in _subsets:
        return _subsets[key]
    space = key[0]
    groups = _groups(power)
    at, dist = _space_distances(space)
    n, k = len(at), len(groups)
    # Nodes: the empty hexes, then one node per group (weight 0).
    d = np.full((n+k, n+k), FAR, dtype=np.int16)
    d[:n, :n] = dist
    for g, group in enumerate(groups):
        touch = [at[h] for b in group for h in neighbors(b) if h in at]
        if touch:
            d[n+g, :n] = d[:n, n+g] = dist[touch].min(axis=0)
        d[n+g, n+g] = 0
    for g in range(n, n+k):
        np.minimum(d, d[:, g:g+1] + d[g:g+1, :], out=d)
    weight = np.array([1]*n + [0]*k, dtype=np.int16)
    step = d - weight[:, None]          # from a tree that already holds the row's node
    tree = np.full((1 << k, n+k), FAR, dtype=np.int16)
    out = []
    for mask in range(1, 1 << k):
        if mask & (mask-1) == 0:
            tree[mask] = d[n+mask.bit_length()-1]
        else:
            half = []
            sub = (mask-1) & mask
            while sub > mask ^ sub:
                half.append(sub)
                sub = (sub-1) & mask
            merged = (tree[half] + tree[[mask ^ s for s in half]]).min(axis=0) - weight
            tree[mask] = np.minimum((merged[:, None] + step).min(axis=0), FAR)
        satellites = int(tree[mask, n:].min())      # a tree of the set ends in one of its groups
        if satellites >= FAR:
            continue
        hexes = [h for g in range(k) if mask >> g & 1 for h in groups[g]]
        total = sum(power[h] for h in hexes)
        if two_cap is not None:
            cap, named = two_cap if isinstance(two_cap, tuple) else (two_cap, None)
            twos = sorted(power[h] for h in hexes if (power[h] == 2 if named is None else h in named))
            total -= sum(twos[:max(0, len(twos)-cap)])
        out.append((satellites, total, tuple(hexes)))
    if len(_subsets) > CACHE//4:
        _subsets.clear()
    _subsets[key] = out
    return out


def front(space, power, two_cap=None):
    """((satellites, power), ...), both rising: the most power one federation of `power` {hex: power value} can hold for
    that many satellites. two_cap: of the two-power buildings in a federation only that many count."""
    key = _key(space, power, two_cap)
    if key in _fronts:
        return _fronts[key]
    best = {}
    for satellites, total, _ in subsets(space, power, two_cap):
        best[satellites] = max(best.get(satellites, 0), total)
    out, top = [], 0
    for satellites in sorted(best):
        if best[satellites] > top:
            top = best[satellites]
            out.append((satellites, top))
    if len(_fronts) > CACHE:
        _fronts.clear()
    _fronts[key] = tuple(out)
    return _fronts[key]


def reach(points, limit, enough):
    """(power, satellites): the most power, counted up to `enough`, within `limit` satellites, with the fewest satellites."""
    inside = [(min(p, enough), -s) for s, p in points if s <= limit]
    power, satellites = max(inside, default=(0, 0))
    return power, -satellites


def tree(space, groups):
    """The empty hexes of a smallest federation holding exactly these groups of touching buildings, None when they cannot be
    joined over `space` (Dreyfus-Wagner with the way back; groups are nodes of weight 0)."""
    if len(groups) < 2:
        return frozenset()
    near = {h: [n for n in neighbors(h) if n in space] for h in space}
    for g, group in enumerate(groups):
        near[g] = sorted({n for h in group for n in neighbors(h) if n in space})
        for h in near[g]:
            near[h].append(g)
    best, back, full = {}, {}, (1 << len(groups))-1
    for mask in range(1, full+1):
        cost, way = {}, {}
        if mask & (mask-1) == 0:
            cost[mask.bit_length()-1] = 0
        sub = (mask-1) & mask
        while sub > mask ^ sub:
            a, b = best[sub], best[mask ^ sub]
            for v in a.keys() & b.keys():
                c = a[v]+b[v]-isinstance(v, str)
                if c < cost.get(v, FAR):
                    cost[v], way[v] = c, (sub, mask ^ sub)
            sub = (sub-1) & mask
        heap = [(c, str(v), v) for v, c in cost.items()]
        heapq.heapify(heap)
        while heap:
            c, _, v = heapq.heappop(heap)
            if c > cost[v]:
                continue
            for n in near[v]:
                if c+isinstance(n, str) < cost.get(n, FAR):
                    cost[n], way[n] = c+isinstance(n, str), v
                    heapq.heappush(heap, (cost[n], str(n), n))
        best[mask], back[mask] = cost, way
    if 0 not in best[full]:
        return None
    used, todo = set(), [(full, 0)]
    while todo:
        mask, v = todo.pop()
        if isinstance(v, str):
            used.add(v)
        step = back[mask].get(v)
        if isinstance(step, tuple):
            todo += [(step[0], v), (step[1], v)]
        elif step is not None:
            todo.append((mask, step))
    return frozenset(used)


def _touching(hexes):
    return {n for h in hexes for n in neighbors(h)}


def plan(space, power, limit, enough, count, two_cap=None, caps=None):
    """[(power, satellites, hexes, satellite hexes)] of up to `count` federations that can stand together, one after the other:
    each the most power (counted up to `enough`) within the satellites left, then the fewest satellites, then the fewest
    buildings, so that more stay for the next one. Ends with the first one that does not reach `enough`.
    `limit` is the satellites of all of them together; `caps` (optional) the most of each, by position, the last one repeated
    (owner 2026-12-13, E691: the first federation 3, later 5).
    A building next to a satellite belongs to that federation, and two federations do not touch (rulebook p.14): the space next
    to the buildings left out, and next to the federations before, is closed. `subsets` ignores both, so its satellites are a
    lower bound; candidates are taken best first and kept once their real tree is as good."""
    space = frozenset(space) - set(power)
    caps = tuple(caps) if caps else None
    key = space, tuple(sorted(power.items())), limit, enough, count, two_cap, caps
    if key in _plans:
        return _plans[key]
    out, left, open_ = [], dict(power), space
    while left and len(out) < count:
        each = limit if caps is None else min(limit, caps[min(len(out), len(caps)-1)])
        heap = [(-min(p, enough), s, len(h), h, None) for s, p, h in subsets(space, left, two_cap) if s <= each]
        heapq.heapify(heap)
        while heap:
            held, satellites, size, hexes, used = heapq.heappop(heap)
            if used is not None:
                break
            chosen = {h: left[h] for h in hexes}
            used = tree(open_ - _touching(left.keys() - chosen.keys()), _groups(chosen))
            if used is not None and len(used) <= each:
                heapq.heappush(heap, (held, len(used), size, hexes, tuple(sorted(used))))
            used = None
        else:
            break
        out.append((-held, satellites, hexes, used))
        if -held < enough:
            break
        limit -= satellites
        left = {h: p for h, p in left.items() if h not in hexes}
        open_ = open_ - set(used) - _touching((*hexes, *used))
    if len(_plans) > CACHE:
        _plans.clear()
    _plans[key] = out
    return out
