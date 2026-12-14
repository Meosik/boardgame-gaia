# 190-burnfloor-hhpi-seed2-one-game — 완료

사용자 12-14 「ㄱ ㄴ 시드 한판」(E726 → E727): 189와 같은 스펙(188 스펙 + owner_bans burn_floor · hh_pi_r4) · 다른 시드 quartet-c-75715, 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 주 — 소각 수(좌석별, R1) 189 3회 · 188 8회 대비, 하드쉬 할라 의회 라운드와 R4 의회 후보가 fed_up_cap(연방 건물 업그레이드 교역소 → 연구소만)에 막혔는지(E727: 189 R4 step 154의 의회 후보 -9,8은 연방 안 교역소라 가지치기 E362에 막혀 hh_pi_r4 무작동) ③ 작동 — burn_floor · hh_pi_r4 switch_hits ④ 부작용 — 네 좌석 첫 연방 R3 이하(189 4/4), 연방 합(189 9) ⑤ 1–3R 충전(charge_rounds.py --games) 참고. 한 판이라 일반화하지 않음. 예상 ≈15–30분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-190-burnfloor-hhpi-seed2-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-190-burnfloor-hhpi-seed2-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 111, "1": 73, "2": 57, "3": 91}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 6 / 0 | 0 / 0 | 20 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 27 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 23 |
| Xenos | 0 | — | — | 0 | 0 | 4 / 0 | 0 / 0 | 29 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 10 / 0 | 0 / 0 | 49 / 50 |

pair-000/game-0-A02 step 137 R3 seat 3 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore1 credits0 knowledge6 qic0
pair-000/game-0-A02 step 150 R3 seat 0 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 4VP+4kn']; held ore0 credits5 knowledge6 qic0
pair-000/game-0-A02 step 194 R4 seat 0 Xenos: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Rebellion:LF 4VP+4kn', 'TFMars:LF 12VP', 'Twilight:LF mine any range']; held ore1 credits13 knowledge7 qic0
pair-000/game-0-A02 step 234 R5 seat 3 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore1 credits0 knowledge4 qic0
pair-000/game-0-A02 step 269 R6 seat 0 Xenos: took Rebellion:LF 4VP+4kn; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP', 'Twilight:LF mine any range']; held ore6 credits22 knowledge8 qic0
pair-000/game-0-A02 step 288 R6 seat 1 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Twilight:LF mine any range']; held ore2 credits6 knowledge0 qic0
pair-000/game-0-A02 step 297 R6 seat 1 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Twilight:LF mine any range']; held ore0 credits5 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           0 in 1 seat-games: 
HadschHallas    2 in 1 seat-games: 7VP+6cr 2, TFMars:LF 12VP [2], 8VP+2pw [2], 8VP+1QIC [2], 12VP [2], 7VP+2ore [2], 6VP+2kn [2]
Terrans         2 in 1 seat-games: 12VP 2, 8VP+2pw [2], 6VP+2kn [2], 8VP+1QIC [2], 7VP+2ore [2], Twilight:LF mine any range [2]
Xenos           3 in 1 seat-games: 7VP+6cr 1 [1], 8VP+2pw 1 [2], Rebellion:LF 4VP+4kn 1 [2], 8VP+1QIC [3], 12VP [3], 7VP+2ore [3], 6VP+2kn [3], TFMars:LF 12VP [2], Twilight:LF mine any range [2]

by round
Ambas         
HadschHallas  R3: 7VP+6cr 1  R5: 7VP+6cr 1
Terrans       R6: 12VP 2
Xenos         R3: 7VP+6cr 1  R4: 8VP+2pw 1  R6: Rebellion:LF 4VP+4kn 1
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
   "A_decisions": 64,
   "A_fallback_timeouts": 6,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 20,
   "A_unsearched_comparisons": 2051,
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
   "B_decisions": 66,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 27,
   "B_unsearched_comparisons": 2756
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
   "B_decisions": 82,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 23,
   "B_unsearched_comparisons": 2955
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 87,
   "A_fallback_timeouts": 4,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 29,
   "A_unsearched_comparisons": 16576,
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
   "A_decisions": 151,
   "A_fallback_timeouts": 10,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 49,
   "A_unsearched_comparisons": 18627,
   "B_decisions": 148,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 50,
   "B_unsearched_comparisons": 5711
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

<sub>agentmaco · 커밋 27b23bb2 · 2026-12-14T23:23:09+09:00 → 2026-12-15T00:38:48+09:00</sub>
