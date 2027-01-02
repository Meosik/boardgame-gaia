# 229d-power-chances-explain — 완료

229d(E936 (ㄱ) ⏩, 사용자 「ㄱㄱ」, 토론 1/1 · 2/2 반영): scratch_229 explain 모드(9a39b41 · 4ff3877) — 229c ① miss 여섯 결정에서 그 결정만 큐를 지운 교사 메모리 복사로 다시 choose, 후보 점수 순위 상위 8 + 고른 수 · 최선 열린 순증 수(순위 · 점수 · 막힘 · 사유), 비교 계획(목표 · 첫 수 · 가치), 검색 예산 · 중단 사유, explain_check chosen_is_top. 대상: 다카니안 210 s1 R5 step 204(연구 vs Upgrade, 차 20.3) · R3 step 141(패스 −24.1 vs Build −4.9, 음수 최소) · 네블라 206 s2 R2 step 55(연구 vs Upgrade, 16.4) · R5 step 179(자유 행동 vs Build, 8.8, 자유 행동 최대) · 타클론 209 s3 R3 step 94(Upgrade vs 순증 Upgrade, 25.1) · 팅커로이드 209 s0 R2 step 59(연구 vs 부스터 거리 건설, 10.9). 토론 1/1 추가: 음수 차 5건 전부(다카니안 R3 s141 · R4 s155, 네블라 R3 s78, 팅커로이드 R1 s30, 아이타 207 s2 R6 s184) — 좌석 다섯, 블록 열. chosen_is_top은 동점 최고점을 True로(val 비교, 토론 1/1). 건강: 다섯 좌석 종료 0, explain 블록 열, 각 블록의 rechosen 종류 · 점수와 최선 순증 수 종류 · 점수가 229c miss 줄과 같음(재현; 다르면 그 블록은 판정 안 함). 판정(탐색용, 사전 등록): (가) 음수 5블록 각각 chosen_is_top과 audit selected(고른 계획 · menu-tie 등)로 선택 사유를 적음 — 일반화는 다섯 블록을 다 본 수로만(예: 5/5 False · 계획 경로면 「음수 차 = 선택 경로」), 하나라도 True면 그 블록은 miss 줄 집계 쪽 확인. (나) 양수 다섯(s204 · s55 · s179 · s94 · s59): 순증 수가 첫 수인 계획이 비교됐고 고른 계획보다 가치가 낮으면 「비교돼서 짐」, 비교되지 않았으면 「검색 범위 밖」. 셋 이상이 「비교돼서 짐」이면 다음 분석 = 그 계획 가치 항 분해(후속 수 · 평가 지평 · 잡음 포함, 건물 단가 탓이라는 원인 판정은 분해 전까지 보류; 토론 1/1), 셋 이상 「검색 범위 밖」이면 예산 · 계획 생성. 봇 시험(209 s0 R2 step 59): 종료 0, rechosen 연구 11.056 · 최선 순증 부스터 거리 건설 0.155 = 229c, chosen_is_top True, 순증 계획 target-mine@-5,-3 가치 182.3 < 고른 Science@-7,1 215.3(비교됨, 예산 4/4 · 중단 deadline). 봇 시험 2(209 s0 R1 step 30, 음수): rechosen 파워 행동 3.6 · 순증 Upgrade 6.36, chosen_is_top False(1위 연구 11.6), selected = menu-tie federation-plan-mines. 시간: 229(재선택만) 11좌석 R6 19분 → 좌석당 ≈1.7분, 다섯 좌석 ≈12분, 제한 1시간. 전체 출력 runs/lab-229d-power-chances-explain.txt, 결과 끝에 explain 블록만.

종료 코드 0

```
  audit selected = Science@-7,1
  audit planned_comparisons = 92
  audit stop_reason = deadline; partially evaluated route remains unknown
  audit completed_comparisons = 4
  plan {'goal': 'current-choice', 'goal_spec': {'name': 'current-choice', 'family': 'current', 'coord': None, 'target': None, 'level': 0, 'tile': None, 'first': 26, 'payoff': None, 'steps': [], 'sources': []}, 'family': 'current', 'first': 26, 'complete': True
  plan {'goal': 'target-mine@-5,-3', 'goal_spec': {'name': 'target-mine@-5,-3', 'family': 'root', 'coord': None, 'target': None, 'level': 0, 'tile': None, 'first': 28, 'payoff': None, 'steps': [], 'sources': []}, 'family': 'root', 'first': 28, 'complete': True
  plan {'goal': 'root-24', 'goal_spec': {'name': 'root-24', 'family': 'root', 'coord': None, 'target': None, 'level': 0, 'tile': None, 'first': 24, 'payoff': None, 'steps': [], 'sources': []}, 'family': 'root', 'first': 24, 'complete': True, 'value': 190.78015
  plan {'goal': 'Science@-7,1', 'goal_spec': {'name': 'Science@-7,1', 'family': 'upgrade', 'coord': '-7,1', 'target': 'Science', 'level': 0, 'tile': None, 'first': None, 'payoff': None, 'steps': [], 'sources': []}, 'family': 'upgrade', 'first': 26, 'complete':
  rank 1 idx 26 type ResearchAdvance val 11.056 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms; Tinkeroids r
  rank 2 idx 24 type ResearchAdvance val 5.833 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 3 idx 31 type TinkeroidsUseTile val 5.833 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 4 idx 28 type RoundBoosterRangeBuild val 0.155 gain 1 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 5 idx 0 type FreeAction val -0.250 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 6 idx 29 type RoundBoosterRangeBuild val -2.845 gain 1 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 7 idx 25 type ResearchAdvance val -6.667 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 8 idx 1 type FreeAction val -1000000000000.000 gain 0 blocked no reason ['conservation blocked: prune: pruning tables (E362)']
  chosen idx 26 score [11.055555555555543, 'native faction preview: paid state delta + explicit soft opportunity terms; Tinkeroids research on its tracks (track_set)']
  best_gain idx 28 score [0.15476190476192642, 'native faction preview: paid state delta + explicit soft opportunity terms']
explain_check chosen_is_top True
== lab-207-gate-quartet-b-one-game 2 6 explain 184
explain R6 step 184 cls all_blocked recorded ResearchAdvance rechosen PowerAction idx 57
  audit selected = root-57
  audit planned_comparisons = 133
  audit stop_reason = deadline; partially evaluated route remains unknown
  audit completed_comparisons = 4
  plan {'goal': 'current-choice', 'goal_spec': {'name': 'current-choice', 'family': 'current', 'coord': None, 'target': None, 'level': 0, 'tile': None, 'first': 68, 'payoff': None, 'steps': [], 'sources': []}, 'family': 'current', 'first': 68, 'complete': True
  plan {'goal': 'fed-seed@7,-1', 'goal_spec': {'name': 'fed-seed@7,-1', 'family': 'root', 'coord': None, 'target': None, 'level': 0, 'tile': None, 'first': 64, 'payoff': None, 'steps': [], 'sources': []}, 'family': 'root', 'first': 64, 'complete': True, 'value
  plan {'goal': 'root-57', 'goal_spec': {'name': 'root-57', 'family': 'root', 'coord': None, 'target': None, 'level': 0, 'tile': None, 'first': 57, 'payoff': None, 'steps': [], 'sources': []}, 'family': 'root', 'first': 57, 'complete': True, 'value': 103.06666
  plan {'goal': 'colony@-12,3', 'goal_spec': {'name': 'colony@-12,3', 'family': 'colony', 'coord': '-12,3', 'target': None, 'level': 0, 'tile': None, 'first': None, 'payoff': None, 'steps': [], 'sources': []}, 'family': 'colony', 'first': 68, 'complete': True,
  rank 1 idx 68 type ResearchAdvance val 2.667 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 2 idx 64 type RebellionFreeTradingStation val 1.933 gain 1 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 3 idx 114 type Upgrade val 1.600 gain 1 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 4 idx 57 type PowerAction val 1.000 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 5 idx 72 type TechTileSpecialAction val 0.333 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 6 idx 40 type FreeAction val -0.250 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 7 idx 41 type FreeAction val -0.500 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  rank 8 idx 58 type PowerAction val -0.667 gain 0 blocked no reason ['native faction preview: paid state delta + explicit soft opportunity terms']
  chosen idx 57 score [1.0000000000000142, 'native faction preview: paid state delta + explicit soft opportunity terms']
  best_gain idx 64 score [1.9333333333333513, 'native faction preview: paid state delta + explicit soft opportunity terms']
explain_check chosen_is_top False
```

<sub>agentmaco · 커밋 5dcd20ef · 2027-01-02T23:07:28+09:00 → 2027-01-02T23:12:39+09:00</sub>
