# 156-fedonly-one-game — 완료

연방만 보는 교사 한 판(진단; 사용자 2026-12-03 「지금 점수 다 버리고 연방만 하라해도 못하지?」 → 「한번 해봐」, 이론 단계 한 판 예외; HANDOFF E504). 155와 같은 시드 · 예산(비교 4, 60초), 네 좌석 모두 공장 …_creditpaths_fednext_fedonly. 비교의 값 = 지평까지 맺은 연방 수 → 남은 연방(3개까지)에 쓸 밖 건물의 전력(_fed_next, 6R에는 0) → 예전 값(동점일 때만). 빠른 순위, 비교에 들어가는 수, rollout 이어 두기, 지평(1–3R은 4R 시작, 4R부터 다음 라운드 시작)은 그대로. 판정 없음(한 판, 진단). 155와의 차이를 fed_only 효과로 돌리지 않는다(fed_next와 155 뒤 규칙도 다름). 볼 것(정리 턴): ① 완주 ② 좌석별 연방 수와 라운드(`lab/scratch_151d_fedleft.py`; 155 1 · 1 · 1 · 2, 목표 좌석마다 3), 최종 건물 전력(155 13 · 17 · 16 · 14) ③ `tools/fed_only_report.py <game dir>`: 라운드별로 비교한 미래의 연방 수가 다른 결정, 전력만 다른 결정, 모두 같은 결정, 예전 값이면 다른 첫 수를 골랐을 결정, 서로 다른 첫 수 1 · 2 · 3개 이상. 읽는 법(토론 1/1, 미리 정함): 연방 수도 전력도 거의 늘 같음 → 새 평가가 일을 안 한 것이라 평가 탓인지 후보 · rollout · 지평 탓인지 못 가름 / 다르고 선택도 자주 바뀌었는데 실제 연방이 1–2개 → 예상한 연방이 실제로 안 이어짐(계획 유지 · 예측 먼저 의심) / 자주 바뀌고 연방도 늚 → 예전 평가가 막았을 가능성, 여러 판으로 확인 필요. 실패만으로 평가 수정을 접거나 탐색 문제로 확정하지 않는다. 최종 VP는 참고. 건강: 종료 코드 0, 오류 · 타임아웃 0, `No eligible continuation` 없음. 예상 ≈1–2시간, 제한 4시간.

종료 코드 0

```
{"game": "runs/lab-156-fedonly-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 73, "1": 41, "2": 111, "3": 132}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 60 / 0 |
| Firaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 44 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 44 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 62 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 104 / 106 |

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
   "A_decisions": 77,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 60,
   "A_unsearched_comparisons": 9435,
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
   "A_decisions": 55,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 44,
   "A_unsearched_comparisons": 4967,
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
   "B_decisions": 70,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 44,
   "B_unsearched_comparisons": 6442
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
   "B_decisions": 78,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 62,
   "B_unsearched_comparisons": 8684
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 132,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 104,
   "A_unsearched_comparisons": 14402,
   "B_decisions": 148,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 106,
   "B_unsearched_comparisons": 15126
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

<sub>agentmaco · 커밋 95bfbd1 · 2026-12-03T17:38:10+09:00 → 2026-12-03T19:01:16+09:00</sub>
