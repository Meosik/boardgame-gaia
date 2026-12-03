"""The wrapper chain (outermost first) of every function a second factory call replaces, after 1 and after 2 calls.  Read only.
  scratch_factory_chain.py <factory suffix> [<seed>]
"""
import os
import sys
import types
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path[:0] = [str(Path.home()/'projects/gaia-lab/gaia-rl/python'), str(ROOT/'baseline-teacher-20260917'), str(ROOT/'tools')]
NAMES = ('bgg_openings.planning:goals', 'bgg_openings.planning:select_action', 'current_actions.conservation:critical_paths',
         'faction_teachers.paths:goals', 'four_factions.preparation:Policies.rank', 'four_factions.preparation:goals_for',
         'four_factions.preparation:leaf_value', 'four_factions.preparation:rollout', 'four_factions.teacher:critical_proofs')


def label(f):
    extra = ''
    for name, cell in zip(f.__code__.co_freevars, f.__closure__ or ()):
        if name == 'adjust':
            extra = '=' + cell.cell_contents.__name__
    return f'{f.__module__}:{f.__qualname__.replace(".<locals>", "")}:{f.__code__.co_firstlineno}{extra}'


def chain(f):
    out = []
    while isinstance(f, types.FunctionType) and len(out) < 300:
        out.append(label(f))
        nexts = [c.cell_contents for n, c in zip(f.__code__.co_freevars, f.__closure__ or ())
                 if isinstance(c.cell_contents, types.FunctionType) and c.cell_contents is not f and n != 'adjust'
                 and (n.startswith(('inner', 'original', 'base', 'old', 'previous', 'saved')) or n == f.__name__)]
        f = nexts[0] if nexts else None
    return out


def main():
    import teacher_patches as tp
    factory = getattr(tp, next(n for n in dir(tp) if n.endswith(sys.argv[1])))
    seed = sys.argv[2] if len(sys.argv) > 2 else 'e362-20388@factions=Firaks,Itars,BalTaks,Xenos'
    chains = []
    for _ in range(2):
        factory(seed, bgg_openings=True, shared_factions=True)
        now = {}
        for name in NAMES:
            module, path = name.split(':')
            f = sys.modules[module]
            for part in path.split('.'):
                f = getattr(f, part)
            now[name] = chain(f)
        chains.append(now)
    import hashlib
    print('first call', hashlib.sha1(repr([[x.rsplit(':', 1)[0] if '=' not in x else x.rsplit('=', 1)[1] for x in chains[0][n]] for n in NAMES]).encode()).hexdigest()[:12],
          'same chains after the second', chains[0] == chains[1])
    for name in NAMES:
        one, two = (c[name] for c in chains)
        if one == two:
            continue
        print(f'## {name}: {len(one)} -> {len(two)} layers; innermost {one[-1]} / {two[-1]}')
        print('   more often after the second call:', dict(Counter(two)-Counter(one)))
        print('   no longer there:', dict(Counter(one)-Counter(two)))


main()
