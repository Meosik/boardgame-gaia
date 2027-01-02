# 229b-power-chances-conds — 완료

229b(E932 (ㄱ) ⏩, 코덱스 이상 없음, 토론 1/1 반영): 229와 같은 11좌석 R1–R6에 lab/scratch_229_power_chances.py conds 모드(91528f9) — 전부 막힌 결정마다 교사 메모리를 복사해 ① clear_queue(좌석 라운드 큐 지움) ② prune_off(가지치기 표 E362 끔, tp.prune_indices 빈 집합) ③ both 세 조건으로 다시 choose, 같은 순증 후보로 다시 분류. 조건별 n · opened · chose_gain(순증 > 0 수를 고름) · len_mismatch · error, 연방 결성 결정 뺀 _nf, 남은 사유 left · 연 결정에서 고른 수 pick. 건강: 좌석 첫 줄이 229와 같음(all_blocked 합 250, 결성 뺀 240), 조건별 n 합 = 250, error · len_mismatch 0; 어긋난 좌석(엠바스208 29/30)은 참고만. 판정(사전 등록, 탐색용 기준 — 같은 범위 대조군 없음, 토론 1/1): 한 조건(① 또는 ②)이 opened ≥ 63/250(25%)이고 그중 chose_gain ≥ opened의 절반 → 그 층 단독 완화 A/B 후보; 결성 뺀 기준 opened_nf ≥ 60/240 · chose_gain_nf ≥ 절반도 같이 보고, 두 기준이 갈리면 결성 뺀 쪽으로. 둘 다 넘으면 opened 큰 쪽 먼저. ①②는 못 넘고 ③만 넘으면 묶음(220c와 같은 모양) → ③ left가 아니라 ①②의 left 상위 사유로 어느 층 밑 금지인지 좁힘. ③도 못 넘으면 두 층 밑 금지(left 상위)가 막음 → 그 사유로 다음 분석. 25% 근거: 220c 큐 단독 6%(2/33)의 네 배. 전체 출력 runs/lab-229b-power-chances-conds.txt, 결과 끝에 좌석 첫 줄 · conds 줄만. 봇 시험(209 s3 타클론 R1, 막힌 4결정): 세 조건 n 4 · error 0 · opened 0(① 남은 사유 사용자 금지 셋 + 가지치기, ② round_queue 3 · 사용자 금지 1). 새 판 없음, 229가 19분 → 재선택 3배 더해 ≈1시간, 제한 3시간.

종료 코드 0

```
206 s3 Lantids {'decisions': 40, 'agree': 40, 'len_mismatch': 0, 'open': 24, 'all_blocked': 14, 'no_cand': 2, 'open_chosen_less': 13, 'formed': 2, 'formed_all_blocked': 2}
  conds clear_queue {'n': 14, 'opened': 10, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 12, 'opened_nf': 8, 'chose_gain_nf': 2, 'len_mismatch_nf': 0}
  conds prune_off {'n': 14, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 12, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds both {'n': 14, 'opened': 10, 'chose_gain': 2, 'len_mismatch': 0, 'n_nf': 12, 'opened_nf': 8, 'chose_gain_nf': 1, 'len_mismatch_nf': 0}
207 s2 Itars {'decisions': 45, 'agree': 45, 'len_mismatch': 0, 'open': 9, 'all_blocked': 26, 'no_cand': 10, 'open_chosen_less': 1, 'formed': 1, 'formed_no_cand': 1}
  conds clear_queue {'n': 26, 'opened': 4, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 26, 'opened_nf': 4, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds prune_off {'n': 26, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 26, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds both {'n': 26, 'opened': 4, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 26, 'opened_nf': 4, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
208 s2 Ambas {'decisions': 30, 'agree': 29, 'len_mismatch': 0, 'open': 14, 'all_blocked': 10, 'no_cand': 6, 'formed': 1, 'formed_all_blocked': 1, 'open_chosen_less': 3}
  conds clear_queue {'n': 10, 'opened': 4, 'chose_gain': 2, 'len_mismatch': 0, 'n_nf': 9, 'opened_nf': 4, 'chose_gain_nf': 2, 'len_mismatch_nf': 0}
  conds prune_off {'n': 10, 'opened': 1, 'chose_gain': 1, 'len_mismatch': 0, 'n_nf': 9, 'opened_nf': 1, 'chose_gain_nf': 1, 'len_mismatch_nf': 0}
  conds both {'n': 10, 'opened': 5, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 9, 'opened_nf': 5, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
208 s3 Terrans {'decisions': 57, 'agree': 57, 'len_mismatch': 0, 'open': 16, 'all_blocked': 35, 'no_cand': 6, 'open_chosen_less': 4, 'formed': 1, 'formed_all_blocked': 1}
  conds clear_queue {'n': 35, 'opened': 11, 'chose_gain': 2, 'len_mismatch': 0, 'n_nf': 34, 'opened_nf': 10, 'chose_gain_nf': 2, 'len_mismatch_nf': 0}
  conds prune_off {'n': 35, 'opened': 1, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 34, 'opened_nf': 1, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds both {'n': 35, 'opened': 12, 'chose_gain': 4, 'len_mismatch': 0, 'n_nf': 34, 'opened_nf': 11, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
209 s0 Tinkeroids {'decisions': 46, 'agree': 46, 'len_mismatch': 0, 'open': 16, 'all_blocked': 25, 'open_chosen_less': 6, 'no_cand': 5, 'formed': 2, 'formed_all_blocked': 2}
  conds clear_queue {'n': 25, 'opened': 16, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 23, 'opened_nf': 15, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
  conds prune_off {'n': 25, 'opened': 2, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 23, 'opened_nf': 2, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds both {'n': 25, 'opened': 20, 'chose_gain': 2, 'len_mismatch': 0, 'n_nf': 23, 'opened_nf': 19, 'chose_gain_nf': 2, 'len_mismatch_nf': 0}
209 s1 Geodens {'decisions': 57, 'agree': 57, 'len_mismatch': 0, 'open': 21, 'all_blocked': 16, 'open_chosen_less': 5, 'no_cand': 20, 'formed': 2, 'formed_no_cand': 2}
  conds clear_queue {'n': 16, 'opened': 12, 'chose_gain': 5, 'len_mismatch': 0, 'n_nf': 16, 'opened_nf': 12, 'chose_gain_nf': 5, 'len_mismatch_nf': 0}
  conds prune_off {'n': 16, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 16, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds both {'n': 16, 'opened': 12, 'chose_gain': 4, 'len_mismatch': 0, 'n_nf': 16, 'opened_nf': 12, 'chose_gain_nf': 4, 'len_mismatch_nf': 0}
209 s2 Moweyds {'decisions': 39, 'agree': 39, 'len_mismatch': 0, 'open': 13, 'all_blocked': 21, 'open_chosen_less': 2, 'no_cand': 5, 'formed': 1, 'formed_all_blocked': 1}
  conds clear_queue {'n': 21, 'opened': 10, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 20, 'opened_nf': 10, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
  conds prune_off {'n': 21, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 20, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds both {'n': 21, 'opened': 11, 'chose_gain': 4, 'len_mismatch': 0, 'n_nf': 20, 'opened_nf': 11, 'chose_gain_nf': 4, 'len_mismatch_nf': 0}
209 s3 Taklons {'decisions': 54, 'agree': 54, 'len_mismatch': 0, 'all_blocked': 25, 'open': 21, 'open_chosen_less': 9, 'no_cand': 8, 'formed': 2, 'formed_all_blocked': 2}
  conds clear_queue {'n': 25, 'opened': 16, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 23, 'opened_nf': 14, 'chose_gain_nf': 2, 'len_mismatch_nf': 0}
  conds prune_off {'n': 25, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 23, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds both {'n': 25, 'opened': 17, 'chose_gain': 9, 'len_mismatch': 0, 'n_nf': 23, 'opened_nf': 15, 'chose_gain_nf': 8, 'len_mismatch_nf': 0}
210 s1 Darkanians {'decisions': 63, 'agree': 63, 'len_mismatch': 0, 'open': 22, 'open_chosen_less': 7, 'all_blocked': 26, 'no_cand': 15, 'formed': 2, 'formed_all_blocked': 1, 'formed_no_cand': 1}
  conds clear_queue {'n': 26, 'opened': 20, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 25, 'opened_nf': 20, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
  conds prune_off {'n': 26, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 25, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds both {'n': 26, 'opened': 20, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 25, 'opened_nf': 20, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
210 s2 SpaceGiants {'decisions': 55, 'agree': 55, 'len_mismatch': 0, 'open': 23, 'all_blocked': 26, 'open_chosen_less': 5, 'no_cand': 6, 'formed': 2, 'formed_no_cand': 2}
  conds clear_queue {'n': 26, 'opened': 15, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 26, 'opened_nf': 15, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
  conds prune_off {'n': 26, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 26, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
  conds both {'n': 26, 'opened': 15, 'chose_gain': 4, 'len_mismatch': 0, 'n_nf': 26, 'opened_nf': 15, 'chose_gain_nf': 4, 'len_mismatch_nf': 0}
```

<sub>agentmaco · 커밋 72f7bfa8 · 2027-01-02T16:49:35+09:00 → 2027-01-02T18:05:34+09:00</sub>
