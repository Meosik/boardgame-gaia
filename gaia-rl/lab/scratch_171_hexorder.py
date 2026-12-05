import json, sys
sys.path[:0] = ['gaia-rl/python']
from gaia_rl import Environment
env = Environment('e362-20388', 2000)
s = json.loads(env.snapshot_json())['state']
print(list(s['board']['hexes'])[:6])
