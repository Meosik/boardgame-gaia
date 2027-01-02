# 229f-power-chances-own6 — 완료

229f(E941 ⏩, 토론 1/1 · 코덱스 메모 반영): scratch_229 explain(439d666 · cc29c01 · 9bc79ef: 계획별 stop 사유(game_end · round4 · own_limit · horizon) · start/end_round · incomes_crossed, leaf_split = 실제 잎(charge_value / guide_potential)의 하위 함수 계측 분해 vp · standings · research · materials · income · booster · booster_pass · buildings · ships · expansion · gaia · research_options · fed_progress · leech · tiles · inline · leaf_adj, sum_check; env GAIA229_OWN_LIMIT) — 229e와 같은 아홉 결정. 조건: base = 실제 판(비교 4, 지평 1, 자기 3수), own6 = 자기 6수(R1–R3은 charge_r3의 4라운드 상한 그대로; 6 = 3의 두 배, 한 라운드를 넘어 다음 수입을 볼 만큼), hor2 = 지평 2를 R4–R5 셋(s155 · s179 · s204)만(E941: R1–R3은 지평을 안 보고 R6은 게임 끝). 건강: 종료 0, settings 줄 = 조건(own_limit 3/6, horizon 1/2), base 계획 값 = 229e base, 모든 완주 계획 stop 줄 · |sum_check| < 1e-6(어기면 그 결정 판정 안 함). 판정(탐색용, 사전 등록): (가') 229e (가)는 value.potential 식으로 분해해 실제 잎(charge_value · guide_potential)과 달랐으므로 무효 — base에서 결정마다 고른 계획 − 순증 계획(첫 수 gain 1) leaf_split 항별 차, |차| 최대 항을 셈; 한 항 5/9 이상이면 다음 = 그 항 단가 점검, 아니면 결정 종류(R1–R3 charge / R4–R6 guide)별로 나눔. (나) own6 · hor2: 양쪽 조건에서 같은 goal 계획이 둘 다 완주한 경우끼리만 비교; 분모 = 순증 계획이 base보다 수입 경계를 하나 이상 더 넘은 결정(비순증 계획만 길어진 결정은 빼고, decisions 수는 안 씀 — 코덱스 메모); 분모 3 미만이면 판정 안 함; 분모 중 rechosen이 순증 수로 바뀐 결정이 과반이면 「3수 제한(또는 지평 1)이 순증 건물 수입을 못 봄」 후보, 아니면 「롤아웃 길이 탓 아님」. 시간: base ≈5분, own6 롤아웃 길어 ≈10–12분, hor2 셋 ≈3분, 합 ≈20분, 제한 1시간. 전체 출력 runs/lab-229f-power-chances-own6.txt, 결과 끝엔 요약 줄만.

종료 코드 0

```
settings comparisons 4 horizon 2 own_limit 3
explain R4 step 155 cls all_blocked recorded PowerAction rechosen PowerAction idx 93
  plan goal current-choice family current first 68 complete True value 253.35555555555553
    stop own_limit start_round 4 end_round 5 incomes_crossed 1
    sum_check 0.00e+00
  plan goal target-mine@1,0 family root first 81 complete True value 241.07777777777773
    stop own_limit start_round 4 end_round 5 incomes_crossed 1
    sum_check 0.00e+00
  plan goal root-93 family root first 93 complete True value 258.3333333333333
    stop own_limit start_round 4 end_round 5 incomes_crossed 1
    sum_check 0.00e+00
  plan goal fed-seed@-1,-2 family root first 69 complete True value 246.8222222222222
    stop own_limit start_round 4 end_round 5 incomes_crossed 1
    sum_check 0.00e+00
explain R5 step 204 cls all_blocked recorded ResearchAdvance rechosen ResearchAdvance idx 46
  plan goal current-choice family current first 46 complete True value 100.33333333333334
    stop own_limit start_round 5 end_round 6 incomes_crossed 1
    sum_check 0.00e+00
  plan goal three-federations-separate-cores family federations first 74 complete True value 97.66666666666666
    stop own_limit start_round 5 end_round 6 incomes_crossed 1
    sum_check 0.00e+00
  plan goal root-48 family root first 48 complete True value 97.0
    stop own_limit start_round 5 end_round 6 incomes_crossed 1
    sum_check 0.00e+00
  plan goal tile-action-85-then-colony@-12,3 family colony first 85 complete True value 97.33333333333334
    stop own_limit start_round 5 end_round 6 incomes_crossed 1
    sum_check 0.00e+00
== hor2 lab-206-gate-quartet-a-one-game 2 5 explain 179
settings comparisons 4 horizon 2 own_limit 3
explain R5 step 179 cls all_blocked recorded FreeAction rechosen FreeAction idx 19
  plan goal current-choice family current first 19 complete True value 184.51111111111112
    stop own_limit start_round 5 end_round 5 incomes_crossed 0
    sum_check 0.00e+00
  plan goal target-mine@5,0 family root first 1 complete True value 181.73333333333332
    stop own_limit start_round 5 end_round 5 incomes_crossed 0
    sum_check 0.00e+00
  plan goal qic-ore family root first 21 complete False value None
  plan goal colony@-12,3 family colony first 19 complete True value 184.51111111111112
    stop own_limit start_round 5 end_round 5 incomes_crossed 0
    sum_check 0.00e+00
```

<sub>agentmaco · 커밋 6c0af3c2 · 2027-01-03T00:41:57+09:00 → 2027-01-03T00:58:11+09:00</sub>
