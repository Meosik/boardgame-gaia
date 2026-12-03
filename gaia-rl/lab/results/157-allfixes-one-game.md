# 157-allfixes-one-game — 완료

155 · 156 뒤에 고친 것을 모두 켠 보통 교사 한 판(관찰; 사용자 2026-12-03 「다 고치고 돌려봐야할듯」, 이론 단계 한 판 예외; HANDOFF E514–E517). 155와 같은 시드 · 예산(비교 4, 60초), 네 좌석 모두 공장 …_creditpaths_fednext_passalt_tsonward(비교 값은 예전 값, fed_only 없음). 155 공장과 다른 것: fed_next(fed_site · fed_refill 포함) · pass_alt · ts_onward · fed_seed_cheap · burn_short · charge_tie · keep_two · start_spread · fed_ts_two, 그리고 155 뒤에 공통으로 들어간 규칙(E491 자금 길 · 지식→돈 금지, E494 토큰 3개, E500 소각). 판정 없음(한 판, 모두 함께): 155와의 차이를 한 규칙의 효과로 돌리지 않는다. 볼 것(정리 턴): ① 건강: 종료 코드 0, 오류 · 타임아웃 0, `No eligible continuation` 없음, 결정 시간(155 최대 60.0초 · 중앙 6.3초) ② 좌석별 연방 수와 라운드, 최종 건물 전력(`lab/scratch_154_all_feds.py`; 155 연방 1 · 1 · 1 · 2, 전력 13 · 17 · 16 · 14; 156 연방 1 · 1 · 2 · 2, 전력 16 · 14 · 18 · 19; 목표 좌석마다 3) ③ 1–3R 충전(`lab/scratch_151d_charges.py`; 155 128.1 · 138.3 · 118.4 · 137.4) ④ 라운드 시작마다 광산 · 교역소 수와 광석 · 돈(아이타 3R 시작 광석: 155 8, 156 1; `lab/scratch_156_seat_rounds.py`) ⑤ 규칙이 막은 수: 결정 로그 `blocked_reasons`의 ts_onward · burn_short · start_spread · fed_site · fed_refill, 동점 충전은 1–5R 3충전 · 2점 제안을 받았나, 비교에 target-mine@ · fed-seed@ · fed-refill이 들어가 이긴 횟수, 네 비교가 모두 패스인 결정 ⑥ 새 규칙이 손해로 보이는 결정(건물로 이어질 소각을 막은 것, 막은 뒤 패스 · 변환만 남은 것). 최종 VP는 참고. 예상 ≈1–1.5시간, 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-157-allfixes-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 105, "1": 99, "2": 105, "3": 65}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 58 / 0 |
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 60 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 58 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 48 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 118 / 106 |

```

지표

```json
{
 "factions": {
  "BalTaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 73,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 58,
   "A_unsearched_comparisons": 6529,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Firaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 78,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 60,
   "A_unsearched_comparisons": 5625,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Itars": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 84,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 58,
   "B_unsearched_comparisons": 7902
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 72,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 48,
   "B_unsearched_comparisons": 6645
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 151,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 118,
   "A_unsearched_comparisons": 12154,
   "B_decisions": 156,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 106,
   "B_unsearched_comparisons": 14547
  }
 },
 "failures": {},
 "games_planned": 1,
 "games_complete": 1,
 "pairs_complete": 0,
 "seeds_repeated": 0,
 "single": true,
 "pairs": []
}
```

<sub>agentmaco · 커밋 c8e0cf7 · 2026-12-03T22:31:53+09:00 → 2026-12-03T23:27:20+09:00</sub>
