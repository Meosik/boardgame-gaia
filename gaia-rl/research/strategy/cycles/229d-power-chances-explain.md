# Cycle 229d — 229c miss 열 결정 explain — command, 재생만, 큐 지운 재선택의 점수 순위 · 비교 계획 가치

A/B 아님. `lab/scratch_229_power_chances.py` explain 모드(9a39b41 · 4ff3877): 지정 좌석 · step에서 그 결정만 큐를 지운
교사 메모리 복사로 다시 choose, 후보 점수 순위 상위 8 + 고른 수 · 최선 열린 순증 수, 비교 계획(목표 · 첫 수 · 가치),
검색 예산 · 중단 사유, `explain_check chosen_is_top`(동점 최고점 True). Queued 2027-01-02 by E936 (ㄱ) ⏩ · 사용자 「ㄱㄱ」(E937), 토론 1/1 · 2/2 반영.
Pre-registered verdict(탐색용, 큐 note): (가) 음수 차 5블록 — 블록마다 chosen_is_top · audit selected로 선택 사유,
일반화는 다섯을 다 본 수로만(예: 5/5 False · 계획 경로면 「음수 차 = 선택 경로」). (나) 양수 차 5블록 — 순증 수가 첫 수인
계획이 비교됐고 고른 계획보다 가치가 낮으면 「비교돼서 짐」, 비교 안 됐으면 「검색 범위 밖」; 셋 이상 「비교돼서 짐」 →
다음 = 그 계획 가치 항 분해(후속 수 · 평가 지평 · 잡음, 건물 단가 원인 판정은 분해 전까지 보류), 셋 이상 「범위 밖」 → 예산 · 계획 생성.
대상: 다카니안 210 s1 R3 s141 · R4 s155 · R5 s204, 네블라 206 s2 R2 s55 · R3 s78 · R5 s179, 타클론 209 s3 R3 s94,
팅커로이드 209 s0 R1 s30 · R2 s59, 아이타 207 s2 R6 s184. agentmaco, commit 5dcd20ef, 23:07 → 23:12 (5분).
Result: lab/results/229d-power-chances-explain.md (꼬리 두 블록만; 열 블록은 전체 출력
`runs/lab-229d-power-chances-explain.txt`를 `lab/scratch_229d_sum.py`로 요약).

**Health: 깨끗.** 종료 0, failed · Error 줄 0, explain 블록 10/10. **재현 10/10**: 각 블록 고른 수 종류 · 점수와 최선 순증 수
종류 · 점수가 229c `miss clear_queue` 줄과 같음(229c 전체 출력 grep: s141 −24.137 / −4.857, s155 −3.750 / 0.250, s78 8.462 / 11.610,
s30 3.600 / 6.360, s184 1.000 / 1.933; 양수 다섯은 큐 note의 차와 일치). 모든 블록 비교 예산 4 소진(budget_stopped True · time_capped False; stop_reason 글자는 「deadline」),
완료 비교 4 / 계획 80–133.

## 결정별 (충전 판정 없음 — 재생 분석)

가치 = 비교된 계획의 검색 가치(같은 결정 안에서만 비교). 「순증 계획」 = 최선 순증 수가 첫 수인 계획.

| 블록 | 고른 수 (점수) | 최선 순증 수 (점수) | top? | audit selected (가치) | 순증 계획 (가치) | 분류 |
|---|---|---|---|---|---|---|
| 다카니안 R3 s141 | Pass (−24.14) | Build (−4.86) | False | root-18 = Pass (255.07) | target-mine@0,-4 (251.32) | 음수 · 계획 경로, 순증 계획 비교돼 짐 (−3.8) |
| 다카니안 R4 s155 | PowerAction (−3.75) | PowerAction 순증 (0.25) | False | root-93 (258.33) | fed-seed@-1,-2 (246.82) | 음수 · 계획 경로, 비교돼 짐 (−11.5) |
| 네블라 R3 s78 | EclipseResearchBoost (8.46) | Upgrade (11.61) | False | menu-tie Nevlas-knowledge-then-Economy; root-1 (166.36) | current-choice 첫 수 50 (159.21) | 음수 · 계획 경로, 비교돼 짐 (−7.1) |
| 팅커로이드 R1 s30 | PowerAction (3.60) | Upgrade (6.36) | False | menu-tie federation-plan-mines; root-29 = BGG-R1-1PI+1TS+2M (188.74) | 순증 수(idx 63) 첫 수 계획 없음 | 음수 · 계획 경로(R1 개막 계획), 순증 계획 비교 안 됨 |
| 아이타 R6 s184 | PowerAction (1.00) | 반란 무료 교역소 (1.93) | False | root-57 (103.07) | fed-seed@7,-1 (100.07) | 음수 · 계획 경로, 비교돼 짐 (−3.0) |
| 다카니안 R5 s204 | 연구 (5.33) | Upgrade (−15.01) | True | current-choice (90.0) | three-federations-separate-cores (87.0, 토론 1/1 재실행) | **비교돼서 짐** (−3.0) |
| 네블라 R2 s55 | 연구 (6.39) | Upgrade (−9.97) | True | menu-tie colony@-12,3 (154.76) | root-23 (153.57) | **비교돼서 짐** (−1.2) |
| 네블라 R5 s179 | 자유 행동 (2.57) | Build (−6.20) | True | menu-tie colony@-12,3 (184.51) | target-mine@5,0 (181.73) | **비교돼서 짐** (−2.8) |
| 타클론 R3 s94 | Upgrade (9.71) | Upgrade 순증 (−15.38, 14위) | True | current-choice (170.95) | PlanetaryInstitute@-4,-1 (152.83, 토론 1/1 재실행) | **비교돼서 짐** (−18.1) |
| 팅커로이드 R2 s59 | 연구 (11.06) | 부스터 거리 건설 (0.15) | True | Science@-7,1 (215.31) | target-mine@-5,-3 (182.33) | **비교돼서 짐** (−33.0) |

## Activation

explain 모드가 적힌 대로 작동: 열 블록 모두 rechosen = 229c 기록, chosen_is_top은 양수 5/5 True · 음수 5/5 False로
229c 부호와 맞음(음수 = 점수 1위가 아닌 수를 계획 검색이 고름). 도구: `scratch_229_power_chances.py explain`, 요약 `lab/scratch_229d_sum.py`.

## Reading (HANDOFF 1 order)

- **(가) 음수 5/5 False, 5/5 계획 경로** → 사전 등록 일반화 **「음수 차 = 선택 경로」** 성립: 후보 점수(preview)가 순증 수를 위에
  두지만 계획 검색 가치가 다른 계획을 고름(그중 menu-tie 둘: 네블라 s78 · 팅커로이드 s30). miss 줄 집계 오류 아님(①③ 배제).
  넷은 순증 계획이 비교돼 3.0–11.5 차로 짐, 팅커로이드 R1 s30은 R1 개막 계획(BGG-R1-1PI+1TS+2M)이 고름.
- **(나) 양수 다섯 모두 「비교돼서 짐」**(s55 −1.2 · s179 −2.8 · s59 −33.0 · s204 −3.0 · s94 −18.1) → 사전 분기 셋 이상 →
  다음 = 계획 가치 항 분해. 원인(건물 단가 등) 판정은 분해 전까지 보류(토론 1/1).
  **토론 1/1 정정 ①**: 처음 적은 「s204 · s94 검색 범위 밖」은 틀림 — 두 계획 모두 complete True인데 `scratch_229_power_chances.py:149`의
  300자 자르기가 value를 가렸음. 294e67b(plan 줄을 goal · first · complete · value로) 뒤 봇 턴 재실행: s204 three-federations-separate-cores
  87.0 < current-choice 90.0, s94 PlanetaryInstitute@-4,-1 152.83 < 170.95(둘 다 rechosen · 점수 229d와 같음).
- **토론 1/1 정정 ②**: 검색 중단은 시간이 아니라 **비교 예산 4 소진**(열 블록 모두 budget_stopped True · time_capped False,
  `tools/budget_teacher.py:159–163`; stop_reason 글자 「deadline」은 예산 중단에도 붙는 문구). 예산 교사는 결정적
  (`budget_teacher.py:1–15`)이라 같은 계획 재평가로 잡음 폭을 잴 수 없음 → 「s55 · s179는 잡음 안일 수 있음」 삭제, 작은 차는 민감도(예산 ·
  평가 지평을 바꿨을 때 선택이 뒤집히는지)로 봄.
- 비교돼 진 순증 계획 9/10(팅커로이드 R1 s30만 순증 수가 첫 수인 계획이 비교 목록에 없음) → 가치 항 분해 대상 아홉(차 큰 s59 33 · s94 18 먼저).
- 검수: 결과 페이지에 `## 검수` 절 없음.

코드 · 배포 변경 없음(요약 스크립트 `lab/scratch_229d_sum.py`만). lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) explain 모드에 계획 가치 항 분해 추가(봇 턴 코드 — 계획 평가 내부라 판단 필요): 비교된 계획마다 후속 수열 · 평가 지평 끝 상태
  자원 · 건물 · 점수 항 → lab command 비교돼 진 아홉 결정(예산 4 그대로, ≈10분). 순증 계획이 지는 항을 봄.
- (ㄴ) 민감도: 같은 아홉 결정을 기준 (예산 4, 지평 2)에 대해 (8, 2)와 (4, 1)로 따로 재선택해 선택이 뒤집히는지(같은 큐, ≈10분) —
  결정적 검색이라 잡음 대신 이것으로 작은 차(s55 · s204 · s179)를 가림. 토론 2/2 정정: 지평 3은 없음(`tools/budget_teacher.py:185–186`,
  horizon_incomes 1 · 2만), 예산 · 지평을 한 번에 바꾸면 원인을 못 가르니 하나씩.
- (ㄷ) 남은 막힘 116결정 사유(E936 (ㄴ)).
Bot recommendation: (ㄱ)+(ㄴ) 한 큐 → (ㄷ).
