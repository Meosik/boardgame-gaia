# Cycle 229f — base vs own6 · hor2 — 비교돼 진 아홉 결정의 실제 잎 분해와 롤아웃 길이, 재생만

A = base(실제 판 설정: 비교 4, 지평 1, 자기 3수). B = own6(자기 6수, env GAIA229_OWN_LIMIT=6) 아홉 결정 + hor2(지평 2)
R4–R5 셋(s155 · s179 · s204). 도구 scratch_229 explain(439d666 · cc29c01 · 9bc79ef: 계획별 stop 사유 · incomes_crossed,
leaf_split = 실제 잎 charge_value / guide_potential 하위 함수 계측 분해, sum_check). 큐 E942(E941 ⏩, 토론 1/1).
Pre-registered verdict (탐색용): (가') base에서 고른 계획 − 순증 계획(첫 수 gain 1) leaf_split 항별 차의 |최대| 항,
한 항 5/9 이상이면 그 항 단가 점검, 아니면 R1–R3 charge / R4–R6 guide로 나눔. (나) 같은 goal 양쪽 완주끼리, 분모 = 순증
계획이 수입 경계를 base보다 더 넘은 결정, 분모 3 미만 판정 안 함, 과반이 순증으로 바뀌면 「롤아웃 길이 탓」 후보.
결정: 다카니안 210 s141 · s155 · s204, 네블라 206 s55 · s78 · s179, 타클론 209 s94, 팅커로이드 209 s59, 아이타 207 s184.
agentmaco, commit 6c0af3c2(토론 고침 93b9ad7 이전 코드), 2027-01-03 00:41 → 00:58(16분). Result: lab/results/229f-power-chances-own6.md,
전체 출력 runs/lab-229f-power-chances-own6.txt, 집계 `gaia-rl/lab/scratch_229f_review.py`.

**Health: 깨끗.** 종료 0, 조건 21블록(base 9 · own6 9 · hor2 3), settings 줄 = 조건, 완주 계획 모두 stop 줄,
|sum_check| 최대 2.8e-14(< 1e-6). 미완료 계획 1(hor2 s179 qic-ore, 비교에서 뺌).
E942 보정: 옛 코드라 charge 잎의 standings · booster_pass 빼기는 leaf_adj가 들고 있음 → 세 항을 adj 하나로 합침(모든 비교 쌍에서
고른 · 순증 계획 adj 같음, 차 0), booster는 inline과 합침(booster_inline).

## (가') 고른 계획 − 순증 계획, 최대 차 항 (판정)

| 결정 | 잎 | 고른 수 | 순증 수 | 값 차 | 최대 차 항 | 그다음 |
|---|---|---|---|---:|---|---|
| R3 s141 다카니안 | charge | Pass | Build 광산 | +3.8 | materials +12.7 | vp −4.0 · buildings −3.8 |
| R4 s155 다카니안 | guide | PowerAction | PowerAction(fed-seed) | +11.5 | research +8.9 | vp +6.0 · expansion +3.3 |
| R5 s204 다카니안 | guide | ResearchAdvance | Upgrade | +3.0 | booster_inline +4.0 | fed_progress −1.0 |
| R2 s55 네블라 | charge | ResearchAdvance | Upgrade | +1.2 | research −11.4 | materials +10.3 |
| R3 s78 네블라 | charge | EclipseResearchBoost | Upgrade | +7.2 | research_options +4.3 | materials +2.9 |
| R5 s179 네블라 | guide | FreeAction | Build 광산 | +2.8 | materials +8.8 | vp −5.0 · ships +4.4 |
| R3 s94 타클론 | charge | Upgrade | Upgrade(PI) | +18.1 | research +22.9 | materials −20.3 · tiles +11.4 |
| R2 s59 팅커로이드 | charge | ResearchAdvance | 부스터 광산 | +33.0 | ships +14.9 | research +11.4 |
| R6 s184 아이타 | guide | PowerAction | 반란 교역소 | +3.0 | booster_inline +4.0 | fed_progress −1.0 |

최대 항 집계: research 3/9 · materials 2/9 · booster_inline 2/9 · research_options 1 · ships 1 → **5/9 넘는 항 없음**.
종류별: charge(5) research 2 · materials · research_options · ships 각 1; guide(4) booster_inline 2 · research 1 · materials 1
→ 어느 쪽도 한 항 과반 아님.

## (나) 롤아웃 길이

- own6: 같은 goal 양쪽 완주 비교에서 순증 계획이 수입 경계를 더 넘은 결정 **1**(s59: 1 → 2, 고른 수 그대로) → 분모 1 < 3, **판정 안 함**.
  나머지 여덟은 incomes_crossed 불변, own6 종료 사유별(토론 2/2 정정): horizon s155 · s204 / round4 s141(s59도 round4, 수입 2) /
  own_limit(6수로도 같은 라운드) s55 · s78 · s94 · s179 / game_end s184.
- hor2: 분모 **0** → 판정 안 함. 세 결정 모두 stop own_limit(자기 3수)로 둘째 수입 전에 멈춤.
- 아홉 결정 모두 own6 · hor2에서 고른 수 변화 없음.

## Reading (HANDOFF 1 order)

- (가') ① 표본 9라 탐색 판정뿐. ② 발동: leaf_split이 실제 잎을 나눴고 sum_check 0 → 측정 자체는 맞음.
  ③ 결론: **한 항 단가가 순증 건물을 일관되게 낮추지 않는다** — 차를 만드는 항이 결정마다 다름. 다만 두 묶음은 보임:
  (a) 광산 대신 패스 · 무료 행동을 고른 s141 · s179(와 s55 둘째 항)는 materials(안 쓴 자원 값)가 +8.8–12.7로 광산의 vp + buildings
  (−7.8 · −8.3)보다 큼 → 「안 쓴 자원 단가 > 광산 가치」는 229e materials 관찰과 같은 방향, 3/9.
  (b) research가 고른 계획 쪽으로 +8.9–22.9인 결정은 s94 · s155(최대 항) · s59(둘째, 최대는 ships +14.9)인데 고른 수는
  Upgrade · PowerAction · ResearchAdvance로 제각각 — 항이 양수라는 것만으로 선택 원인이라 할 수 없음(토론 1/1 정정, 처음 「연구 전진을 고른 셋」).
  한 항 고치기 A/B 근거 없음.
  ④ booster_inline 2/9(s204 · s184, 둘 다 +4 대 fed_progress −1, 값 차 3): 옛 코드가 booster를 후보 합으로 셌으므로(93b9ad7에서
  최댓값으로 고침) 이 두 결정의 차는 고친 코드에서 달라질 수 있음 → E942 조건대로 base 재실행 대상(guide 쪽 판정이 이 항에 걸림).
- (나) ③ 설계 한계: own6에서 s155 · s204는 지평 1, s141 · s59는 round4, s184는 게임 끝, s55 · s78 · s94 · s179는 6수 자체가 모자라 멈춤;
  hor2는 셋 모두 자기 3수에서 멈춤. 「롤아웃 길이 탓」은 자기 수를 더 늘리고(s155는 지평도) 시험해야 함. R1–R3은 charge_r3 4라운드 상한이라
  R3 결정은 R4 수입 1개까지(s78 · s94는 base 0이라 늘 여지 있음), R2 결정은 2개까지.
- 검수 절 없음(결과 페이지에 `## 검수` 없음).

코드 · 배포 변경 없음(집계 스크립트 scratch_229f_review.py만 추가). lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) 229g command ≈25분: 93b9ad7 코드로 base 아홉 결정 재실행(booster 최댓값 · charge 빼기 반영, (가') 재집계) + long = 자기 12수 +
  지평 2를 base보다 수입을 더 넘을 수 있는 여섯(s155 · s179 · s55 · s78 · s94 · s59). 토론 1/1 정정: s204는 R5→R6 수입 뒤 수입이 없어 이미 최대(1),
  s141은 base에서 round4 상한, s184는 게임 끝 → 제외. 토론 2/2 정정: s59는 base 1 · own6 2라 base 대비 늘 여지 있음 → 포함(분모 최대 6). own6에서 s55 · s78 · s94 · s179는 stop own_limit으로 같은 라운드에 머물렀으므로
  12수(6의 두 배, 한 라운드를 끝낼 만큼)로 올림. 판정 = (가') 같은 규칙, (나) 분모 = 순증 계획이 수입 경계를 더 넘은 결정, 3 미만이면 판정 안 함.
- (ㄴ) materials 묶음(s141 · s179 · s55) 봇 턴 분석: 안 쓴 광석 · 돈 단가(materials 하위 값)와 광산 vp · buildings를 같은 단위로 나란히 — 단가 점검 후보.
- (ㄷ) 이전 대기 E940 (ㄷ) 막힘 116결정.
Bot recommendation: (ㄱ) → 결과 보고 (ㄴ).
