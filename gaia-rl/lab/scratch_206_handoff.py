"""206 review: HANDOFF row 206 + E887, move row 193 and 5a E868-E872 to the archive (section 7 size rule)."""
from pathlib import Path

H = Path("gaia-rl/lab/HANDOFF.md")
A = Path("gaia-rl/lab/HANDOFF-archive.md")
lines = H.read_text().split("\n")

ROW = ("| 206 | **PPO 관문 선별 첫 판 — command, A/B 아님**(E885 뒤 사용자 「해」, 코덱스 토론 1/1 · 2/2; 관문 E876 모든 종족 연방 3개+) — "
       "199 스펙 네 좌석, quartet-a(아이비츠 · 파이락 · 네블라 · 란티다) 고정 시드 quartet-a-2470 × 1판, 6R, dfc8feec, **4.6분** | "
       "**깨끗**(1/1, 오류 · 타임아웃 · 폴백 0, 결정 299, skipped 줄 없음 · 종족 4행 → 집계 유효). "
       "**결성(FormFederation, `federation_token_counts.py --list`) 아이비츠 3(R2 · R5 · R6) · 파이락 2(R3 · R6) · 란티다 2(R4 · R6) · 네블라 1(R6)**; "
       "R1–R3 결성 4좌석 합 2. 최종 VP 아이비츠 103 · 란티다 102 · 파이락 91 · 네블라 48 | "
       "관찰(한 판, 판정 없음): 미달 후보 파이락 · 란티다 · 네블라(네블라는 193–196 R3 연방 0과 같은 종족). 결과 쪽 검수 절 없음. "
       "코드 · 배포 변경 없음, lab 큐 비어 있음. **다음 제안(큐 안 넣음, 5a E887)**: (ㄱ) 207 quartet-b 한 판(≈5분) "
       "(ㄴ) 미달 세 종족 합법 결성 기회 셈(봇 턴) (ㄷ) 네블라 explain(다섯 판 뒤 묶어서); 봇 추천 (ㄱ) |")

E = ("- E887(2026-12-30 21:50) **206-gate-quartet-a-one-game 완료** → 사이클 문서 `research/strategy/cycles/206-gate-quartet-a-one-game.md`. "
     "깨끗 1/1(오류 · 폴백 0, 4.6분, skipped 줄 없음 · 종족 4행 → 집계 유효). 6R 결성 수(`federation_token_counts.py --list`): "
     "**아이비츠 3 · 파이락 2 · 란티다 2 · 네블라 1**(네블라 R6 하나뿐, VP 48 — 나머지 91–103). R1–R3 결성 4좌석 합 2. "
     "한 판이라 관문 판정 없음, 미달 후보 = 파이락 · 란티다 · 네블라. 파이락 · 란티다는 둘째 연방이 R6(183r 「기회 없음」 모양과 같은지 미측정). "
     "결과 쪽 검수 절 없음. 코드 · 배포 변경 없음. **사용자 답 대기(큐 안 넣음)**: (ㄱ) 207 quartet-b 한 판(같은 스펙 · 집계 · 유효 조건, ≈5분 lab) "
     "(ㄴ) 미달 세 종족 `federation_chances.py` 합법 결성 기회 셈(봇 턴) (ㄷ) 네블라 explain(봇 턴, 다섯 판 뒤 미달 종족과 묶어서). 봇 추천 (ㄱ).")

# table: insert row after 205c, remove 193
i205c = next(i for i, l in enumerate(lines) if l.startswith("| 205c |"))
lines.insert(i205c + 1, ROW)
i193 = next(i for i, l in enumerate(lines) if l.startswith("| 193 |"))
row193 = lines.pop(i193)

# 5a: insert E887 above E886, remove E868-E872
i886 = next(i for i, l in enumerate(lines) if l.startswith("- E886("))
lines.insert(i886, E)
moved = []
for n in (872, 871, 870, 869, 868):
    j = next(i for i, l in enumerate(lines) if l.startswith(f"- E{n}("))
    moved.append(lines.pop(j))

text = "\n".join(lines)
text = text.replace("192d–192f는 2026-12-30 205c 정리 때)", "192d–192f는 2026-12-30 205c 정리 때, 193은 2026-12-30 206 정리 때)", 1)
text = text.replace("지금 목록은 E868부터.", "지금 목록은 E873부터; E868–E872는 2026-12-30 206 정리 때 이동.", 1)
H.write_text(text)

arch = A.read_text().rstrip("\n")
arch += ("\n\n## 2장 결과표 193 (2026-12-30 HANDOFF 2장에서 그대로 이동, 206 정리 때)\n\n"
         "| 사이클 | 내용 | 결과 | 상태 |\n|---|---|---:|---|\n" + row193 +
         "\n\n## 5a E868–E872 (2026-12-30 HANDOFF 5a에서 그대로 이동, 206 정리 때)\n\n" + "\n".join(moved) + "\n")
A.write_text(arch)
print("ok", len(moved), row193[:10])
