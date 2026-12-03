"""Every function attribute of the teacher tree that has a teacher_patches function in its wrapper chain after one factory call, by module.
Read only.
  scratch_factory_patched.py <factory suffix>
"""
import os
import sys
import types
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def ours(f, seen=None):
    seen = set() if seen is None else seen
    if not isinstance(f, types.FunctionType) or id(f) in seen:
        return False
    seen.add(id(f))
    return f.__module__ == 'teacher_patches' or any(ours(c.cell_contents, seen) for c in f.__closure__ or ())


def main():
    import teacher_patches as tp
    before = set(sys.modules)
    getattr(tp, next(n for n in dir(tp) if n.endswith(sys.argv[1])))('e362-20388@factions=Firaks,Itars,BalTaks,Xenos', bgg_openings=True, shared_factions=True)
    found = defaultdict(list)
    for name, module in sorted(sys.modules.items()):
        if module is tp or 'baseline-teacher' not in (getattr(module, '__file__', None) or '') and '/tools/' not in (getattr(module, '__file__', None) or ''):
            continue
        for key, value in vars(module).items():
            if ours(value):
                found[name].append(key)
            elif isinstance(value, type) and value.__module__ == name:
                found[name] += [f'{key}.{k}' for k, v in vars(value).items() if ours(v)]
    for name, keys in found.items():
        print(name, '(imported by the factory)' if name not in before else '', sorted(keys))


main()
