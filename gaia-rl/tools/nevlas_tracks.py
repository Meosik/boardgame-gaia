"""nevlas_tracks (user 2026-12-04 「제대로 트랙 탔고?」, E560-E561): Nevlas' research order and the last knowledge of a round.

Order, rounds 1-5: Economy 2, Science 3, Navigation 2, or Science 3 first where teacher_patches.science_first holds (the user's condition of 2026-10-20).
Sources: Economy and Science first, Navigation after them and only to 2 (B8-02, B08-S14), no synergy with the Gaia track (B08-S15); base game sources.
A step or a tile's step on another track is banned while the same move is open on the next track of the order; with the order done,
Navigation and Gaia are banned while another track is open.  The choice of the tile itself is left alone (first tile: 4 charges, B08-S12).

Last knowledge: when the pass leads the ranking and tokens can make the 4th knowledge (faction ability, 1 token of bowl III = 1 knowledge), that way gets
one comparison, with the fewest burns, 2 tokens left in the bowls (keep_token).  B8-01: no burning at the end of a round except for "4 knowledge -> a step"."""
import json

ECONOMY_FIRST = (('economy', 2), ('science', 3), ('navigation', 2))
SCIENCE_FIRST = (('science', 3), ('economy', 2), ('navigation', 2))
LATE = ('Navigation', 'GaiaProject')
LAST_ROUND = 5
KEY, NAME = '_knowledge_four', 'knowledge-four'
WHY = 'nevlas_tracks: Economy 2, Science 3, Navigation 2 in this order, Navigation 3 and Gaia last (E561)'


def ours(snapshot):
    actor, state = snapshot.get('player'), snapshot['state']
    return actor is not None and 'ActionPhase' in str(state.get('phase')) and 1 <= (state.get('round') or 0) <= LAST_ROUND \
        and state['players'][actor]['faction'] == 'Nevlas'


def next_track(player, science_first):
    """Key of the first track of the order that is not there yet; None when it is done."""
    levels = player.get('research_tracks') or {}
    return next((t for t, level in (SCIENCE_FIRST if science_first else ECONOMY_FIRST) if levels.get(t, 0) < level), None)


def _split(action):
    """(the action without its track, the track it goes up) of a research step or a tile with a free choice of track."""
    choice = action.get('tech_tile_choice')
    if isinstance(choice, dict) and choice.get('advance_track'):
        return json.dumps({**action, 'tech_tile_choice': {**choice, 'advance_track': None}}, sort_keys=True), choice['advance_track']
    if action.get('track'):
        return json.dumps({**action, 'track': None}, sort_keys=True), action['track']
    return None, None


def off_order(snapshot, live, wanted):
    """Live candidates on another track than `wanted` (engine name) where the same move is live on it; without one, Navigation and Gaia where
    the same move is live on another track."""
    groups = {}
    for i in live:
        key, track = _split(snapshot['candidates'][i]['action'])
        if key:
            groups.setdefault(key, {})[i] = track
    out = set()
    for group in groups.values():
        good = {i for i, t in group.items() if (t == wanted if wanted else t not in LATE)}
        if good:
            out |= group.keys()-good
    return out


def last_knowledge(player, keep):
    """(burns, knowledge) that bring 3 or less knowledge to 4 with the fewest burns and `keep` tokens left in the bowls; None when not possible."""
    r = player['resources']
    w, need = r['power'], 4-r['knowledge']
    if need < 1:
        return None
    burns = max(0, need-w['bowl3'])
    if 2*burns > w['bowl2'] or w['bowl1']+w['bowl2']+w['bowl3']-burns-need < keep:
        return None
    return burns, need


def next_step(snapshot, keep):
    """Index of the burn, or of the ability when nothing is to burn; None."""
    found = last_knowledge(snapshot['state']['players'][snapshot['player']], keep)
    if found is None:
        return None
    kind, count = ('BurnPower', found[0]) if found[0] else ('PowerToGaiaKnowledge', found[1])
    return next((i for i, c in enumerate(snapshot['candidates']) if c['action'].get('kind') == kind and c['action'].get('count') == count), None)
