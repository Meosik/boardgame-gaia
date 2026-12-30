import sys
p = "gaia-rl/lab/HANDOFF.md"
a = "gaia-rl/lab/HANDOFF-archive.md"
t = open(p, encoding="utf-8").read()
lines = t.split("\n")

def once(s, old, new):
    if s.count(old) != 1:
        sys.exit("not once: %r (%d)" % (old, s.count(old)))
    return s.replace(old, new)

idx = [i for i, l in enumerate(lines) if l.startswith("- E879(")]
if len(idx) != 1:
    sys.exit("E879 lines %d" % len(idx))
e879 = lines.pop(idx[0])
i893 = [i for i, l in enumerate(lines) if l.startswith("- E893(")]
if len(i893) != 1:
    sys.exit("E893 lines")
new = "- E894(2026-12-30) **⏩(코덱스 이상 없음) E893 (ㄱ) → 큐 210-gate-quartet-e-one-game 넣음**: 206–209와 같은 스펙 · 집계 · 유효 조건, quartet-e 고정 시드 quartet-e-2697(088 목록의 quartet-e 첫 시드) × 1판, 6R, 비교 4, ≈5분. 판정 없음, 3개 미만 종족만 고름. 다음 = 결과 검토 뒤 다섯 판 묶음 셈(E893 (ㄴ), federation_chances 순번 분리 옵션 먼저)."
lines.insert(i893[0], new)
t = "\n".join(lines)
t = once(t, "lab 큐 비어 있음, 다음 e(quartet-e-2697 한 판) → 다섯 판 묶음 기회 셈.", "**큐 210(quartet-e-2697) 넣음(E894)**, 다음 = 다섯 판 묶음 기회 셈(E893 (ㄴ)).")
t = once(t, "지금 목록은 E879부터;", "지금 목록은 E880부터;")
t = once(t, "E877 · E878은 E893 때 이동.", "E877 · E878은 E893 때, E879는 E894 때 이동.")
t = once(t, "최신 기록은 5a의 E879부터 역순, E877 · E878은 보관본", "최신 기록은 5a의 E880부터 역순, E877–E879는 보관본")
open(p, "w", encoding="utf-8").write(t)
s = open(a, encoding="utf-8").read()
if not s.endswith("\n"):
    s += "\n"
s += "\n## 5a E879 (2026-12-30 HANDOFF 5a에서 그대로 이동, E894 커밋 때)\n\n" + e879 + "\n"
open(a, "w", encoding="utf-8").write(s)
