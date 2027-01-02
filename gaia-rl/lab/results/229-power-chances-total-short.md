# 229-power-chances-total-short — 완료

229(E930 (ㄱ) ⏩, 코덱스 이상 없음 + 메모 1 반영): E901 건물 전력 총량 부족 11좌석(206 s2 네블라 · s3 란티다, 207 s2 아이타, 208 s2 엠바스 · s3 테란, 209 s0 팅커로이드 · s1 지오덴 · s2 모웨이드 · s3 타클론, 210 s1 다카니안 · s2 스페이스 자이언트)에 lab/scratch_229_power_chances.py R1–R6 재생. 전력 = 연방 편입 건물 전력(파워 토큰 아님). 좌석 결정마다(패스 포함) 연방 밖 건물 전력을 올리는 후보(preview 상태로 정확히 잰 순증 > 0)를 후보 없음 no_cand · 전부 막힘 all_blocked · 열림 open · 점수 누락 missing_only로 나누고, 열린 결정에서 고른 수의 순증 < 열린 최대 순증이면 open_chosen_less; 라운드 시작 연방 밖 전력, 전부 막힌 결정의 사유별 결정 수, 패스 줄. 건강: 좌석마다 agree/decisions(재선택 일치, E905는 11/11 중 하드쉬 할라만 31/32), len_mismatch 0, preview_error 0, 'failed' 줄 없음; 어긋난 좌석은 그 좌석 집계 참고만. E931 토론 1/1: 연방 결성(FormFederation)을 고른 결정은 목표 자체라 open_chosen_less에서 빼고 formed · formed_<분류>로 따로 셈; 막은 사유 · 놓친 결정은 좌석별 전부 출력. 판정(사전 등록, 11좌석 결정 합): open_chosen_less가 결성 뺀 결정(decisions − formed)의 20% 이상 → 「기회를 놓친 결정」이 주원인, 그 결정들을 종류별로 explain(봇 턴); all_blocked가 40% 이상 → 「교사 금지가 막음」, 사유 상위 둘을 E905 사유와 대조해 단독 완화 후보 고름; no_cand가 40% 이상 → 「기회 자체 없음」(자원 · 지도), 자원 흐름 쪽으로. 기준 근거: E906 적게 지은 8좌석 광산 기준 후보 없음 36% · 전부 막힘 57% · 열림 7% — 건설 · 업그레이드 전체로 넓히면 열림이 늘 것으로 보고 20%/40%/40%로 둠; 둘 이상 해당하면 비율 큰 쪽 먼저. 전체 출력 runs/lab-229-power-chances-total-short.txt, 결과 끝에 좌석 첫 줄 · 라운드 시작 전력 요약. 봇 시험(209 s3 타클론 R1만): agree 5/5, 전부 막힘 4 · 열림 1(R1 패스, 광석 7 · 돈 15, 열린 우주선 돈 테라포밍 순증 1). 새 판 없음, 좌석당 ≈3–10분, 예상 ≈1.5시간, 제한 3시간.

종료 코드 0

```
  pass R1 ore 3 credits 13 qic 2: all_blocked cands 2 open 0 blocked {'owner 2026-12-13: no 6-credit trading station (no neighbour within 2)': 2}
  pass R2 ore 7 credits 18 qic 1: all_blocked cands 10 open 0 blocked {'owner 2026-12-21: QIC range jumps only onto a federation-plan site (ra': 4, 'B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1): a': 3, 'owner 2026-12-13: no 6-credit trading station (no neighbour within 2)': 3}
  pass R3 ore 0 credits 4 qic 1: all_blocked cands 2 open 0 blocked {'owner 2026-12-21: QIC range jumps only onto a federation-plan site (ra': 2}
  pass R4 ore 4 credits 16 qic 1: all_blocked cands 4 open 0 blocked {'owner 2026-12-13: no 6-credit trading station (no neighbour within 2)': 4}
  pass R5 ore 10 credits 21 qic 2: open cands 15 open 1 blocked {'prune: pruning tables (E362)': 8, 'owner 2026-12-13: no 6-credit trading station (no neighbour within 2)': 5, 'fed_site: no second federation from there (E494)': 1}
  pass R6 ore 0 credits 9 qic 0: no_cand cands 0 open 0 blocked {}
== summary (229)
== lab-206-gate-quartet-a-one-game 2
206 s2 Nevlas {'decisions': 46, 'agree': 46, 'len_mismatch': 0, 'open': 16, 'all_blocked': 26, 'no_cand': 4, 'open_chosen_less': 7, 'formed': 1, 'formed_no_cand': 1}
  outside power at round start {1: 2, 2: 4, 3: 4, 4: 5, 5: 6, 6: 7}, at stop 4
== lab-206-gate-quartet-a-one-game 3
206 s3 Lantids {'decisions': 40, 'agree': 40, 'len_mismatch': 0, 'open': 24, 'all_blocked': 14, 'no_cand': 2, 'open_chosen_less': 13, 'formed': 2, 'formed_all_blocked': 2}
  outside power at round start {1: 2, 2: 4, 3: 4, 4: 4, 5: 5, 6: 9}, at stop 4
== lab-207-gate-quartet-b-one-game 2
207 s2 Itars {'decisions': 45, 'agree': 45, 'len_mismatch': 0, 'open': 9, 'all_blocked': 26, 'no_cand': 10, 'open_chosen_less': 1, 'formed': 1, 'formed_no_cand': 1}
  outside power at round start {1: 2, 2: 4, 3: 4, 4: 0, 5: 0, 6: 0}, at stop 3
== lab-208-gate-quartet-c-one-game 2
208 s2 Ambas {'decisions': 30, 'agree': 29, 'len_mismatch': 0, 'open': 14, 'all_blocked': 10, 'no_cand': 6, 'formed': 1, 'formed_all_blocked': 1, 'open_chosen_less': 3}
  outside power at round start {1: 2, 2: 5, 3: 7, 4: 8, 5: 2, 6: 2}, at stop 6
== lab-208-gate-quartet-c-one-game 3
208 s3 Terrans {'decisions': 57, 'agree': 57, 'len_mismatch': 0, 'open': 16, 'all_blocked': 35, 'no_cand': 6, 'open_chosen_less': 4, 'formed': 1, 'formed_all_blocked': 1}
  outside power at round start {1: 2, 2: 3, 3: 4, 4: 6, 5: 7, 6: 8}, at stop 7
== lab-209-gate-quartet-d-one-game 0
209 s0 Tinkeroids {'decisions': 46, 'agree': 46, 'len_mismatch': 0, 'open': 16, 'all_blocked': 25, 'open_chosen_less': 6, 'no_cand': 5, 'formed': 2, 'formed_all_blocked': 2}
  outside power at round start {1: 3, 2: 6, 3: 0, 4: 0, 5: 1, 6: 6}, at stop 0
== lab-209-gate-quartet-d-one-game 1
209 s1 Geodens {'decisions': 57, 'agree': 57, 'len_mismatch': 0, 'open': 21, 'all_blocked': 16, 'open_chosen_less': 5, 'no_cand': 20, 'formed': 2, 'formed_no_cand': 2}
  outside power at round start {1: 2, 2: 3, 3: 6, 4: 1, 5: 3, 6: 7}, at stop 5
== lab-209-gate-quartet-d-one-game 2
209 s2 Moweyds {'decisions': 39, 'agree': 39, 'len_mismatch': 0, 'open': 13, 'all_blocked': 21, 'open_chosen_less': 2, 'no_cand': 5, 'formed': 1, 'formed_all_blocked': 1}
  outside power at round start {1: 1, 2: 3, 3: 5, 4: 1, 5: 2, 6: 5}, at stop 5
== lab-209-gate-quartet-d-one-game 3
209 s3 Taklons {'decisions': 54, 'agree': 54, 'len_mismatch': 0, 'all_blocked': 25, 'open': 21, 'open_chosen_less': 9, 'no_cand': 8, 'formed': 2, 'formed_all_blocked': 2}
  outside power at round start {1: 2, 2: 2, 3: 3, 4: 5, 5: 6, 6: 1}, at stop 0
== lab-210-gate-quartet-e-one-game 1
210 s1 Darkanians {'decisions': 63, 'agree': 63, 'len_mismatch': 0, 'open': 22, 'open_chosen_less': 7, 'all_blocked': 26, 'no_cand': 15, 'formed': 2, 'formed_all_blocked': 1, 'formed_no_cand': 1}
  outside power at round start {1: 1, 2: 3, 3: 5, 4: 0, 5: 2, 6: 4}, at stop 2
== lab-210-gate-quartet-e-one-game 2
210 s2 SpaceGiants {'decisions': 55, 'agree': 55, 'len_mismatch': 0, 'open': 23, 'all_blocked': 26, 'open_chosen_less': 5, 'no_cand': 6, 'formed': 2, 'formed_no_cand': 2}
  outside power at round start {1: 1, 2: 5, 3: 6, 4: 2, 5: 4, 6: 5}, at stop 5
```

<sub>agentmaco · 커밋 e178be46 · 2027-01-02T16:20:52+09:00 → 2027-01-02T16:39:29+09:00</sub>
