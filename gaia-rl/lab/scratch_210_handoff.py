"""210 정리: HANDOFF 표 210 행 · E895 추가, 197 행 · E880을 보관본으로 그대로 이동."""
from pathlib import Path

H = Path("gaia-rl/lab/HANDOFF.md")
A = Path("gaia-rl/lab/HANDOFF-archive.md")
h = H.read_text()
a = A.read_text()
lines = h.split("\n")

row197 = next(l for l in lines if l.startswith("| 197 |"))
e880 = next(l for l in lines if l.startswith("- E880("))
row209 = next(l for l in lines if l.startswith("| 209 |"))
e894 = next(l for l in lines if l.startswith("- E894("))

row210 = (
    "| 210 | **PPO 관문 선별 다섯째 판 — command, A/B 아님**(E894, 206–209와 같은 스펙 · 집계 · 유효 조건) — 199 스펙 네 좌석, "
    "quartet-e(다카니안 · 스페이스 자이언트 · 테란 · 제노스) 고정 시드 quartet-e-2697 × 1판, 6R, 05716a20, **5.0분** | "
    "**깨끗**(1/1, 오류 · 타임아웃 · 폴백 0, 결정 291, skipped 줄 없음 · 종족 4행 → 집계 유효). **결성(`federation_token_counts.py --list`) "
    "제노스 3(R3 · R6 · R6) · 다카니안 2(R3 · R6) · 스페이스 자이언트 2(R3 · R6) · 테란 1(R5)**; R1–R3 결성 4좌석 합 3, 결성 8번 중 R6 4번. "
    "최종 VP 테란 134 · 스페이스 자이언트 103 · 다카니안 91 · 제노스 76(결성 순과 거꾸로) | "
    "관찰(한 판, 판정 없음): 미달 후보 셋. **다섯 판 20종족 중 3 이상은 아이비츠 · 제노스 둘**(0 → 2 · 1 → 6 · 2 → 10). 결과 쪽 검수 절 없음. "
    "코드 · 배포 변경 없음, lab 큐 비어 있음. **다음 제안(큐 안 넣음, 5a E895)**: (ㄱ) `federation_chances.py` 연방 순번 분리 옵션(Sonnet) → "
    "다섯 판 묶어 미달 18종족 순번별 합법 결성 기회 셈(봇 턴) (ㄴ) 리벨리온 타일 토큰 룰북 대조(봇 턴) (ㄷ) explain; 봇 추천 (ㄱ)+(ㄴ) |"
)
e895 = (
    "- E895(2026-12-30 23:00) **210-gate-quartet-e-one-game 완료** → 사이클 문서 `research/strategy/cycles/210-gate-quartet-e-one-game.md`. "
    "깨끗 1/1(오류 · 폴백 0, 5.0분, skipped 줄 없음 · 종족 4행 → 집계 유효). 6R 결성 수(`federation_token_counts.py --list`): "
    "**제노스 3(R3 · R6 · R6) · 다카니안 2(R3 · R6) · 스페이스 자이언트 2(R3 · R6) · 테란 1(R5)**(VP 76 · 91 · 103 · 134). R1–R3 결성 합 3, R6 결성 4/8. "
    "선별 다섯 판(206–210) 끝: 20종족 중 3 이상 아이비츠 · 제노스 둘, 2 → 10종족, 1 → 6, 0 → 2(발타크 · 글린). 판정 없음. 결과 쪽 검수 절 없음. "
    "코드 · 배포 변경 없음. **사용자 답 대기(큐 안 넣음)**: (ㄱ) `federation_chances.py`에 좌석별 누적 결성 순번(첫째 · 둘째 · 셋째) 분리 옵션"
    "(Sonnet, 시험 포함, E893 (ㄴ) 토론 1/1) → 206–210 다섯 판 묶어 미달 18종족의 순번별 최초 합법 결성 기회 라운드 · 반복 노출 셈(봇 턴, 새 판 없음) "
    "(ㄴ) 209 지오덴 리벨리온 LF 기술 타일 토큰 룰북 대조(봇 턴) (ㄷ) 미달 종족 explain((ㄱ) 결과로 골라서). 봇 추천 (ㄱ)+(ㄴ)."
)

lines.insert(lines.index(row209) + 1, row210)
lines.insert(lines.index(e894), e895)
lines.remove(row197)
lines.remove(e880)
h = "\n".join(lines)

h = h.replace("196은 2026-12-30 209 정리 때). 여기는", "196은 2026-12-30 209 정리 때, 197은 2026-12-30 210 정리 때). 여기는", 1)
h = h.replace("지금 목록은 E880부터; ", "지금 목록은 E881부터; ", 1)
h = h.replace("E879는 E894 때 이동.", "E879는 E894 때, E880은 E895 때 이동.", 1)
h = h.replace("최신 기록은 5a의 E880부터 역순, E877–E879는 보관본", "최신 기록은 5a의 E881부터 역순, E877–E880은 보관본", 1)
h = h.replace(
    "**큐 210(quartet-e-2697) 넣음(E894)**, 다음 = 다섯 판 묶음 기회 셈(E893 (ㄴ)).",
    "**210(quartet-e-2697) 완료(E895: 제노스 3 · 다카니안 2 · 스페이스 자이언트 2 · 테란 1; 다섯 판 20종족 중 3 이상 아이비츠 · 제노스 둘)**, "
    "선별 끝, lab 큐 비어 있음, 다음 = 다섯 판 묶음 순번별 기회 셈(E895 (ㄱ)).",
    1,
)
h = h.replace("사용자 답 대기: E893 (ㄱ)–(ㄷ) ·", "사용자 답 대기: E895 (ㄱ)–(ㄷ) ·", 1)

a = a.rstrip("\n") + (
    "\n\n## 2장 결과표 197 (2026-12-30 HANDOFF 2장에서 그대로 이동, 210 정리 때)\n\n"
    "| 사이클 | 내용 | 결과 | 상태 |\n|---|---|---:|---|\n" + row197 + "\n"
    "\n## 5a E880 (2026-12-30 HANDOFF 5a에서 그대로 이동, E895 커밋 때)\n\n" + e880 + "\n"
)
H.write_text(h)
A.write_text(a)
for k in ["197은 2026-12-30 210", "E881부터; ", "E880은 E895", "E877–E880은 보관본", "210(quartet-e-2697) 완료", "E895 (ㄱ)–(ㄷ)"]:
    print(k, k in h)
print("rows", sum(1 for l in h.split("\n") if l.startswith("| 2") or l.startswith("| 19")))
print("E", sum(1 for l in h.split("\n") if l.startswith("- E")))
