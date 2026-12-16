"""202: one game — per seat per round new buildings/upgrades/feds, research-track actions per round, source_tracks blocks."""
import collections
import gzip
import json
import sys
from pathlib import Path

RUN = sys.argv[1] if len(sys.argv) > 1 else 'lab-202-gimt-sourcetracks-one-game'
G = next(Path('/home/sohegi/projects/gaia-lab/gaia-rl/runs/' + RUN).glob('pair-*/game-*'))
res = json.loads((G / 'result.json').read_text())
f = res['factions']
SKIP = ('Upgrade', 'Gaia', 'Downgrade', 'TradingStation', 'ResearchLab', 'PlaceStarting')
new = collections.defaultdict(collections.Counter)
upg = collections.defaultdict(collections.Counter)
fed = collections.defaultdict(collections.Counter)
tracks = collections.defaultdict(list)
blocked = collections.defaultdict(collections.Counter)
first = True
for line in gzip.open(G / 'decisions.jsonl.gz', 'rt'):
    r = json.loads(line)
    a = r['chosen']['action']
    if first:
        print('keys', sorted(r.keys()))
        first = False
    t = a.get('type') or ''
    s, rd = r['seat'], r['round']
    if t == 'FormFederation':
        fed[s][rd] += 1
    if 'Upgrade' in t:
        upg[s][rd] += 1
    if a.get('coord') and rd >= 1 and not any(x in t for x in SKIP):
        new[s][rd] += 1
    tr = a.get('track') or a.get('research_track') or a.get('tech_track')
    if tr:
        tracks[s].append('R%d:%s:%s' % (rd, t[:14], tr))
    for k, v in (r.get('blocked_reasons') or {}).items():
        if 'track' in k.lower() or 'source' in k.lower():
            blocked[s][k[:50]] += v
for s in range(4):
    print('%d %-8s VP %3d new %s upg %s fed %s' % (
        s, f[s], res['scores'][str(s)],
        ' '.join(str(new[s][k]) for k in range(1, 7)),
        ' '.join(str(upg[s][k]) for k in range(1, 7)),
        ' '.join(str(fed[s][k]) for k in range(1, 7))))
    print('   tracks', ' '.join(tracks[s]))
    print('   blocked', blocked[s].most_common(4))
for k in ('economy_research_tile_side', 'economy_side'):
    if k in res:
        print(k, res[k])
