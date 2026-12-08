# 174-switches-current-one-game — 완료

E606 스위치 통합 확인(사용자 2026-12-07 「진행해.」): 새 공장 teacher_current(스위치 pi_now · fill_short) = 172 교사로 172와 같은 판(맵 · 시드 · 종족 · 예산 · 엔진 사본 만드는 법 같음) 한 판. 판정 없음. 볼 것: ① 건강(완주, 오류 · 타임아웃 · 폴백 0) ② 새 결정 기록 칸 switch_hits — pi_now가 네블라 1R에 찍히는지, fill_short가 몇 번 찍히는지(172 재셈: 비교 0) ③ 172와 같은 수가 어디까지 이어지는지(첫 갈림 step; cap60 시간 제한 비교가 있어 끝까지 같을 필요는 없음, E602). 엔진 사본은 runs/lab-174-switches-current-one-game-engine, 재생 분석은 그 사본을 sys.path 맨 앞에. 예상 ≈40분, 제한 4시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.10s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-174-switches-current-one-game-engine/gaia_rl/__init__.py a6999173086c7931a68ffe8b05ac061dd09f02d1768b631cc61a781d4b302043
{"game": "runs/lab-174-switches-current-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 68, "1": 89, "2": 137, "3": 101}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 15 / 0 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| Nevlas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 18 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 13 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 31 / 31 |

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
   "A_decisions": 106,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 15,
   "A_unsearched_comparisons": 1910,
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
   "A_decisions": 77,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1820,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Nevlas": {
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
   "B_decisions": 83,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 18,
   "B_unsearched_comparisons": 1626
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
   "B_decisions": 81,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 13,
   "B_unsearched_comparisons": 1882
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 183,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 31,
   "A_unsearched_comparisons": 3730,
   "B_decisions": 164,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 31,
   "B_unsearched_comparisons": 3508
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

<sub>agentmaco · 커밋 bac3bf50 · 2026-12-08T12:04:19+09:00 → 2026-12-08T12:37:18+09:00</sub>
