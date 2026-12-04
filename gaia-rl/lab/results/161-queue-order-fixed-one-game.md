# 161-queue-order-fixed-one-game — 완료

160과 같은 판을 고친 코드로 다시 두는 한 판(관찰; 사용자 2026-12-04 「제노스 충전이 약한게 눈에 띄네. 일단 진행해」, 이론 단계 한 판 예외; HANDOFF E545–E547). 160은 queue_order가 상대 좌석을 잘못 물어 4R에서 멈춤(E545), 4286ccc에서 고침(E546). 시드 · 네 종족 · 예산 · 공장은 160과 같음(비교 4, 60초, …_fedpower_fedqueue_roundqueue_bigfirst_order). 159 공장(…_fedpower)과 다른 것: fed_queue(E535) · round_queue(E537–E538) · big_first(E541) · queue_order(E543). 판정 없음(한 판, 규칙 넷이 함께 바뀜): 159와의 차이를 한 규칙의 효과로 돌리지 않는다. 볼 것(정리 턴): ① 건강: complete true(160은 실패해도 종료 코드 0이었으니 완주 여부를 볼 것), 오류 · 타임아웃 · 폴백 0, `no legal decisions` · `No eligible continuation` 없음, 걸린 시간(159 65분), 결정 시간 평균 · 최대 · 60초 초과 수(159 13.2 · 60.5 · 9), 비교한 결정 수 ② 좌석별 연방 수와 라운드, 최종 건물 전력을 필요량 21(제노스 의회 18)과 비교(`lab/scratch_154_all_feds.py`, `lab/scratch_power21.py`; 159 매드 안드로이드 · 아이타 · 발타크 · 제노스 연방 2 · 1 · 3 · 3, 전력 21 · 11 · 21 · 22; 목표 좌석마다 연방 3) ③ 1–3R 충전(`lab/scratch_151d_charges.py`; 159 230.3 · 145.2 · 200.5 · 126.2, 멈춘 160 207.8 · 171.6 · 202.7 · 98.2) ④ 제노스 충전이 낮은 까닭(사용자 지적): 1–3R 라운드별 충전, 건물과 업그레이드 시점, 받은 · 거절한 충전, 이웃 상대 건물, 연구 트랙과 타일을 159 · 160과 나란히; 이유는 자료 근거를 붙이고 없으면 「자료 없음」 ⑤ 아이타: 1R 의회 · 아카데미, 첫 연방 라운드와 위성 수(159 R3 · 5), 연방 밖 건물 ⑥ 첫 연방 큐 · 행동 큐: 비교 없이 둔 내 차례 수, 큐가 깨져 다시 고민한 수 ⑦ 순서: `lab/scratch_159_order.py <판 폴더>`(159 파워 행동을 먼저 둘 수 있던 14번 중 그 차례 7 · 나중 2 · 안 둠 5) ⑧ 매드 안드로이드: 첫 연방에 묶은 광산 수(159 5), 능력 · 트랙(`lab/scratch_bescods_tracks.py`) ⑨ 연방이 3 미만인 좌석마다 막힌 까닭: 전력 · 자리 · 토큰. 최종 VP는 참고. 예상 ≈1–1.5시간, 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-161-queue-order-fixed-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 93, "1": 110, "2": 106, "3": 86}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 19 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 21 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 14 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 35 / 35 |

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
   "A_decisions": 82,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1555,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 91,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 2019,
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
   "B_decisions": 64,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 21,
   "B_unsearched_comparisons": 3649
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
   "B_decisions": 76,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 14,
   "B_unsearched_comparisons": 1897
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 173,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 35,
   "A_unsearched_comparisons": 3574,
   "B_decisions": 140,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 35,
   "B_unsearched_comparisons": 5546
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

<sub>agentmaco · 커밋 ad4bab92 · 2026-12-04T19:06:44+09:00 → 2026-12-04T19:36:29+09:00</sub>
