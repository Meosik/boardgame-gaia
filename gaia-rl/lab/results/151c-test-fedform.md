# 151c-test-fedform — 완료

fed_progress3 결성 손해 보정(8f8676d + 토론 1/1 수정: 연방마다 덩어리 상한 평가 진척 − 문턱의 초과분을 진척으로 유지, 문턱 미만 옛 연방이 새 초과분을 먹지 않음) 단위 테스트 — 봇 턴 python 불가로 lab 실행(실험 아님, 판정 없음). 건강 기준: 종료 코드 0, test_teacher_patches 전부 통과(202개, 새 결성 중립 테스트 4개 포함). 실패하면 151d는 무효. 예상 1분, 제한 0.25시간.

종료 코드 0

```
test_fires_when_every_other_seat_has_passed (test_teacher_patches.PassLastTests.test_fires_when_every_other_seat_has_passed) ... ok
test_lifted_reason_carries_the_pre_flag_score (test_teacher_patches.PassLastTests.test_lifted_reason_carries_the_pre_flag_score) ... ok
test_spec_file_names_the_factory_and_matches_the_base_spec (test_teacher_patches.PassLastTests.test_spec_file_names_the_factory_and_matches_the_base_spec) ... ok
test_unchanged_outside_the_action_phase (test_teacher_patches.PassLastTests.test_unchanged_outside_the_action_phase) ... ok
test_unchanged_when_a_non_pass_candidate_is_already_on_top (test_teacher_patches.PassLastTests.test_unchanged_when_a_non_pass_candidate_is_already_on_top) ... ok
test_unchanged_while_another_seat_has_not_passed (test_teacher_patches.PassLastTests.test_unchanged_while_another_seat_has_not_passed) ... ok
test_unchanged_with_the_flag_off (test_teacher_patches.PassLastTests.test_unchanged_with_the_flag_off) ... ok
test_unchanged_without_a_positive_non_pass_candidate (test_teacher_patches.PassLastTests.test_unchanged_without_a_positive_non_pass_candidate) ... ok
test_natural_gaia_planet_dropped_without_qic (test_teacher_patches.PruneMineGaiaTests.test_natural_gaia_planet_dropped_without_qic) ... ok
test_opponent_owned_or_gleens_natural_unchanged (test_teacher_patches.PruneMineGaiaTests.test_opponent_owned_or_gleens_natural_unchanged) ... ok
test_own_formed_gaia_planet_kept_without_qic (test_teacher_patches.PruneMineGaiaTests.test_own_formed_gaia_planet_kept_without_qic) ... ok
test_blocked_before_and_open_after_counts_like_a_new_one (test_teacher_patches.ShipNowTests.test_blocked_before_and_open_after_counts_like_a_new_one) ... ok
test_high_before_and_after_is_not_counted (test_teacher_patches.ShipNowTests.test_high_before_and_after_is_not_counted) ... ok
test_install_wraps_once (test_teacher_patches.ShipNowTests.test_install_wraps_once) ... ok
test_lowered_to_the_best_opened_action (test_teacher_patches.ShipNowTests.test_lowered_to_the_best_opened_action) ... ok
test_negative_raise_stays_negative (test_teacher_patches.ShipNowTests.test_negative_raise_stays_negative) ... ok
test_nothing_opened_above_zero (test_teacher_patches.ShipNowTests.test_nothing_opened_above_zero) ... ok
test_partial_rise_counts (test_teacher_patches.ShipNowTests.test_partial_rise_counts) ... ok
test_raised_candidate_above_the_share_leaves_the_score (test_teacher_patches.ShipNowTests.test_raised_candidate_above_the_share_leaves_the_score) ... ok
test_rank_before_is_used_and_asked_once (test_teacher_patches.ShipNowTests.test_rank_before_is_used_and_asked_once) ... ok
test_rank_before_not_asked_when_another_seat_moves_next (test_teacher_patches.ShipNowTests.test_rank_before_not_asked_when_another_seat_moves_next) ... ok
test_rise_bigger_than_the_after_score_counts_the_after_score (test_teacher_patches.ShipNowTests.test_rise_bigger_than_the_after_score_counts_the_after_score) ... ok
test_share_without_lf_tables (test_teacher_patches.ShipNowTests.test_share_without_lf_tables) ... ok
test_spec_file_names_the_factory_and_matches_the_base_spec (test_teacher_patches.ShipNowTests.test_spec_file_names_the_factory_and_matches_the_base_spec) ... ok
test_unchanged_outside_the_action_phase (test_teacher_patches.ShipNowTests.test_unchanged_outside_the_action_phase) ... ok
test_unchanged_when_an_opened_action_scores_the_share (test_teacher_patches.ShipNowTests.test_unchanged_when_an_opened_action_scores_the_share) ... ok
test_unchanged_when_another_seat_moves_next (test_teacher_patches.ShipNowTests.test_unchanged_when_another_seat_moves_next) ... ok
test_unchanged_when_the_entry_scores_nothing_or_is_blocked (test_teacher_patches.ShipNowTests.test_unchanged_when_the_entry_scores_nothing_or_is_blocked) ... ok
test_unchanged_when_the_next_phase_is_not_the_action_phase (test_teacher_patches.ShipNowTests.test_unchanged_when_the_next_phase_is_not_the_action_phase) ... ok
test_unchanged_when_the_round_changes (test_teacher_patches.ShipNowTests.test_unchanged_when_the_round_changes) ... ok
test_unchanged_with_the_flag_off (test_teacher_patches.ShipNowTests.test_unchanged_with_the_flag_off) ... ok
test_booster_pass_vp_matches_native_passes (test_teacher_patches.SymmetricPassTests.test_booster_pass_vp_matches_native_passes) ... ok
test_charge_phase_keeps_the_pass_terms_while_a_charge_is_pending (test_teacher_patches.SymmetricPassTests.test_charge_phase_keeps_the_pass_terms_while_a_charge_is_pending) ... ok
test_factory_rebinds_every_user_of_potential (test_teacher_patches.SymmetricPassTests.test_factory_rebinds_every_user_of_potential) ... ok
test_only_unpassed_action_phase_states_gain_the_pass_terms (test_teacher_patches.SymmetricPassTests.test_only_unpassed_action_phase_states_gain_the_pass_terms) ... ok

----------------------------------------------------------------------
Ran 202 tests in 9.896s

OK
```

<sub>agentmaco · 커밋 409db81 · 2026-12-01T12:48:47+09:00 → 2026-12-01T12:48:57+09:00</sub>
