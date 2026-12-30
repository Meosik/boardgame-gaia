# Cycle 207 — 기준 교사 네 좌석 — PPO 관문 선별 둘째 판(quartet-b), 6R

A = B = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json`(199 스펙, env `GAIA_RESOURCE_BALANCE=1` ·
`GAIA_FEDERATION_SATELLITE_CAP=4,5` · `GAIA_FEDERATION_ONE_ROUTE=1`). 시험 부품 없음 — 관찰(command), A/B 아님.
PPO 관문(E876: 모든 종족 연방 3개 이상) 선별 측정 둘째 판. 큐 = E888(E887 (ㄱ), 코덱스 이상 없음 → 진행).
사전 등록: 판정 없음. 집계 = 결정 기록의 실제 FormFederation 횟수(`federation_token_counts.py --list`, 종족별),
의회 · 연구 5단계 토큰은 세지 않음. 3개 미만 종족만 고름. 유효 조건: 완주 1/1, 오류 · 폴백 0, 'skipped … games that
no longer replay' 줄 없음, 종족 4행 모두 'in 1 seat-games'.
매드 안드로이드(Bescods) · 발타크(BalTaks) · 아이타(Itars) · 글린(Gleens), 고정 시드 quartet-b-5187 × 1판(좌석 0–3 이 순서),
비교 4, 6R, agentmaco, commit 26dcf95a, 21:47:56 → 21:51:23(3.5분). Result: lab/results/207-gate-quartet-b-one-game.md.

**Health: 깨끗 → 집계 유효.** 완주 1/1, 오류 · 타임아웃 · 폴백 0, 결정 209(좌석 0 · 2 = A 119, 좌석 1 · 3 = B 90),
비교 미탐색 결정 32 / 31. skipped 줄 없음, 종족 4행 모두 'in 1 seat-games'.

## 연방 결성 수 (A/B 아님 — 충전 판정 대신 사전 등록된 집계)

| 종족 | 좌석 | 결성(6R) | 라운드 | 고른 토큰 | 최종 VP |
|---|---:|---:|---|---|---:|
| 매드 안드로이드 | 0 | 2 | R2 · R5 | 8점+1QIC ×2 | 101 |
| 발타크 | 1 | **0** | — | — | 55 |
| 아이타 | 2 | 1 | R3 | 8점+1QIC | 86 |
| 글린 | 3 | **0** | — | — | 49 |

(`federation_token_counts.py --list`.) R1–R3 결성 4좌석 합 2(206도 2). 세 번 모두 8점+1QIC — 매드 안드로이드 R5는
광석 12 · 돈 18을 들고도 같은 토큰.

## Activation

해당 없음(부품 없음). 결성 0인 발타크 · 글린은 VP도 최하 둘(55 · 49) — 206의 네블라(결성 1, VP 48)와 같은 모양.

## Reading (HANDOFF 1 order)

- 네 종족 모두 3 미만 → 미달 후보 넷. 206과 합치면 8종족 중 **아이비츠(3)만 관문 선**, 나머지 7종족 0–2.
  한 판씩이라 ① 잡음(시드 · 좌석)이 크고 관문 판정은 하지 않는다(사전 등록).
- 두 판 모두 R1–R3 결성이 4좌석 합 2, 둘째 연방은 R5–R6. 다만 첫 연방 지연을 공통 원인으로 앞세우기엔 근거가 약하다
  (토론 1/1 수용): 아이비츠(206)와 매드 안드로이드(207)는 둘 다 R2 · R5에 결성했고 **셋째 연방에서 갈렸다**(R6 3 vs 2).
  원인은 다섯 판 뒤 합법 결성 기회를 첫째 · 둘째 · 셋째 연방별로 나눠 세어 가린다. 「3 미만 종족만 고르기」는 지금까지 거의 전원을 고름.
- 토큰이 늘 8점+1QIC — 메모리 「토큰은 계획 따라」와 어긋날 수 있으나 판마다 계획 확인 전엔 결함으로 보지 않음.
- 결과 쪽 검수 절 없음.

코드 · 배포 변경 없음. lab 큐 비어 있음. 사전 계획대로 다음은 quartet-c 한 판.

## Proposal (user decision, nothing queued)

- (ㄱ) 208 quartet-c 한 판(같은 스펙 · 집계 · 유효 조건, quartet-c 첫 시드, ≈5분 lab) — 사전 계획(c → d → e).
- (ㄴ) 결성 0–2개 전 종족(지금까지 파이락 · 란티다 · 네블라 · 매드 안드로이드 · 아이타 · 발타크 · 글린, 비교로 3개인
  아이비츠도)의 합법 결성 기회 셈(`federation_chances.py`, 봇 턴) — 첫째 · 둘째 · 셋째
  연방별로 나눠 「기회 없음」인지 「기회 있는데 안 함」인지 가름. 다섯 판 뒤 묶는 편이 싸다.
- (ㄷ) 미달 종족 explain(봇 턴, 다섯 판 뒤).
Bot recommendation: (ㄱ), 다섯 판 끝나면 (ㄴ) → (ㄷ).
