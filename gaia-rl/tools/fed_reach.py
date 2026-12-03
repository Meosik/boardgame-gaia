"""How much power one federation can hold for a number of satellites (E472-E475, research/strategy/federation-mix-design.md).

Rulebook p.14: a federation is one connected set of own buildings and satellites, a satellite takes an empty space hex. What
counts is the number of satellites of the whole federation, not a gap between two buildings (user 2026-12-03).
Exact node-weighted Steiner trees (Dreyfus-Wagner) over the groups of touching buildings: own building 0, empty space 1,
everything else closed. Empty space does not change in a game, so its distances are computed once per board.
"""
import numpy as np

FAR = 99
MAX_GROUPS = 9          # exact up to here; beyond, the weakest and then most remote groups are left out
CACHE = 20000
_space = {}             # frozenset of empty hexes -> (index by hex, distance matrix)
_subsets = {}           # (empty hexes, buildings, two-power cap) -> subsets
_fronts = {}            # the same key -> front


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
    """[(satellites, power, hexes)] of every federation that can be made of the groups of touching buildings."""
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
        values = [power[h] for h in hexes]
        total = sum(values)
        if two_cap is not None:
            total -= 2*max(0, values.count(2)-two_cap)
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


def plan(space, power, limit, enough, count, two_cap=None):
    """[(power, satellites, hexes)] of up to `count` federations, one after the other: each the most power (counted up to
    `enough`) within the satellites left, then the fewest satellites, then the fewest buildings, so that more stay for the next
    one. Ends with the first one that does not reach `enough`. Satellites of one federation do not close space for the next."""
    out, left = [], dict(power)
    while left and len(out) < count:
        inside = [(min(p, enough), -s, -len(h), h) for s, p, h in subsets(space, left, two_cap) if s <= limit]
        if not inside:
            break
        held, satellites, _, hexes = max(inside)
        out.append((held, -satellites, hexes))
        if held < enough:
            break
        limit += satellites
        left = {h: p for h, p in left.items() if h not in hexes}
    return out
