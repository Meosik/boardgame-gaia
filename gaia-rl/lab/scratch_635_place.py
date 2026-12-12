"""E635: place_rules picks on setup states, played in sequence (each seat places by the rules), plus the keys of every place."""
import json, sys
from gaia_rl import Environment
import teacher_patches as tp

for seed in sys.argv[1:] or ['quartet-a-77579']:
    env = Environment(seed, 2000)
    snap = json.loads(env.snapshot_json())
    tp._guide.update({'mj01': True, 'place_rules': True})
    while any(c['action']['type'] == 'PlaceStartingStructure' for c in snap['candidates']):
        st, a = snap['state'], snap['player']
        places = {i: c['action']['coord'] for i, c in enumerate(snap['candidates']) if c['action']['type'] == 'PlaceStartingStructure'}
        keys = sorted(((tp.place_rules_key(st, a, c), c) for c in places.values()), reverse=True)
        pick = tp.place_rules_pick(snap)
        print(seed, st['players'][a]['faction'], 'pick', places[pick], keys[0][0], '| next', [(k, c) for k, c in keys[1:3]], 'n', len(places))
        env.step(snap['decision_id'], pick)
        snap = json.loads(env.snapshot_json())
