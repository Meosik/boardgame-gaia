# 187-fedbyr3-one-game — 완료

사용자 12-14 「첫 연방 무조건 3라운드 이전. 그러고 한판 돌려」(E720): 186 스펙 + owner_bans 4 artifact_refill(E719) · 5 fed_by_r3(E720, 1f969c8; 1–3R 첫 연방 전 상한 안 합법 연방은 바로 결성, R2부터 연방 계획 밖 건물 수 · 유물 · 계획 수 남았을 때 패스 금지). 186과 같은 시드 quartet-c-79300, 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 주 — 좌석별 첫 연방 라운드(federation_token_counts): 네 좌석 모두 R3 이하인가, 연방 수 · 3연방 좌석 수 186(2 · 2 · 3 · 1) 대비 ③ 부작용 — R1–3 큰 건물(upgrade_counts --rounds 1-3, 186 대비: 엠바스 · 하드쉬 할라 R3 아카데미가 186 재생에서 막혔음) · 유물 수 ④ 1–3라운드 충전(charge_rounds.py) 186 대비 참고 ⑤ 배치 기록 place_rules_split이 로그에 남는지(dae2a7f). 한 판이라 일반화하지 않음. 예상 ≈15–30분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-187-fedbyr3-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-187-fedbyr3-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 116, "1": 100, "2": 109, "3": 107}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 27 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 22 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 22 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 49 / 42 |

pair-000/game-0-A02 step 140 R3 seat 1 HadschHallas: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn', 'Twilight:LF 4VP+2ore1QIC']; held ore4 credits0 knowledge4 qic0
pair-000/game-0-A02 step 142 R3 seat 2 Xenos: took Eclipse:LF 8VP+8cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF 4VP+2ore1QIC']; held ore0 credits5 knowledge3 qic3
pair-000/game-0-A02 step 156 R3 seat 3 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore3 credits4 knowledge0 qic0
pair-000/game-0-A02 step 231 R4 seat 0 Ambas: took Twilight:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits5 knowledge1 qic1
pair-000/game-0-A02 step 239 R4 seat 0 Ambas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC']; held ore0 credits0 knowledge1 qic1
pair-000/game-0-A02 step 257 R5 seat 2 Xenos: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore2 credits11 knowledge3 qic1
pair-000/game-0-A02 step 259 R5 seat 1 HadschHallas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'TFMars:LF 4VP+4kn']; held ore3 credits9 knowledge6 qic0
pair-000/game-0-A02 step 332 R6 seat 1 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore9 credits1 knowledge12 qic0
pair-000/game-0-A02 step 336 R6 seat 2 Xenos: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore6 credits18 knowledge4 qic1
pair-000/game-0-A02 step 356 R6 seat 3 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits1 knowledge6 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: Twilight:LF 4VP+2ore1QIC 1, 8VP+2pw 1 [1], 7VP+6cr [2], 7VP+2ore [2], 6VP+2kn [2], 8VP+1QIC [2], 12VP [2]
HadschHallas    3 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 8VP+2pw 1 [2], 7VP+6cr 1 [2], TFMars:LF 4VP+4kn [3], 7VP+2ore [3], 6VP+2kn [3], 8VP+1QIC [3], 12VP [3], Twilight:LF 4VP+2ore1QIC [1]
Terrans         2 in 1 seat-games: 8VP+1QIC 1 [1], 12VP 1 [1], 7VP+6cr [2], 8VP+2pw [2], 7VP+2ore [2], 6VP+2kn [2]
Xenos           3 in 1 seat-games: Eclipse:LF 8VP+8cr 1, 7VP+2ore 1 [2], 12VP 1 [2], 7VP+6cr [3], 8VP+2pw [3], 6VP+2kn [3], 8VP+1QIC [3], Twilight:LF 4VP+2ore1QIC [1]

by round
Ambas         R4: 8VP+2pw 1, Twilight:LF 4VP+2ore1QIC 1
HadschHallas  R3: Rebellion:LF 7VP+2pw3 1  R5: 8VP+2pw 1  R6: 7VP+6cr 1
Terrans       R3: 8VP+1QIC 1  R6: 12VP 1
Xenos         R3: Eclipse:LF 8VP+8cr 1  R5: 7VP+2ore 1  R6: 12VP 1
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
   "A_decisions": 93,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 27,
   "A_unsearched_comparisons": 2751,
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
   "B_decisions": 82,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 22,
   "B_unsearched_comparisons": 2723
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
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 2330
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 101,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 22,
   "A_unsearched_comparisons": 4389,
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
   "A_decisions": 194,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 49,
   "A_unsearched_comparisons": 7140,
   "B_decisions": 182,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 42,
   "B_unsearched_comparisons": 5053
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

<sub>agentmaco · 커밋 5d110192 · 2026-12-14T14:07:07+09:00 → 2026-12-14T14:45:47+09:00</sub>
