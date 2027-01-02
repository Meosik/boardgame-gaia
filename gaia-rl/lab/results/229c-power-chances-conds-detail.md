# 229c-power-chances-conds-detail — 완료

229c(E934 ⏩, 사용자 「해」, 토론 1/1 · 2/2 반영): 229b와 같은 11좌석 R1–R6 conds 재실행, scratch_229에 miss 줄 추가(64b1975) + joint(b21035e, 229b는 그 이전 커밋에서 돌아 없었음). 새 출력: 조건별 miss_pick(열렸으나 순증 수를 안 고른 결정의 고른 수 종류 — 229b pick은 순증 고른 31 포함 134 전체였음) · miss_diff(고른 수 점수 − 열린 순증 후보 중 최고 점수, min/p25/중앙/p75/max) · 결정별 miss 줄(라운드 · step · 고른 수 · 점수 · 최선 순증 수 · 순증 · 점수 · 차 · formed 표시) · joint 줄. 건강: 11좌석 모두 출력, 조건별 n 합 250, error · len_mismatch 0, 그리고 229b 재현 — 조건별 opened · chose_gain 합이 229b(① 134 · 31, ② 4 · 1, ③ 143 · 38)와 같아야 함(결정적 재생 전제; 다르면 재현 실패로 적고 이 출력으로 판정하지 않음). 조건별 miss 줄 수 = opened 결정 중 순증 안 고른 수. 판정(탐색용, 사전 등록): 판정이 아니라 다음 분석 범위를 정함 — (가) joint both_only ≥ 63(결성 뺀 ≥ 60)이면 229b의 「묶음 아님」 읽기를 고침, 미만이면 확정. (나) ① miss_pick에서 한 종류가 ① miss 결정의 절반 이상 → 그 종류 대 순증 건물의 점수 비교가 explain 초점; 아니면 종류별 상위 둘. (다) explain 대상 = ① 열림 상위 넷(다카니안 210 s1 · 네블라 206 s2 · 팅커로이드 209 s0 · 타클론 209 s3)에서 각 좌석 ① miss 줄 중 diff가 가장 큰 결정 하나(점수 차가 가장 분명한 곳), 229 재생 메모리에서 그 결정만 큐를 지운 조건으로 재현해 묻는다(봇 턴). explain 넷은 사례 확인일 뿐, 가치 갈래는 ① miss_diff 분포 전체로 읽고, ① 뒤에도 막힌 116결정(남은 사유 QIC 거리 · 가지치기 · 6돈 교역소)은 따로 다음 분석. 봇 시험(210 s1 다카니안 R1–R2): 종료 0, ① opened 3 · chose_gain 1 · miss 줄 2, joint q_only 3 · both_only 0. 229b가 76분 → 같은 재선택이라 ≈1시간 15분, 제한 3시간. 전체 출력 runs/lab-229c-power-chances-conds-detail.txt, 결과 끝에 좌석 첫 줄 · conds · miss_pick · miss_diff 줄만(결정별 miss 줄은 전체 출력에서 읽음).

종료 코드 0

```
  conds prune_off {'n': 21, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 20, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
    miss_pick {}
    miss_diff n=0
  conds both {'n': 21, 'opened': 11, 'chose_gain': 4, 'len_mismatch': 0, 'n_nf': 20, 'opened_nf': 11, 'chose_gain_nf': 4, 'len_mismatch_nf': 0}
    miss_pick {'Upgrade': 2, 'ResearchAdvance': 2, 'FreeAction': 1, 'RebellionCreditsAndQic': 2}
    miss_diff n=7 min/p25/median/p75/max [-7.929, 2.59, 7.148, 9.018, 12.191]
  conds joint {'n': 21, 'q_only': 10, 'p_only': 0, 'q_and_p': 0, 'union': 10, 'both_only': 1, 'both_closed_single_open': 0, 'n_nf': 20, 'q_only_nf': 10, 'p_only_nf': 0, 'q_and_p_nf': 0, 'union_nf': 10, 'both_only_nf': 1, 'both_closed_single_open_nf': 0}
209 s3 Taklons {'decisions': 54, 'agree': 54, 'len_mismatch': 0, 'all_blocked': 25, 'open': 21, 'open_chosen_less': 9, 'no_cand': 8, 'formed': 2, 'formed_all_blocked': 2}
  conds clear_queue {'n': 25, 'opened': 16, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 23, 'opened_nf': 14, 'chose_gain_nf': 2, 'len_mismatch_nf': 0}
    miss_pick {'Upgrade': 2, 'TechTileSpecialAction': 2, 'PowerAction': 1, 'ResearchAdvance': 3, 'FreeAction': 4, 'FormFederation': 1}
    miss_diff n=13 min/p25/median/p75/max [0.0, 0.667, 2.5, 6.4, 25.091]
  conds prune_off {'n': 25, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 23, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
    miss_pick {}
    miss_diff n=0
  conds both {'n': 25, 'opened': 17, 'chose_gain': 9, 'len_mismatch': 0, 'n_nf': 23, 'opened_nf': 15, 'chose_gain_nf': 8, 'len_mismatch_nf': 0}
    miss_pick {'Upgrade': 5, 'TechTileSpecialAction': 1, 'PowerAction': 1, 'FormFederation': 1}
    miss_diff n=8 min/p25/median/p75/max [-2.731, 0.0, 6.128, 6.333, 15.756]
  conds joint {'n': 25, 'q_only': 16, 'p_only': 0, 'q_and_p': 0, 'union': 16, 'both_only': 1, 'both_closed_single_open': 0, 'n_nf': 23, 'q_only_nf': 14, 'p_only_nf': 0, 'q_and_p_nf': 0, 'union_nf': 14, 'both_only_nf': 1, 'both_closed_single_open_nf': 0}
210 s1 Darkanians {'decisions': 63, 'agree': 63, 'len_mismatch': 0, 'open': 22, 'open_chosen_less': 7, 'all_blocked': 26, 'no_cand': 15, 'formed': 2, 'formed_all_blocked': 1, 'formed_no_cand': 1}
  conds clear_queue {'n': 26, 'opened': 20, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 25, 'opened_nf': 20, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
    miss_pick {'Upgrade': 2, 'ResearchAdvance': 3, 'ExploreSpaceship': 2, 'TwilightReplayFederationToken': 2, 'Pass': 2, 'EclipseResearchBoost': 1, 'RebellionCreditsAndQic': 2, 'PowerAction': 1, 'FreeAction': 1, 'TechTileSpecialAction': 1}
    miss_diff n=17 min/p25/median/p75/max [-19.28, 5.625, 7.667, 11.625, 20.344]
  conds prune_off {'n': 26, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 25, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
    miss_pick {}
    miss_diff n=0
  conds both {'n': 26, 'opened': 20, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 25, 'opened_nf': 20, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
    miss_pick {'Upgrade': 6, 'ResearchAdvance': 1, 'ExploreSpaceship': 2, 'TwilightReplayFederationToken': 1, 'FreeAction': 4, 'EclipseResearchBoost': 1, 'PowerAction': 1, 'RebellionGainTechTile': 1}
    miss_diff n=17 min/p25/median/p75/max [-26.873, 1.25, 7.25, 10.255, 40.569]
  conds joint {'n': 26, 'q_only': 20, 'p_only': 0, 'q_and_p': 0, 'union': 20, 'both_only': 0, 'both_closed_single_open': 0, 'n_nf': 25, 'q_only_nf': 20, 'p_only_nf': 0, 'q_and_p_nf': 0, 'union_nf': 20, 'both_only_nf': 0, 'both_closed_single_open_nf': 0}
210 s2 SpaceGiants {'decisions': 55, 'agree': 55, 'len_mismatch': 0, 'open': 23, 'all_blocked': 26, 'open_chosen_less': 5, 'no_cand': 6, 'formed': 2, 'formed_no_cand': 2}
  conds clear_queue {'n': 26, 'opened': 15, 'chose_gain': 3, 'len_mismatch': 0, 'n_nf': 26, 'opened_nf': 15, 'chose_gain_nf': 3, 'len_mismatch_nf': 0}
    miss_pick {'PowerAction': 1, 'FreeAction': 8, 'Upgrade': 2, 'ResearchAdvance': 1}
    miss_diff n=12 min/p25/median/p75/max [0.167, 0.246, 0.417, 2.639, 5.0]
  conds prune_off {'n': 26, 'opened': 0, 'chose_gain': 0, 'len_mismatch': 0, 'n_nf': 26, 'opened_nf': 0, 'chose_gain_nf': 0, 'len_mismatch_nf': 0}
    miss_pick {}
    miss_diff n=0
  conds both {'n': 26, 'opened': 15, 'chose_gain': 4, 'len_mismatch': 0, 'n_nf': 26, 'opened_nf': 15, 'chose_gain_nf': 4, 'len_mismatch_nf': 0}
    miss_pick {'PowerAction': 1, 'FreeAction': 8, 'Upgrade': 2}
    miss_diff n=11 min/p25/median/p75/max [0.167, 0.246, 0.417, 0.917, 6.0]
  conds joint {'n': 26, 'q_only': 15, 'p_only': 0, 'q_and_p': 0, 'union': 15, 'both_only': 0, 'both_closed_single_open': 0, 'n_nf': 26, 'q_only_nf': 15, 'p_only_nf': 0, 'q_and_p_nf': 0, 'union_nf': 15, 'both_only_nf': 0, 'both_closed_single_open_nf': 0}
```

<sub>agentmaco · 커밋 80f940ca · 2027-01-02T20:56:11+09:00 → 2027-01-02T22:12:12+09:00</sub>
