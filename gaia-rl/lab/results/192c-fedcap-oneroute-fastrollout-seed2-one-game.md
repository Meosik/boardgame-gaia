# 192c-fedcap-oneroute-fastrollout-seed2-one-game — 완료

사용자 12-15 「추천대로 해.」(E743 뒤 제안): 192b와 같은 스펙 · 시드 quartet-c-75715 · 엔진 GAIA_FEDERATION_SATELLITE_CAP=4,5 + GAIA_FEDERATION_ONE_ROUTE=1, 단 스위치 fast_rollout(E742 = own3 모든 라운드 + solo_rollout + reuse_dup) 추가 — 차이는 이 스위치 하나. 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록, 192b와 비교): ① 건강 — 완주, 오류 · 타임아웃 0, 폴백 수 · 최대 결정 초 · 60초 상한 결정 수(lab/scratch_192_cap60.py 방식) · 결정 시간 평균/중앙값, 결정 수 ② 작동 — switch_hits solo_rollout · reuse_dup · own3 ③ 부작용 — 좌석별 연방 수 · 첫 연방 라운드 · 첫 연방 R3 이하 수, 소각 수, 하드쉬 할라 의회 라운드 ④ 1–3R 충전(charge_rounds.py --games) 참고, 192b와 갈리는 첫 결정. 한 판이라 일반화하지 않음. 192b 뒤 실행(이름 순). 예상 ≈60분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-192c-fedcap-oneroute-fastrollout-seed2-one-game-engine/gaia_rl/__init__.py 565f77ff64290ca5573191b9e635da3f9837ca6e1ef50f8fed411feea37eca64
{"game": "runs/lab-192c-fedcap-oneroute-fastrollout-seed2-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 88, "1": 79, "2": 65, "3": 57}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 21 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 17 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 21 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 21 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 42 / 38 |

pair-000/game-0-A02 step 108 R2 seat 3 HadschHallas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'TFMars:LF 12VP']; held ore0 credits6 knowledge3 qic0
pair-000/game-0-A02 step 159 R3 seat 2 Ambas: took Rebellion:LF 4VP+4kn; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore1 credits0 knowledge0 qic0
pair-000/game-0-A02 step 192 R4 seat 1 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Twilight:LF mine any range']; held ore0 credits9 knowledge4 qic0
pair-000/game-0-A02 step 199 R4 seat 0 Xenos: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Twilight:LF mine any range']; held ore1 credits3 knowledge6 qic0
pair-000/game-0-A02 step 284 R6 seat 1 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Eclipse:LF mine 3 steps', 'Twilight:LF mine any range']; held ore1 credits30 knowledge1 qic0
pair-000/game-0-A02 step 288 R6 seat 0 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', 'TFMars:LF 12VP']; held ore0 credits10 knowledge5 qic1
pair-000/game-0-A02 step 297 R6 seat 2 Ambas: took TFMars:LF 12VP; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC']; held ore4 credits1 knowledge0 qic0
pair-000/game-0-A02 step 303 R6 seat 3 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC']; held ore9 credits0 knowledge0 qic1
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: Rebellion:LF 4VP+4kn 1, TFMars:LF 12VP 1 [1], 6VP+2kn [2], 7VP+6cr [2], 8VP+1QIC [2], 12VP [2], 7VP+2ore [2], 8VP+2pw [1]
HadschHallas    2 in 1 seat-games: 8VP+2pw 1, 7VP+6cr 1 [1], 6VP+2kn [2], 8VP+1QIC [2], 12VP [2], 7VP+2ore [2], TFMars:LF 12VP [1]
Terrans         2 in 1 seat-games: 8VP+1QIC 1 [1], 12VP 1 [1], 6VP+2kn [2], 7VP+6cr [2], Twilight:LF mine any range [2], 7VP+2ore [2], 8VP+2pw [1], Eclipse:LF mine 3 steps [1]
Xenos           2 in 1 seat-games: 8VP+2pw 1, 7VP+6cr 1 [1], 6VP+2kn [2], 8VP+1QIC [2], 12VP [2], 7VP+2ore [2], Twilight:LF mine any range [1], TFMars:LF 12VP [1]

by round
Ambas         R3: Rebellion:LF 4VP+4kn 1  R6: TFMars:LF 12VP 1
HadschHallas  R2: 8VP+2pw 1  R6: 7VP+6cr 1
Terrans       R4: 8VP+1QIC 1  R6: 12VP 1
Xenos         R4: 8VP+2pw 1  R6: 7VP+6cr 1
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
   "A_decisions": 84,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 21,
   "A_unsearched_comparisons": 2098,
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
   "B_decisions": 72,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 17,
   "B_unsearched_comparisons": 1956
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
   "B_decisions": 79,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 21,
   "B_unsearched_comparisons": 2587
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 84,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 21,
   "A_unsearched_comparisons": 3772,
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
   "A_decisions": 168,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 42,
   "A_unsearched_comparisons": 5870,
   "B_decisions": 151,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 38,
   "B_unsearched_comparisons": 4543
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

<sub>agentmaco · 커밋 59072640 · 2026-12-15T23:15:50+09:00 → 2026-12-15T23:21:43+09:00</sub>
