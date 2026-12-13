# 185b-place-order-one-game — 완료

사용자 「한판 돌려」(12-14): 배치 순서 변경 뒤 한 판 — 상대 인접 → 갇히지 않기(확장 여지 ≥3, 함선 안 셈) → 종족 조건(옛 필수, 이제 선호) → 종족 선호 → 확장 여지 + 함선 합 → 함선 동점. 185와 같은 시드 quartet-c-79300 · 같은 스펙, 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 주 — 좌석별 시작 자리와 place_rules_key를 185와 나란히(바뀐 좌석, 어느 단계가 갈랐는지) ③ 좌석별 함선 입장 라운드 · 함선 행동 횟수 185 대비 ④ 1–3라운드 충전(charge_rounds.py) 185 대비 참고. 한 판이라 일반화하지 않음. 예상 ≈15–30분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-185b-place-order-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-185b-place-order-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 110, "1": 112, "2": 102, "3": 111}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 22 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 19 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 20 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 36 / 41 |

pair-000/game-0-A02 step 151 R3 seat 1 HadschHallas: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn', 'Twilight:LF 4VP+2ore1QIC']; held ore0 credits0 knowledge4 qic0
pair-000/game-0-A02 step 159 R3 seat 3 Terrans: took Eclipse:LF 8VP+8cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore1 credits7 knowledge1 qic0
pair-000/game-0-A02 step 177 R4 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Twilight:LF 4VP+2ore1QIC']; held ore3 credits6 knowledge5 qic1
pair-000/game-0-A02 step 207 R4 seat 1 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn', 'Twilight:LF 4VP+2ore1QIC']; held ore1 credits7 knowledge0 qic0
pair-000/game-0-A02 step 211 R4 seat 0 Ambas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Twilight:LF 4VP+2ore1QIC']; held ore0 credits2 knowledge1 qic1
pair-000/game-0-A02 step 261 R5 seat 2 Xenos: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Twilight:LF 4VP+2ore1QIC']; held ore0 credits4 knowledge5 qic1
pair-000/game-0-A02 step 314 R6 seat 2 Xenos: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF 4VP+2ore1QIC']; held ore4 credits13 knowledge5 qic0
pair-000/game-0-A02 step 324 R6 seat 0 Ambas: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF 4VP+2ore1QIC']; held ore0 credits1 knowledge12 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: 8VP+2pw 1 [1], 12VP 1 [1], 7VP+2ore [2], 7VP+6cr [2], 8VP+1QIC [2], 6VP+2kn [2], Twilight:LF 4VP+2ore1QIC [2]
HadschHallas    2 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 7VP+6cr 1 [1], 7VP+2ore [2], 12VP [2], 8VP+2pw [2], 8VP+1QIC [2], 6VP+2kn [2], TFMars:LF 4VP+4kn [2], Twilight:LF 4VP+2ore1QIC [2]
Terrans         1 in 1 seat-games: Eclipse:LF 8VP+8cr 1, 7VP+2ore [1], 12VP [1], 7VP+6cr [1], 8VP+2pw [1], 8VP+1QIC [1], 6VP+2kn [1]
Xenos           3 in 1 seat-games: 7VP+6cr 1 [2], 8VP+2pw 1 [2], 12VP 1 [2], 7VP+2ore [3], 8VP+1QIC [3], 6VP+2kn [3], Twilight:LF 4VP+2ore1QIC [3]

by round
Ambas         R4: 8VP+2pw 1  R6: 12VP 1
HadschHallas  R3: Rebellion:LF 7VP+2pw3 1  R4: 7VP+6cr 1
Terrans       R3: Eclipse:LF 8VP+8cr 1
Xenos         R4: 7VP+6cr 1  R5: 8VP+2pw 1  R6: 12VP 1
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
   "A_decisions": 90,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1703,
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
   "B_decisions": 85,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 22,
   "B_unsearched_comparisons": 2448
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
   "B_decisions": 100,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 19,
   "B_unsearched_comparisons": 2216
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 96,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 20,
   "A_unsearched_comparisons": 3184,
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
   "A_decisions": 186,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 36,
   "A_unsearched_comparisons": 4887,
   "B_decisions": 185,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 41,
   "B_unsearched_comparisons": 4664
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

<sub>agentmaco · 커밋 a28bf3e5 · 2026-12-14T00:24:01+09:00 → 2026-12-14T00:39:19+09:00</sub>
