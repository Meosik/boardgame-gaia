# 160-queue-order-one-game — 완료

159와 같은 판을 행동 큐 · 아이타 1R 큰 건물 · 큐 순서 규칙까지 켜고 다시 두는 한 판(관찰; 사용자 2026-12-04 「돌려」, 이론 단계 한 판 예외; HANDOFF E535–E543). 시드 · 네 종족 · 예산은 159와 같음(비교 4, 60초). 네 좌석 모두 공장 …_fedpower_fedqueue_roundqueue_bigfirst_order. 159 공장(…_fedpower)과 다른 것: fed_queue(첫 연방 큐, E535) · round_queue(이긴 비교의 이번 라운드 수순을 큐로, 더 나은 첫 연방이 보이면 다시 고민, E537–E538) · big_first(아이타는 1R에 의회나 지식 아카데미 길을 지킴, E541) · queue_order(비교마다 급한 수 → 파워 행동 → 포밍 → 나머지로 바꿔 그 순서의 값으로 비교, E543). 판정 없음(한 판, 규칙 넷이 함께 바뀜): 159와의 차이를 한 규칙의 효과로 돌리지 않는다. 볼 것(정리 턴): ① 건강: 종료 코드 0, 오류 · 타임아웃 · 폴백 0, `No eligible continuation` 없음, 걸린 시간(159 65분), 결정 시간 평균 · 최대 · 60초 초과 수(159 13.2 · 60.5 · 9), 비교한 결정 수 ② 좌석별 연방 수와 라운드, 최종 건물 전력을 필요량 21(제노스 의회 18)과 비교(`lab/scratch_154_all_feds.py`, `lab/scratch_power21.py`; 159 매드 안드로이드 · 아이타 · 발타크 · 제노스 연방 2 · 1 · 3 · 3, 전력 21 · 11 · 21 · 22; 목표 좌석마다 연방 3) ③ 1–3R 충전(`lab/scratch_151d_charges.py`; 159 230.3 · 145.2 · 200.5 · 126.2) ④ 아이타: 1R 의회 · 아카데미(`lab/scratch_itars_big.py`는 lab-14·15만 찾으므로 경로를 넓혀 씀), 첫 연방 라운드와 위성 수(159 R3 · 5), 연방 밖 건물 ⑤ 첫 연방 큐 · 행동 큐: 비교 없이 둔 내 차례 수, 큐가 깨져 다시 고민한 수 ⑥ 순서: `lab/scratch_159_order.py <판 폴더>`(159 파워 행동을 먼저 둘 수 있던 14번 중 그 차례 7 · 나중 2 · 안 둠 5) ⑦ 매드 안드로이드: 첫 연방에 묶은 광산 수(159 5), 능력 · 트랙(`lab/scratch_bescods_tracks.py`) ⑧ 연방이 3 미만인 좌석마다 막힌 까닭: 전력 · 자리 · 토큰. 최종 VP는 참고. 예상 ≈1–1.5시간, 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-160-queue-order-one-game/pair-000/game-0-A02", "complete": false, "scores": null, "failure": "error"}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 10 / 0 |
| Bescods | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 11 / 0 |
| Itars | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 0 / 11 |
| Xenos | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 0 / 9 |
| **전체 (좌석 평균)** | 0 | — | — | 1 | 0 | 0 / 0 | 0 / 0 | 21 / 20 |

```

지표

```json
{
 "factions": {
  "BalTaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 55,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 10,
   "A_unsearched_comparisons": 902,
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
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 44,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 11,
   "A_unsearched_comparisons": 1127,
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
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 48,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 11,
   "B_unsearched_comparisons": 2015
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 45,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 1297
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 99,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 21,
   "A_unsearched_comparisons": 2029,
   "B_decisions": 93,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 3312
  }
 },
 "failures": {
  "error": 1
 },
 "games_planned": 1,
 "games_complete": 0,
 "pairs_complete": 0,
 "seeds_repeated": 0,
 "single": true,
 "pairs": []
}
```

<sub>agentmaco · 커밋 9e943d9d · 2026-12-04T18:30:18+09:00 → 2026-12-04T18:51:37+09:00</sub>
