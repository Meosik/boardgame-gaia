# Cycle 206 — 기준 교사 관찰 — PPO 관문 선별 첫 판(quartet-a), 6R

A = B = `tools/teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4.json`(199 스펙, env `GAIA_RESOURCE_BALANCE=1` ·
`GAIA_FEDERATION_SATELLITE_CAP=4,5` · `GAIA_FEDERATION_ONE_ROUTE=1`). A/B 아님 — 관찰(command). 부품 없음.
목적: PPO 관문(E876 모든 종족 연방 3개 이상) 선별 측정 첫 판. Queued 2026-12-30 (E885 뒤 사용자 「해」, 코덱스 토론 1/1 · 2/2).
Pre-registered: 판정 없음. 집계 = 결정 기록의 실제 FormFederation 횟수(`federation_token_counts.py --list`, 종족별; 의회 ·
연구 5단계 토큰 제외). 3개 미만 종족만 고른다. 집계 유효 조건: 완주 1/1, 오류 · 폴백 0, 'skipped … no longer replay' 줄 없음, 종족별 4행.
quartet-a(아이비츠 좌석 0 · 파이락 1 · 네블라 2 · 란티다 3), 고정 시드 quartet-a-2470 × 1판, 비교 4, 6R, agentmaco,
commit dfc8feec, 21:38 → 21:42 (4.6분). Result: lab/results/206-gate-quartet-a-one-game.md.

**Health: 깨끗.** 완주 1/1, 오류 · 타임아웃 · 폴백 0, 결정 299(좌석별 아이비츠 98 · 파이락 78 · 란티다 67 · 네블라 56),
연방 후보 누락 0. federation_token_counts 출력에 skipped 줄 없음, 종족 행 4개(모두 'in 1 seat-games') → 집계 유효.

## 연방 결성 수 (이 관찰의 주 지표 — 충전 A/B 아님)

| 종족 | 좌석 | 결성(6R) | 라운드 | 고른 토큰 | 최종 VP | 관문(≥3) |
|---|---:|---:|---|---|---:|---|
| 아이비츠 | 0 | 3 | R2 · R5 · R6 | 7점+2광석 · 7점+6돈 · 12점 | 103 | 충족 |
| 파이락 | 1 | 2 | R3 · R6 | 이클립스 7점+2파워토큰 · 7점+6돈 | 91 | 미달 |
| 란티다 | 3 | 2 | R4 · R6 | 7점+6돈 · 12점 | 102 | 미달 |
| 네블라 | 2 | 1 | R6 | 12점 | 48 | 미달 |

도구: `federation_token_counts.py --list`(결과 페이지). R1–R3 결성은 4좌석 합 2(아이비츠 R2 · 파이락 R3).
A/B가 아니므로 충전 표 · 신뢰구간 없음.

## Activation

해당 없음(부품 없음). 세 종족이 3개 미만 → 이 판에서 선별 대상은 파이락 · 란티다 · 네블라.

## Reading (HANDOFF 1 order)

- 한 판 · 한 시드 · 한 좌석이라 ① 잡음(시드 · 좌석 흔들림)을 배제 못 함 — 사전 등록대로 관문 통과 · 실패 판정은 하지 않고 후보만 고름.
- 네블라: 6R까지 결성 1(R6), VP 48로 다른 셋(91–103)의 절반 — 193–196에서도 R3까지 연방 0이 반복된 종족(193 2/2 · 194 2/2 · 195 그대로).
  가장 먼저 볼 종족. 원인(파워 · 건물 수 · 합법 기회 유무)은 미측정.
- 파이락 · 란티다: 결성 2, 둘째가 R6 — 183r(2연방 좌석 34곳 끝까지 합법 기회 0, 둘째 연방 25/38이 R6)과 같은 모양. 「기회 없음」인지 「기회를 버림」인지는 미측정.
- 첫 결성이 늦음: R1–R3 결성 2/4좌석. 관문 3개는 R1–R3 템포와 이어질 가능성(⑤ 측정창 문제는 아님 — 6R 전체를 셈).
- 건강 · 시간: 4.6분(예상 ≈5분 안).

코드 · 배포 변경 없음. lab 큐 비어 있음(다음 판은 검토 뒤 한 판씩: quartet-b → c → d → e).

## Proposal (user decision, nothing queued)

- (ㄱ) 사전 계획대로 다음 선별 판 207 = quartet-b 한 판(같은 스펙 · 같은 집계 · 같은 유효 조건, ≈5분).
- (ㄴ) 이 판의 3개 미만 세 종족 `federation_chances.py`로 6R 합법 결성 기회 셈(봇 턴, 판 없음) — 「기회 없음 / 버림」 구분.
- (ㄷ) 네블라 explain(첫 결성 R6 · VP 48의 원인, 봇 턴).
Bot recommendation: (ㄱ) 먼저(선별 다섯 판을 다 모아야 종족 목록이 정해짐), (ㄴ)은 같은 턴에 곁들임 — explain(ㄷ)은 다섯 판 뒤 미달 종족을 모아서.
