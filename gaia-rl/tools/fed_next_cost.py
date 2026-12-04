"""fed_next_cost (user 2026-12-05 「연방 계획할 때부터 눈에 보여야할텐데」, E575-E578): what the next federation would still cost once this one
stands, counted over our buildings outside AND the free usable planets, so that a first federation which cuts a line of planets shows.

Found: a connected set of own outside buildings (as they are or a mine made a trading station), mines on free planets (or mine + trading
station) and satellites, with the power a federation needs.  Cost in power: ore 3, credit 1, QIC 4 (what the free
actions ask, rulebook p.16) and 3 a satellite (a token is bought with 1 ore).  The number of moves costs nothing (MOVE = 0; user 2026-12-05
「수를 줄이는건 의미가 없지 않나? 자원을 더 받으면 모를까」, E579).  Nothing that touches a federation is used.
A good answer, not always the cheapest one (one tree is kept for each hex and power), and a static one: today's range and
terraforming prices, opponents stand still."""
import heapq

MOVE = 0                # what a main move costs besides its price; E578 had 1000: moves before every price
ORE, CREDIT, QIC, SATELLITE = 3, 1, 4, 3
STATION_ORE, STATION_NEAR, STATION_FAR = 2, 3, 6
MOST_QIC = 3            # planets farther away are left out
NONE = 10**6            # no next federation


def _price(cost):
    return cost.get('ore', 0)*ORE+cost.get('credits', 0)*CREDIT+cost.get('qic', 0)*QIC


def stock(player):
    """What the seat holds, in the same units; power in bowl III counts 1 (it is a credit)."""
    return _price(player['resources'])+player['resources']['power']['bowl3']


def options(state, player):
    """{hex: [(power, cost)]} of our buildings and the free usable planets, the federations not looked at."""
    import teacher_patches as tp
    board = state['board']['hexes']
    others = [str(s['hex']) for p in state['players'] if p['player_id'] != player['player_id'] for s in p['structures']]

    def power(h, kind):
        return tp._fed_power(player, {'hex': h, 'kind': kind}, state)

    def station(h):
        near = any(tp._hex_distance(h, o) <= 2 for o in others)
        return MOVE+STATION_ORE*ORE+(STATION_NEAR if near else STATION_FAR)*CREDIT
    out, lost = {}, tp._lost_mine(state, player)
    for s in tp._fed_buildings(state, player):
        h = str(s['hex'])
        now = tp._fed_power(player, s, state)
        if now:
            out[h] = [(now, 0)]
            if tp._structure_kind(s) == 'Mine' and h != lost:
                out[h].append((power(h, 'TradingStation'), station(h)))
    for h, cell in board.items():
        planet = cell.get('planet')
        if h in out or not planet or planet.get('owner') is not None or cell['structures'] or not tp._fed_plan_usable(state, player, planet):
            continue
        cost = tp._mine_cost(state, player, h)
        if cost.get('qic', 0) <= MOST_QIC:
            mine = MOVE+_price(cost)
            out[h] = [(power(h, 'Mine'), mine), (power(h, 'TradingStation'), mine+station(h))]
    return out


def cost(state, player, hexes, satellites, choices=None):
    """Cost of the next federation after the one of these hexes and satellites; NONE when there is none."""
    import teacher_patches as tp
    board, need = state['board']['hexes'], tp._fed_threshold(player)
    choices = options(state, player) if choices is None else choices
    fed = {str(h) for h in (*(player.get('federated_hexes') or ()), *hexes, *satellites)}
    closed = fed | {str(n) for h in fed for n in tp._hex_neighbors(h)}
    ships = {str(c) for c in (state['board'].get('spaceship_tiles') or {}).values()}
    single = {h: c for h, c in choices.items() if h not in closed}
    for h, cell in board.items():
        if h not in closed and h not in ships and not cell.get('planet') and not cell['structures']:
            single[h] = [(0, SATELLITE)]
    single = dict(sorted(single.items()))          # one order in every process: the first of equal trees is the one kept
    near = {h: sorted(n for n in map(str, tp._hex_neighbors(h)) if n in single) for h in single}
    heap, count, best = [], 0, {}                  # best: (hex, power) -> cost; a tree is rooted at a hex, planets in it are not used twice
    done = {h: {} for h in single}                 # hex -> {power: (cost, planets)}

    def push(price, h, power, planets):
        nonlocal count
        power = min(power, need)
        if price < best.get((h, power), NONE):
            best[h, power] = price
            count += 1
            heapq.heappush(heap, (price, count, h, power, planets))
    for h, ways in single.items():
        for power, price in ways:
            push(price, h, power, frozenset([h]) if power else frozenset())
    while heap:
        price, _, h, power, planets = heapq.heappop(heap)
        if power in done[h] or price > best[h, power]:
            continue
        if power >= need:
            return price
        done[h][power] = (price, planets)
        for n in near[h]:
            for other, (more, theirs) in done[n].items():
                if not planets & theirs and power+other:
                    push(price+more, h, power+other, planets | theirs)
                    push(price+more, n, power+other, planets | theirs)
    return NONE
