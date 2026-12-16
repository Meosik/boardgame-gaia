"""202: why Moweyds guide tracks stay (science, ai) with an academy/lab and no institute."""
import os
import sys

os.environ.update(GAIA_ENGINE_FIXES_2='1', GAIA_FEDERATION_SATELLITE_CAP='4,5', GAIA_FEDERATION_ONE_ROUTE='1',
                  GAIA_RESOURCE_BALANCE='1')
sys.path[:0] = ['gaia-rl/python', 'gaia-rl/baseline-teacher-20260917', 'gaia-rl/tools', 'gaia-rl']
from importlib import import_module
from tools.teacher_ab import resolve_teacher

SPEC = resolve_teacher('gaia-rl/tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json')
sys.path.insert(0, SPEC['source'])
m, _, a = SPEC['factory'].partition(':')
getattr(import_module(m), a)('gimt-quartet-729', target_seconds=1, maximum_seconds=1, **SPEC['kwargs'])
import teacher_patches as tp
import moweyds_rules
print('guide flag', tp._guide.get('moweyds_rules'), 'mj01 part?', 'mj01' in str(SPEC['kwargs'])[:5000])
p = {'faction': 'Moweyds', 'structures': [{'kind': {'Academy': 'Science'}, 'hex': '2,1'}, {'kind': 'Mine', 'hex': '0,0'}]}
print('rules guide', moweyds_rules.guide_tracks(p), 'faction_tracks', tp._faction_tracks(p))
