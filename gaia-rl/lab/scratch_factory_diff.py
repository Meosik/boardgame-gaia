"""Which functions does a second call of a teacher factory replace again?  Every function / class attribute of the teacher modules and every
value of tp._guide is compared after call 1, 2 and 3: only what changes between 2 and 3 too keeps stacking.  Read only.
  scratch_factory_diff.py <factory suffix> [<seed>]
"""
import os
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]


def functions():
    seen = {}
    for name, module in list(sys.modules.items()):
        path = getattr(module, '__file__', None) or ''
        if 'baseline-teacher' not in path and '/tools/' not in path:
            continue
        for key, value in list(vars(module).items()):
            if isinstance(value, types.FunctionType):
                seen[f'{name}.{key}'] = value
            elif isinstance(value, type) and getattr(value, '__module__', '') == name:
                for k, v in list(vars(value).items()):
                    if isinstance(v, types.FunctionType):
                        seen[f'{name}.{key}.{k}'] = v
            elif isinstance(value, (list, dict, set)) and not key.startswith('__'):
                seen[f'{name}.{key} (size)'] = len(value)
    return seen


def main():
    import teacher_patches as tp
    factory = getattr(tp, next(n for n in dir(tp) if n.endswith(sys.argv[1])))
    seed = sys.argv[2] if len(sys.argv) > 2 else 'e362-20388@factions=Firaks,Itars,BalTaks,Xenos'
    last, guide = None, None
    for n in (1, 2, 3):
        factory(seed, bgg_openings=True, shared_factions=True)
        now, g = functions(), {k: repr(v) for k, v in tp._guide.items()}
        if last is not None:
            print(f'## changed by call {n}')
            for key in sorted(now):
                if now[key] is not last.get(key) and now[key] != last.get(key):
                    v = now[key]
                    print('  ', key, '->', f'{v.__module__}:{v.__qualname__}:{v.__code__.co_firstlineno}' if callable(v) else (last.get(key), v))
            print('   guide', {k: (guide.get(k), v) for k, v in g.items() if guide.get(k) != v})
        last, guide = now, g


main()
