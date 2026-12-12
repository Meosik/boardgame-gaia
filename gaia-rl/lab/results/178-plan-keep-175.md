# 178-plan-keep-175 — 완료

사용자 2026-12-12 「상대방의 수를 예측하지 말고 내 수만 예측하면 안돼?」 → 토론 1/1 뒤 코덱스 이상 없음. 175 24판 lab 엔진 재생(매 걸음 대조, 어긋난 판 제외). 내 수 직후 상태의 기본 순위(롤아웃 없음) 상위 1·3·5 대 실제 다음 차례 상태 기본 순위 상위 1·3·5, 실제 고른 수 포함 여부, 그사이 불가능해진 계획 비율 — 팔·라운드·결정 종류별, 60초 초과 포함 전체 차례. 기본 순위 유지율이라 롤아웃 순위가 아님 — 탐색 지표, 판정 없음, 시간 계산 없음(시간 절감은 후보 제한 실행에서 따로). 읽는 법: 검증 통과 판 수 → validation_counts(롤아웃 없이 정한 결정에서 기록 선택 = 재계산 1등 비율; 1판 시험 18/25 — 낮으면 재계산 순위가 실제 교사 순위와 다르다는 뜻이라 유지율을 참고로만) → 계산 불가 수 →실제 선택이 직후 상위 3 안에 든 비율. 예상 15–30분, 제한 2시간.

종료 코드 0

```
pair-005/game-0-A12 A pairs 40 main 46 error None
pair-003/game-1-A02 A pairs 44 main 50 error None
pair-006/game-1-A13 A pairs 24 main 30 error None
pair-006/game-0-A02 A pairs 37 main 43 error None
pair-008/game-0-A03 A pairs 38 main 44 error None
pair-005/game-1-A03 A pairs 40 main 46 error None
pair-007/game-1-A01 A pairs 43 main 49 error None
pair-007/game-0-A23 A pairs 42 main 48 error None
pair-009/game-1-A02 A pairs 37 main 43 error None
pair-009/game-0-A13 A pairs 36 main 42 error None
pair-008/game-1-A12 A pairs 42 main 48 error None
pair-010/game-0-A01 A pairs 48 main 54 error None
pair-011/game-1-A03 A pairs 44 main 50 error None
pair-011/game-0-A12 A pairs 40 main 46 error None
pair-010/game-1-A23 A pairs 45 main 51 error None
pair-000/game-1-A13 B pairs 36 main 42 error None
pair-001/game-0-A23 B pairs 40 main 46 error None
pair-001/game-1-A01 B pairs 43 main 49 error None
pair-000/game-0-A02 B pairs 30 main 36 error None
pair-002/game-0-A03 B pairs 41 main 47 error None
pair-002/game-1-A12 B pairs 38 main 44 error None
pair-003/game-0-A13 B pairs 42 main 48 error None
pair-004/game-0-A01 B pairs 41 main 47 error None
pair-003/game-1-A02 B pairs 46 main 52 error None
pair-004/game-1-A23 B pairs 34 main 40 error None
pair-006/game-0-A02 B pairs 24 main 30 error None
pair-005/game-0-A12 B pairs 49 main 55 error None
pair-005/game-1-A03 B pairs 41 main 47 error None
pair-006/game-1-A13 B pairs 32 main 38 error None
pair-007/game-0-A23 B pairs 38 main 44 error None
pair-008/game-0-A03 B pairs 46 main 52 error None
pair-009/game-0-A13 B pairs 41 main 47 error None
pair-007/game-1-A01 B pairs 34 main 40 error None
pair-008/game-1-A12 B pairs 38 main 44 error None
pair-010/game-1-A23 B pairs 46 main 53 error None
pair-009/game-1-A02 B pairs 39 main 45 error None
pair-010/game-0-A01 B pairs 44 main 50 error None
pair-011/game-1-A03 B pairs 44 main 50 error None
pair-011/game-0-A12 B pairs 44 main 50 error None
{"games_replayed": 24, "games_passed": 24, "errors": [], "main_decisions_ranked": 2187, "pairs_computed": 1898, "not_computable_by_reason": {"pending:LostPlanetPlacementPending": 1}, "unpaired_by_reason": {"pass_has_no_next_in_round": 288, "no_next_decision_game_ended_or_limit": 0}, "validation_counts": {"root_top1_equals_published_index": 2187, "as_actor_on_real_same_candidates": 2187, "logged_local_baseline_chosen_differs_from_my_top1": 264, "  differing_case_logged_choice_rank_in_mine=5": 107, "  differing_case_logged_choice_rank_in_mine=1": 76, "logged_local_baseline_chosen_equals_my_top1": 1163, "  differing_case_logged_choice_rank_in_mine=2": 37, "  differing_case_logged_choice_rank_in_mine=3": 25, "  differing_case_logged_choice_rank_in_mine=none": 6, "  differing_case_logged_choice_rank_in_mine=4": 13}, "chosen_in_after_top3": 0.7455, "all": {"pairs": 1898, "overlap_top1_fraction": 0.7708, "chosen_in_after_top1": 0.6359, "chosen_in_next_top1": 0.7914, "overlap_top3_fraction": 0.8256, "chosen_in_after_top3": 0.7455, "chosen_in_next_top3": 0.8899, "overlap_top5_fraction": 0.8566, "chosen_in_after_top5": 0.7803, "chosen_in_next_top5": 0.9289, "top1_same": 0.7708, "after_top5_became_impossible_fraction": 0.0737, "chosen_in_after_ranking": 0.8414, "chosen_in_next_ranking": 0.9968}}
```

지표

```json
{
 "summary": {
  "games_replayed": 24,
  "games_passed": 24,
  "errors": [],
  "main_decisions_ranked": 2187,
  "pairs_computed": 1898,
  "not_computable_by_reason": {
   "pending:LostPlanetPlacementPending": 1
  },
  "unpaired_by_reason": {
   "pass_has_no_next_in_round": 288,
   "no_next_decision_game_ended_or_limit": 0
  },
  "validation_counts": {
   "root_top1_equals_published_index": 2187,
   "as_actor_on_real_same_candidates": 2187,
   "logged_local_baseline_chosen_differs_from_my_top1": 264,
   "  differing_case_logged_choice_rank_in_mine=5": 107,
   "  differing_case_logged_choice_rank_in_mine=1": 76,
   "logged_local_baseline_chosen_equals_my_top1": 1163,
   "  differing_case_logged_choice_rank_in_mine=2": 37,
   "  differing_case_logged_choice_rank_in_mine=3": 25,
   "  differing_case_logged_choice_rank_in_mine=none": 6,
   "  differing_case_logged_choice_rank_in_mine=4": 13
  },
  "memory_note": "one teacher per arm and game observes every step; plan memory follows the actual moves but the memory a ranking leaves behind comes from a root-only search (no comparisons), not the logged search; S_after ranking uses the memory right after D_t and keeps nothing",
  "after_kind_note": "action_phase = the engine already offers this seat the move; action_phase_other_actor / charge_pending_ignored = phase rewritten so this seat is the active player (pending charge offers of that moment are skipped)",
  "ranking": "first published root ranking of four_factions.preparation.search; non-blocked candidates by (-score, index)"
 },
 "metrics": {
  "all": {
   "pairs": 1898,
   "overlap_top1_fraction": 0.7708,
   "chosen_in_after_top1": 0.6359,
   "chosen_in_next_top1": 0.7914,
   "overlap_top3_fraction": 0.8256,
   "chosen_in_after_top3": 0.7455,
   "chosen_in_next_top3": 0.8899,
   "overlap_top5_fraction": 0.8566,
   "chosen_in_after_top5": 0.7803,
   "chosen_in_next_top5": 0.9289,
   "top1_same": 0.7708,
   "after_top5_became_impossible_fraction": 0.0737,
   "chosen_in_after_ranking": 0.8414,
   "chosen_in_next_ranking": 0.9968
  },
  "by_arm": {
   "A": {
    "pairs": 947,
    "overlap_top1_fraction": 0.7666,
    "chosen_in_after_top1": 0.6051,
    "chosen_in_next_top1": 0.755,
    "overlap_top3_fraction": 0.8251,
    "chosen_in_after_top3": 0.7328,
    "chosen_in_next_top3": 0.8743,
    "overlap_top5_fraction": 0.8583,
    "chosen_in_after_top5": 0.7719,
    "chosen_in_next_top5": 0.9155,
    "top1_same": 0.7666,
    "after_top5_became_impossible_fraction": 0.0785,
    "chosen_in_after_ranking": 0.8427,
    "chosen_in_next_ranking": 0.9958
   },
   "B": {
    "pairs": 951,
    "overlap_top1_fraction": 0.775,
    "chosen_in_after_top1": 0.6667,
    "chosen_in_next_top1": 0.8275,
    "overlap_top3_fraction": 0.8261,
    "chosen_in_after_top3": 0.7581,
    "chosen_in_next_top3": 0.9054,
    "overlap_top5_fraction": 0.8549,
    "chosen_in_after_top5": 0.7886,
    "chosen_in_next_top5": 0.9422,
    "top1_same": 0.775,
    "after_top5_became_impossible_
```

<sub>agentmaco · 커밋 88014083 · 2026-12-12T13:12:17+09:00 → 2026-12-12T13:16:37+09:00</sub>
