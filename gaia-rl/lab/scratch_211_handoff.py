"""211 큐: HANDOFF E896 추가, E881을 보관본으로 그대로 이동, 진행 중 갱신."""
from pathlib import Path

H = Path("gaia-rl/lab/HANDOFF.md")
A = Path("gaia-rl/lab/HANDOFF-archive.md")
h = H.read_text()
a = A.read_text()
lines = h.split("\n")
e881 = next(l for l in lines if l.startswith("- E881("))
e895 = next(l for l in lines if l.startswith("- E895("))
e896 = (
    "- E896(2026-12-31) **사용자 「진행」(E895 (ㄱ), 토론 1/1 · 2/2 수용 뒤) → 948e462 + 큐 211-gate-ordinal-chances 넣음(426aaf6)**: "
    "`federation_chances.py --by-ordinal`(Sonnet, 여러 run dir 받음, 순수 함수 `classify_ordinals` + `tools/test_federation_chances.py` 5개 통과 — "
    "pytest가 venv에 없어 직접 호출로 돌림)이 좌석마다 첫째 · 둘째 · 셋째 연방을 formed / legal_not_taken / no_candidate / unreached로 나눔. "
    "봇 작업 트리 재생은 IndexError(원래 판의 env GAIA_FEDERATION_SATELLITE_CAP=4,5 · GAIA_FEDERATION_ONE_ROUTE=1 없이 돌려 후보 목록이 달라짐 — "
    "이 두 env가 후보 생성을 좁히므로 no_candidate 해석 때 함께 봄)라 lab command로: 206–210 다섯 판 재생만, 판정 없음, "
    "건강 = 종료 0 + formed 수가 결과표와 같음, ≈5–10분. (ㄴ) 리벨리온 타일 토큰 룰북 대조는 결과 검토 턴에 함께."
)
lines.insert(lines.index(e895), e896)
lines.remove(e881)
h = "\n".join(lines)
h = h.replace("지금 목록은 E881부터; ", "지금 목록은 E882부터; ", 1)
h = h.replace("E880은 E895 때 이동.", "E880은 E895 때, E881은 E896 때 이동.", 1)
h = h.replace("최신 기록은 5a의 E881부터 역순, E877–E880은 보관본", "최신 기록은 5a의 E882부터 역순, E877–E881은 보관본", 1)
h = h.replace(
    "선별 끝, lab 큐 비어 있음, 다음 = 다섯 판 묶음 순번별 기회 셈(E895 (ㄱ)).",
    "선별 끝, **큐 211(다섯 판 순번별 기회 셈, 재생만) 넣음(E896)**.",
    1,
)
a = a.rstrip("\n") + "\n\n## 5a E881 (2026-12-31 HANDOFF 5a에서 그대로 이동, E896 커밋 때)\n\n" + e881 + "\n"
H.write_text(h)
A.write_text(a)
for k in ["E882부터; ", "E881은 E896", "E877–E881은 보관본", "큐 211(", "- E896("]:
    print(k, k in h)
