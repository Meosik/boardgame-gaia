# 158-test-factory-rooms — 실패

공장을 다시 부를 때 덧씌운 함수를 걷어내는 수정(08499a7, HANDOFF E518)의 긴 테스트 — 봇 턴에서 시간이 넘어 못 끝낸 것(사용자 2026-12-03 「테스트 한번 돌려볼래?」). 실험 아님, 판정 없음. test_factory_twice(실서버 순서로 방 3개, 배포 · 최신 공장의 층이 같음) · test_ai_worker(실서버 작업자를 실제로 띄워 쉬움 40 · 보통 30 · 어려움 25결정, 결정마다 30초 안) · test_parallel_search(둘째 방을 만든 뒤 순차 대 병렬 90결정이 모두 같음, geodens_guide) · test_teacher_patches. 건강 기준: 종료 코드 0, 실패 · 오류 0. 읽는 법: test_parallel_search의 결정이 다르거나 test_ai_worker가 실패 응답을 내면 E518을 먼저 의심하고, 08499a7 전 코드로도 같은지 확인한다; 결정 시간(30초)만 넘은 실패는 기계 부하 탓일 수 있으니 따로 다시 잰다. 배포는 사용자가 보류(「배포는 아직」). 예상 ≈30–60분(못 끝내 본 것이라 어림), 제한 3시간.

종료 코드 1

```
test_unchanged_when_another_seat_moves_next (test_teacher_patches.ShipNowTests.test_unchanged_when_another_seat_moves_next) ... ok
test_unchanged_when_the_entry_scores_nothing_or_is_blocked (test_teacher_patches.ShipNowTests.test_unchanged_when_the_entry_scores_nothing_or_is_blocked) ... ok
test_unchanged_when_the_next_phase_is_not_the_action_phase (test_teacher_patches.ShipNowTests.test_unchanged_when_the_next_phase_is_not_the_action_phase) ... ok
test_unchanged_when_the_round_changes (test_teacher_patches.ShipNowTests.test_unchanged_when_the_round_changes) ... ok
test_unchanged_with_the_flag_off (test_teacher_patches.ShipNowTests.test_unchanged_with_the_flag_off) ... ok
test_booster_pass_vp_matches_native_passes (test_teacher_patches.SymmetricPassTests.test_booster_pass_vp_matches_native_passes) ... ok
test_charge_phase_keeps_the_pass_terms_while_a_charge_is_pending (test_teacher_patches.SymmetricPassTests.test_charge_phase_keeps_the_pass_terms_while_a_charge_is_pending) ... ok
test_factory_rebinds_every_user_of_potential (test_teacher_patches.SymmetricPassTests.test_factory_rebinds_every_user_of_potential) ... ok
test_only_unpassed_action_phase_states_gain_the_pass_terms (test_teacher_patches.SymmetricPassTests.test_only_unpassed_action_phase_states_gain_the_pass_terms) ... ok
test_asteroid_with_a_former_waits_for_a_transdim_planet_in_rounds_1_to_3 (test_teacher_patches.TargetMineTests.test_asteroid_with_a_former_waits_for_a_transdim_planet_in_rounds_1_to_3) ... ok
test_blocked_mine_is_not_a_target (test_teacher_patches.TargetMineTests.test_blocked_mine_is_not_a_target) ... ok
test_comparison_order_has_the_mine_second_and_only_once (test_teacher_patches.TargetMineTests.test_comparison_order_has_the_mine_second_and_only_once) ... ok
test_factory_sets_target_mine (test_teacher_patches.TargetMineTests.test_factory_sets_target_mine) ... ok
test_less_qic_first_and_far_mines_left (test_teacher_patches.TargetMineTests.test_less_qic_first_and_far_mines_left) ... ok
test_more_easy_planets_around_wins_a_tie (test_teacher_patches.TargetMineTests.test_more_easy_planets_around_wins_a_tie) ... ok
test_next_to_outside_building_beats_next_to_federated_one (test_teacher_patches.TargetMineTests.test_next_to_outside_building_beats_next_to_federated_one) ... ok
test_other_faction_or_phase_has_no_target (test_teacher_patches.TargetMineTests.test_other_faction_or_phase_has_no_target) ... ok
test_paid_three_ore_step_is_left_and_the_free_step_taken (test_teacher_patches.TargetMineTests.test_paid_three_ore_step_is_left_and_the_free_step_taken) ... ok
test_slot_goes_before_the_remembered_plan_and_keeps_it (test_teacher_patches.TargetMineTests.test_slot_goes_before_the_remembered_plan_and_keeps_it) ... ok
test_time (test_teacher_patches.TargetMineTests.test_time) ... ok

======================================================================
FAIL: test_parallel_comparisons_make_identical_decisions (test_parallel_search.ParallelSearchTests.test_parallel_comparisons_make_identical_decisions)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/home/sohegi/projects/gaia-lab/gaia-rl/tools/test_parallel_search.py", line 47, in test_parallel_comparisons_make_identical_decisions
    self.assertEqual(parallel['decisions'], sequential['decisions'])
AssertionError: Lists differ: [[0, [5574 chars]976, 107.3408]], [78, 19, 'Geodens-PI@-8,4-new[783 chars]32]]] != [[0, [5574 chars]976, 82.0664]], [78, 19, 'Geodens-PI@-8,4-new-[782 chars]32]]]

First differing element 77:
[77, 0, 'root-0', [74.6976, 123.7408, 124.6976, 107.3408]]
[77, 0, 'root-0', [74.6976, 123.7408, 124.6976, 82.0664]]

Diff is 7261 characters long. Set self.maxDiff to None to see it.

----------------------------------------------------------------------
Ran 318 tests in 601.249s

FAILED (failures=1)
sys:1: ResourceWarning: unclosed file <_io.TextIOWrapper name=5 encoding='UTF-8'>
```

<sub>agentmaco · 커밋 0ef5ff1 · 2026-12-03T23:32:26+09:00 → 2026-12-03T23:42:28+09:00</sub>
