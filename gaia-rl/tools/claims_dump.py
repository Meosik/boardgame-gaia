"""Print the faction claims of one faction (all statuses or only N) compactly, for classification into claims-class/.

  gaia-rl/.venv/bin/python gaia-rl/tools/claims_dump.py <faction substring> [--all]

One block per claim: id, current status, 출처, 주제, 조건, 추천_판단, 이유, 예외_주의, 신뢰도. Read-only.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claims_code_map as m


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    show_all = '--all' in sys.argv
    if not args:
        print(__doc__)
        return
    key = args[0]
    rows = list(m._read(m.CSV)[1])
    for path in sorted(m.NEW_DIR.glob('*.csv')):
        rows += m._read(path)[1]
    n = 0
    for r in rows:
        faction = r['종족'].strip()
        if faction.startswith('공통') or key not in faction:
            continue
        status = m.value_for(r)
        if not show_all and status != 'N':
            continue
        n += 1
        print(f"## {r['id']} [{status[:40]}] ({faction}; {r['출처']})")
        print(f"주제: {r['주제']} | 조건: {r['조건']} | 신뢰도: {r.get('신뢰도', '')}")
        print(f"추천: {r['추천_판단']}")
        if r.get('이유'):
            print(f"이유: {r['이유']}")
        if r.get('예외_주의'):
            print(f"예외: {r['예외_주의']}")
    print(f'-- {n} claims')


if __name__ == '__main__':
    main()
