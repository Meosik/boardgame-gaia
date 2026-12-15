# 192e-formedmine-all-seed2-one-game — 완료

봇 12-16 E749 · E750 (사용자 「그렇게 해」): 192d와 같은 스펙 · 시드 quartet-c-75715 · 엔진 플래그, 바뀐 것은 코드 — formed_mine 모든 종족, fed_by_r3 · prefilter가 포밍 행성 광산을 막지 않음, fed_by_r3는 계획 수가 하나도 합법이 아니면 건설을 막지 않음, 연방 계획 포머 수에 배치된 포머 제외, proto_tf(테라포밍 0이면 원시행성 금지). 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록, 192d와 비교): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0, 최대 결정 초(192d 15.0) ② 포밍 → 광산 지연(scratch_formed_delay.py, 192d 테란 0,3 R1 → R5), 첫 연방 R3 이하(192d 3/4, 테란 R4), 좌석별 연방 수(192d 2 · 2 · 1 · 3 = 8), 원시행성 광산 수(테라포밍 0일 때 0이어야 함) ③ 1–3R 충전 참고(192d 266 · 94 · 126 · 127), 192d와 갈리는 첫 결정. 한 판이라 일반화 안 함. 예상 ≈5–10분, 제한 1시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192e-formedmine-all-seed2-one-game-engine/gaia_rl/__init__.py 565f77ff64290ca5573191b9e635da3f9837ca6e1ef50f8fed411feea37eca64
{"game": "runs/lab-192e-formedmine-all-seed2-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 132, "1": 87, "2": 26, "3": 72}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 18 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 17 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 22 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 20 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 38 / 39 |

pair-000/game-0-A02 step 122 R3 seat 3 HadschHallas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'TFMars:LF 12VP']; held ore6 credits0 knowledge6 qic0
pair-000/game-0-A02 step 130 R3 seat 2 Ambas: took Rebellion:LF 4VP+4kn; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore4 credits0 knowledge0 qic1
pair-000/game-0-A02 step 145 R3 seat 1 Terrans: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC']; held ore0 credits4 knowledge0 qic1
pair-000/game-0-A02 step 157 R3 seat 0 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', 'TFMars:LF 12VP']; held ore4 credits2 knowledge3 qic0
pair-000/game-0-A02 step 265 R5 seat 0 Xenos: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', 'TFMars:LF 12VP']; held ore1 credits10 knowledge0 qic1
pair-000/game-0-A02 step 286 R6 seat 3 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', 'TFMars:LF 12VP']; held ore10 credits0 knowledge7 qic0
pair-000/game-0-A02 step 303 R6 seat 0 Xenos: took TFMars:LF 12VP; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC']; held ore7 credits17 knowledge6 qic0
pair-000/game-0-A02 step 325 R6 seat 1 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC']; held ore2 credits0 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           1 in 1 seat-games: Rebellion:LF 4VP+4kn 1, 8VP+1QIC [1], 12VP [1], 8VP+2pw [1], 7VP+2ore [1], 7VP+6cr [1], 6VP+2kn [1]
HadschHallas    2 in 1 seat-games: 8VP+2pw 1, 7VP+6cr 1 [1], 8VP+1QIC [2], 12VP [2], 7VP+2ore [2], TFMars:LF 12VP [2], 6VP+2kn [2]
Terrans         2 in 1 seat-games: 8VP+2pw 1, 12VP 1 [1], 8VP+1QIC [2], 7VP+2ore [2], 7VP+6cr [2], 6VP+2kn [2]
Xenos           3 in 1 seat-games: 7VP+6cr 1 [2], 7VP+2ore 1 [2], TFMars:LF 12VP 1 [2], 8VP+1QIC [3], 12VP [3], 6VP+2kn [3]

by round
Ambas         R3: Rebellion:LF 4VP+4kn 1
HadschHallas  R3: 8VP+2pw 1  R6: 7VP+6cr 1
Terrans       R3: 8VP+2pw 1  R6: 12VP 1
Xenos         R3: 7VP+6cr 1  R5: 7VP+2ore 1  R6: TFMars:LF 12VP 1
```

지표

```json
{
 "factions": {
  "Ambas": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 72,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 18,
   "A_unsearched_comparisons": 1654,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "HadschHallas": {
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
   "B_decisions": 75,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 17,
   "B_unsearched_comparisons": 1763
  },
  "Terrans": {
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
   "B_decisions": 89,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 22,
   "B_unsearched_comparisons": 3104
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 103,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 20,
   "A_unsearched_comparisons": 2473,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 175,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 38,
   "A_unsearched_comparisons": 4127,
   "B_decisions": 164,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 39,
   "B_unsearched_comparisons": 4867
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

<sub>agentmaco · 커밋 16c8228d · 2026-12-16T00:21:45+09:00 → 2026-12-16T00:27:10+09:00</sub>
