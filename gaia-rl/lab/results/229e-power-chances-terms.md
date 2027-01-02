# 229e-power-chances-terms — 완료

229e(E938 (ㄱ)+(ㄴ) ⏩, 사용자 「해」, 토론 1/1 · 2/2 반영): scratch_229 explain(5237262: 비교 계획마다 가치 항 vp · research · materials · buildings · ships · rest(수입 · 순위 · 확장 · 가이아 · 타일) · 건물 종류 · 자원 · 자기 수열; env GAIA229_COMPARISONS · GAIA229_HORIZON) — 229d에서 순증 계획이 비교돼 진 아홉 결정(다카니안 210 s1 R3 s141 · R4 s155 · R5 s204, 네블라 206 s2 R2 s55 · R3 s78 · R5 s179, 타클론 209 s3 R3 s94, 팅커로이드 209 s0 R2 s59, 아이타 207 s2 R6 s184; 팅커로이드 R1 s30은 비교 목록에 순증 계획이 없어 뺌). 조건 셋, 하나씩만 바꿈(토론 2/2): base = 실제 판 설정 (비교 4, 지평 1) — 다섯 manifest 모두 horizon_incomes 1(audit의 horizon_incomes 2는 preparation.py:600 고정 글자라 무시; 봇 시험 s59 base 계획 end_round 3 = R2+1로 확인), cmp8 = (8, 1), hor2 = (4, 2). 건강: 15실행 종료 0, 각 실행 첫 줄 settings가 조건과 같음(다르면 그 조건 판정 안 함 — env 덮어쓰기는 봇 턴 권한상 못 시험), base 블록의 rechosen 종류 · 점수와 계획 가치가 229d와 같음(재현), terms error 0. 판정(탐색용, 사전 등록): (가) 가치 항 — base 아홉 결정마다 고른 계획 − 순증 계획 항별 차, 가장 큰 차를 낸 항을 셈; 한 항이 5/9 이상이면 다음 = 그 항 안을 나눔(rest면 수입 · 확장 · 순위 중 무엇), 아니면 결정 종류별로 나눠 봄. 건물 단가 탓 판정은 이 표 전에는 안 함. (나) 민감도 — 조건별로 rechosen이 base와 다른 결정 수와 그중 순증 수로 바뀐 수; cmp8은 결정마다 audit completed_comparisons · budget_stopped · time_capped · expired_before_search를 확인해 실제 비교가 base(4)보다 늘어난 결정만 예산 효과 판정, 안 늘어난 결정(시간 제한 등)은 「예산 효과 미판정」(토론 1/1, budget_teacher.py:159–165). cmp8에서 순증으로 바뀐 결정은 (i) 새 계획(base에 없던 goal)이 이겼는지 (ii) base에 있던 계획의 가치가 바뀌었는지를 plan 줄로 나눔 — 아홉 결정 모두 base에서 순증 계획이 이미 비교됐으므로 전환이 「base가 순증 계획을 못 봄」을 뜻하지 않음(토론 1/1). 판독된 결정 중 순증으로 바뀜 3 이상이면 「예산 민감」 후보(원인 (i) · (ii) 병기), hor2에서 3/9 이상이면 「지평 1이 건물 수입을 못 봄」 후보; 둘 다 2 이하이고 cmp8 미판정이 없을 때만 「평가 자체가 순증 건물을 낮게 봄」 쪽, 미판정이 있으면 그 결정 수를 적고 결론 보류. 시간: 229d 다섯 좌석 5분 → base ≈5분, cmp8 · hor2는 비교 · 롤아웃이 길어 각 ≈8–10분, 합 ≈25분, 제한 1.5시간. 전체 출력 runs/lab-229e-power-chances-terms.txt, 결과 끝엔 요약 줄만.

종료 코드 0

```
  audit expired_before_search = False
== hor2 lab-206-gate-quartet-a-one-game 2 5 explain 55,78,179
settings comparisons 4 horizon 2
explain R2 step 55 cls all_blocked recorded ResearchAdvance rechosen ResearchAdvance idx 21
  audit completed_comparisons = 4
  audit budget_stopped = True
  audit time_capped = False
  audit expired_before_search = False
explain R3 step 78 cls all_blocked recorded EclipseResearchBoost rechosen EclipseResearchBoost idx 1
  audit completed_comparisons = 4
  audit budget_stopped = True
  audit time_capped = False
  audit expired_before_search = False
explain R5 step 179 cls all_blocked recorded FreeAction rechosen FreeAction idx 19
  audit completed_comparisons = 4
  audit budget_stopped = True
  audit time_capped = False
  audit expired_before_search = False
    terms error KeyError('end_player')
== hor2 lab-209-gate-quartet-d-one-game 3 3 explain 94
settings comparisons 4 horizon 2
explain R3 step 94 cls all_blocked recorded Upgrade rechosen Upgrade idx 46
  audit completed_comparisons = 4
  audit budget_stopped = True
  audit time_capped = False
  audit expired_before_search = False
== hor2 lab-209-gate-quartet-d-one-game 0 2 explain 59
settings comparisons 4 horizon 2
explain R2 step 59 cls all_blocked recorded ResearchAdvance rechosen ResearchAdvance idx 26
  audit completed_comparisons = 4
  audit budget_stopped = True
  audit time_capped = False
  audit expired_before_search = False
== hor2 lab-207-gate-quartet-b-one-game 2 6 explain 184
settings comparisons 4 horizon 2
explain R6 step 184 cls all_blocked recorded ResearchAdvance rechosen PowerAction idx 57
  audit completed_comparisons = 4
  audit budget_stopped = True
  audit time_capped = False
  audit expired_before_search = False
```

<sub>agentmaco · 커밋 fd4161c3 · 2027-01-03T00:02:52+09:00 → 2027-01-03T00:21:51+09:00</sub>
