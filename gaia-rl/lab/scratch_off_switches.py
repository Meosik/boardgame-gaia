"""Which teacher_patches._guide entries stay off/falsy after building the 193 teacher spec (owner 12-16 「꺼져있는 규칙」)."""
import json
import os
import sys

rl = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [os.path.join(rl, 'python'), os.path.join(rl, 'baseline-teacher-20260917'), os.path.join(rl, 'tools')]
import teacher_patches as tp  # noqa: E402

spec = json.load(open(os.path.join(rl, 'tools', 'teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json')))
tp.teacher_current(0, **spec['kwargs'])
off = sorted(k for k, v in tp._guide.items() if not v)
on = sorted(k for k, v in tp._guide.items() if v)
print('off', len(off), off)
print('on', len(on))
