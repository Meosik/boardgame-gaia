# Cycle 209 — 기준 교사 6R 한 판 (quartet-d) — PPO 관문 선별 넷째 판, 6R

A = B = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json`(199 스펙, env `GAIA_RESOURCE_BALANCE=1` ·
`GAIA_FEDERATION_SATELLITE_CAP=4,5` · `GAIA_FEDERATION_ONE_ROUTE=1`). A/B 아님 — command 관찰 한 판(PPO 관문 E876 「모든 종족 연방 3개 이상」
선별 측정). Queued 2026-12-30 by E892(E891 (ㄱ), 코덱스 이상 없음 ⏩).
Pre-registered: 판정 없음. 집계 = 결정 기록의 실제 FormFederation 횟수(`federation_token_counts.py --list`, 종족별; 의회 · 연구 5단계 토큰 제외),
3개 미만 종족만 고른다. 유효 조건: 완주 1/1, 오류 · 폴백 0, 'skipped … games that no longer replay' 줄 없음, 종족 4행 모두 'in 1 seat-games'.
quartet-d(팅커로이드 · 지오덴 · 모웨이드 · 타클론), 고정 시드 quartet-d-2145(088 목록의 quartet-d 첫 시드) × 1판, 비교 4, 6R 완주,
agentmaco, commit c6af98a0, 22:43:00 → 22:45:54 (**2.9분**). Result: lab/results/209-gate-quartet-d-one-game.md.

**Health: 깨끗.** 완주 1/1, 오류 · 타임아웃 · 폴백 0, 결정 275(좌석 0 팅커로이드 78 · 1 지오덴 73 · 2 모웨이드 59 · 3 타클론 65),
비교 미탐색 결정 43 / 38(팔 표기는 좌석 구분일 뿐). skipped 줄 없음, 종족 4행 모두 'in 1 seat-games' → **집계 유효**.

## 충전 표 (해당 없음)

관찰 한 판이라 충전 판정 없음. 측정 대상 = 6R 결성 수.

| 종족 | 결성(FormFederation) | 라운드 | 고른 토큰 | 최종 VP |
|---|---:|---|---|---:|
| 팅커로이드 | 2 | R2 · R6 | 7점+2광석 · 12점 | 120 |
| 타클론 | 2 | R5 · R6 | TF 화성 LF 12점 · 12점 | 96 |
| 지오덴 | 2 | R3 · R6 | 리벨리온 LF 기술 타일 · 12점 | 65 |
| 모웨이드 | 1 | R3 | 8점+1QIC | 72 |

(`federation_token_counts.py --list`, 결과 .md의 by round 절.) R1–R3 결성 4좌석 합 3(206 · 207 2, 208 1). 결성 7번 중 R6 3번.

## Activation

관찰이라 부품 없음. 결성 직전 보유 자원(결과 .md 결성 줄): 지오덴 R3 돈 1 · 광석 1, 모웨이드 R3 돈 2 · 광석 3,
타클론 R5 광석 7 · 돈 4, 팅커로이드 R6 QIC 6 · 지식 5 남김.

## Reading (HANDOFF 1 순서)

- 네 종족 모두 3 미만 → 미달 후보 넷. 네 판 16종족 중 3개 이상은 아이비츠(206) 하나뿐. 한 판이라 종족 판정은 아님(① 잡음: 시드 · 좌석 하나).
- 모웨이드 1(R3 뒤 결성 없음)이 이 판의 최저. 타클론은 첫 연방 R5 — 193–199의 「타클론 R2–R3 광산 못 지음」 흐름과 같은 모양인지 미측정.
- 지오덴 첫 토큰이 리벨리온 LF 기술 타일 — 엔진이 연방 보상 선택지로 냄. 규칙상 맞는지 이 턴에 룰북 대조 안 함(미확인, 다섯 판 뒤 묶음 셈 때 확인).
- 결성 6R 몰림(R6 3/7)은 206 4번 · 207 0번 · 208 3번이라 공통 원인으로 앞세우지 않음.
- 건강 · 시간: 2.9분, 문제 없음.

코드 · 배포 변경 없음. 결과 쪽 검수 절 없음(command 작업). lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) 210 quartet-e 한 판: 같은 스펙 · 집계 · 유효 조건, 고정 시드 quartet-e-2697(088 목록의 quartet-e 첫 시드, 206–209와 같은 고르기), 6R, ≈5분 lab.
- (ㄴ) 다섯 판 뒤 묶어서: 결성 0–2 종족 첫째 · 둘째 · 셋째 연방별 합법 결성 기회 셈 — `federation_chances.py`(`:69–81`)는 종족 · 라운드별 기회와 좌석의 최초 기회만 세므로 먼저 좌석별 누적 결성 수(0 · 1 · 2)로 기회를 나누고, 순번마다 최초 기회 라운드와 반복 노출(합법 결정 수)을 따로 내는 옵션 추가(Sonnet, 토론 1/1 수용) + 지오덴 리벨리온 타일 토큰 룰북 대조(봇 턴).
- (ㄷ) 미달 종족 explain(봇 턴, (ㄴ) 뒤).
Bot recommendation: (ㄱ) → (ㄴ).
