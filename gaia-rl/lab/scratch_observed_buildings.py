"""OB01 observed game log: buildings left on the board at the end of each round per seat, and the base building
power sum (mine 1, trading station / research lab 2, planetary institute / academy 3). Tech effects (big building 4)
and charges are not in the log and are not counted. Ivits space stations are counted separately (not a building).

  scratch_observed_buildings.py [log.md]
"""
import re
import sys
from collections import Counter

LOG = sys.argv[1] if len(sys.argv) > 1 else 'gaia-rl/research/strategy/observed-uiqoo-20260916-log.md'
POWER = {'M': 1, 'TS': 2, 'RL': 2, 'PI': 3, 'AC': 3}
# (pattern, removed, added) — checked in order, first match wins
RULES = [('연구소→교역소 강등', 'RL', 'TS'), ('아카데미 업그레이드', 'RL', 'AC'), ('의회 업그레이드', 'TS', 'PI'),
         ('연구소 업그레이드', 'TS', 'RL'), ('교역소 업그레이드', 'M', 'TS'), ('광산 건설', None, 'M'),
         ('광산 배치', None, 'M'), ('의회 배치', None, 'PI'), ('우주정거장', None, 'SS')]


def main():
    b = {}
    rnd = 0
    out = []

    def snap(r):
        for f, c in b.items():
            p = sum(POWER[k] * v for k, v in c.items() if k in POWER)
            out.append((r, f, dict(c), p))

    for line in open(LOG, encoding='utf-8'):
        m = re.match(r'## (\d)라운드', line)
        if m:
            if rnd:
                snap(rnd)
            rnd = int(m.group(1))
            continue
        m = re.match(r'- (\S+): (.+)', line) if rnd == 0 else None
        if m:
            f, act = m.groups()
        else:
            m = re.match(r'\|\s*\d+\s*\|[^|]*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|', line)
            if not m or not rnd:
                continue
            f, act = m.groups()
        if f == '출처':
            continue
        c = b.setdefault(f, Counter())
        for part in act.split(' / '):    # one row can hold several actions (e.g. academy upgrade / mine build)
            for pat, rem, add in RULES:
                if pat in part:
                    if rem:
                        if c[rem] <= 0:
                            print('WARN negative', rnd, f, act)
                        c[rem] -= 1
                    c[add] += 1
                    break
    snap(rnd)
    for r, f, c, p in out:
        print(f'R{r}', f, {k: c.get(k, 0) for k in ('M', 'TS', 'RL', 'PI', 'AC', 'SS')}, 'power', p)


if __name__ == '__main__':
    main()
