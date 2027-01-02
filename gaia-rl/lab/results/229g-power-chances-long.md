# 229g-power-chances-long — 완료

229g(E943 ⏩, 토론 2/2 · 사용자 「해」): 93b9ad7 이후 코드(booster 최댓값 · charge 잎 standings · booster_pass · vp 빼기 반영)로 scratch_229 explain. 조건: base = 229f와 같은 아홉 결정(비교 4, 지평 1, 자기 3수) 재실행; long = 자기 12수 + 지평 2를 base보다 수입 경계를 더 넘을 수 있는 여섯(s155 · s55 · s78 · s179 · s94 · s59; s204는 R6 수입 뒤 수입 없음 · s141은 base에서 round4 상한 · s184는 게임 끝이라 제외). 12 = 229f own6의 두 배, own6에서 s55 · s78 · s94 · s179가 6수로도 같은 라운드에서 멈췄으므로 한 라운드를 끝낼 만큼. 건강: 종료 0, settings 줄 = 조건(own_limit 3/12, horizon 1/2), 모든 완주 계획 stop 줄 · |sum_check| < 1e-6(어기면 그 결정 판정 안 함). 판정(탐색용, 사전 등록): (가') base에서 결정마다 고른 계획 − 순증 계획(첫 수 gain 1) leaf_split 항별 차의 |최대| 항을 셈(booster와 inline은 따로); 한 항 5/9 이상이면 다음 = 그 항 단가 점검, 아니면 R1–R3 charge / R4–R6 guide로 나눔; 229f와 최대 항이 바뀐 결정을 적음. (나) long 대 base: 같은 goal 계획이 양쪽 다 완주한 경우끼리; 분모 = 순증 계획이 base보다 수입 경계를 하나 이상 더 넘은 결정(최대 6); 분모 3 미만이면 판정 안 함; 분모 중 rechosen이 순증 수로 바뀐 결정이 과반이면 「자기 3수 · 지평 1 롤아웃이 순증 건물 수입을 못 봄」 후보, 아니면 「롤아웃 길이 탓 아님」. 시간: base ≈5분, long 12수 롤아웃 ≈15–20분, 합 ≈25분, 제한 1시간. 전체 출력 runs/lab-229g-power-chances-long.txt, 결과 끝엔 요약 줄만.

종료 코드 0

```
  plan goal colony@-12,3 family colony first 50 complete True value 158.08730158730157
    stop round4 start_round 3 end_round 4 incomes_crossed 1
    sum_check 0.00e+00
  plan goal root-1 family root first 1 complete True value 155.86507936507937
    stop round4 start_round 3 end_round 4 incomes_crossed 1
    sum_check 0.00e+00
  plan goal Nevlas-knowledge-then-Economy family ordered first 50 complete True value 158.08730158730157
    stop round4 start_round 3 end_round 4 incomes_crossed 1
    sum_check 0.00e+00
explain R5 step 179 cls all_blocked recorded FreeAction rechosen FreeAction idx 19
  plan goal current-choice family current first 19 complete True value 51.8
    stop own_limit start_round 5 end_round 6 incomes_crossed 1
    sum_check 0.00e+00
== long lab-209-gate-quartet-d-one-game 3 3 explain 94
settings comparisons 4 horizon 2 own_limit 12
explain R3 step 94 cls all_blocked recorded Upgrade rechosen Upgrade idx 46
  plan goal current-choice family current first 46 complete True value 166.06666666666666
    stop round4 start_round 3 end_round 4 incomes_crossed 1
    sum_check 0.00e+00
  plan goal track-plan-Science-3 family ordered first 46 complete True value 175.44166666666663
    stop round4 start_round 3 end_round 4 incomes_crossed 1
    sum_check 0.00e+00
  plan goal root-61 family root first 61 complete True value 175.44166666666663
    stop round4 start_round 3 end_round 4 incomes_crossed 1
    sum_check 0.00e+00
  plan goal PlanetaryInstitute@-4,-1 family upgrade first 40 complete True value 145.98611111111111
    stop round4 start_round 3 end_round 4 incomes_crossed 1
    sum_check 0.00e+00
== long lab-209-gate-quartet-d-one-game 0 2 explain 59
settings comparisons 4 horizon 2 own_limit 12
explain R2 step 59 cls all_blocked recorded ResearchAdvance rechosen ResearchAdvance idx 26
  plan goal current-choice family current first 26 complete True value 182.0611111111111
    stop round4 start_round 2 end_round 4 incomes_crossed 2
    sum_check 0.00e+00
  plan goal target-mine@-5,-3 family root first 28 complete True value 178.56944444444443
    stop round4 start_round 2 end_round 4 incomes_crossed 2
    sum_check 0.00e+00
  plan goal root-24 family root first 24 complete True value 178.7861111111111
    stop round4 start_round 2 end_round 4 incomes_crossed 2
    sum_check 0.00e+00
```

<sub>agentmaco · 커밋 ee8865e8 · 2027-01-03T01:53:26+09:00 → 2027-01-03T02:09:14+09:00</sub>
