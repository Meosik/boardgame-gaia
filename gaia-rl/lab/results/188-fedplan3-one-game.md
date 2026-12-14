# 188-fedplan3-one-game — 완료

사용자 12-14 「ㄱ ㄴ.」(E721 → E722): 187 재실행 + c81806f(fed_by_r3 창 안(1–3R 첫 연방 전) fed_plan_goals가 그룹 전력 4가 아니라 3부터 계획을 냄 — 187 엠바스는 R3 step 132까지 최대 그룹 전력 3이라 계획 없음 → 금지 무작동, R3 아카데미를 그룹 밖 -5,-2에 짓고 첫 연방 R4). 187과 같은 스펙 · 시드 quartet-c-79300, 1판 6R, 관찰 · 판정 없음. 읽을 것(사전 등록): ① 건강 — 완주, 오류 · 타임아웃 · 폴백 0 ② 주 — 엠바스 첫 연방이 R3 이하인가(187 R4), 네 좌석 첫 연방 라운드 · 연방 수(187: 2 · 3 · 3 · 2, R3 이하 3/4) · 3연방 좌석(187 2/4) ③ 작동 — 엠바스 R2–R3 fed_by_r3 switch_hits(187: 1행), R2부터 그룹 밖 건물 수가 막혔나 ④ 부작용 — R1–3 큰 건물 · 유물, 다른 세 좌석 첫 연방이 늦어지지 않았나 ⑤ 1–3라운드 충전(charge_rounds.py --games) 187(142 · 156 · 180 · 223) 대비 참고. 한 판이라 일반화하지 않음. 예상 ≈40분, 제한 2시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-188-fedplan3-one-game-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-188-fedplan3-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 101, "1": 76, "2": 109, "3": 108}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Ambas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| HadschHallas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 16 |
| Terrans | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 19 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 19 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 35 / 35 |

pair-000/game-0-A02 step 103 R2 seat 0 Ambas: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF 8VP+8cr', 'Twilight:LF 4VP+2ore1QIC']; held ore1 credits1 knowledge0 qic0
pair-000/game-0-A02 step 121 R3 seat 2 Xenos: took Eclipse:LF 8VP+8cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 7VP+2pw3']; held ore1 credits8 knowledge1 qic0
pair-000/game-0-A02 step 122 R3 seat 1 HadschHallas: took Rebellion:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore2 credits0 knowledge6 qic1
pair-000/game-0-A02 step 146 R3 seat 3 Terrans: took Twilight:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits0 knowledge0 qic0
pair-000/game-0-A02 step 190 R4 seat 0 Ambas: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC']; held ore3 credits9 knowledge0 qic1
pair-000/game-0-A02 step 191 R4 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore0 credits1 knowledge7 qic4
pair-000/game-0-A02 step 253 R5 seat 2 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore5 credits6 knowledge6 qic1
pair-000/game-0-A02 step 270 R5 seat 1 HadschHallas: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 4VP+4kn']; held ore0 credits0 knowledge1 qic0
pair-000/game-0-A02 step 289 R5 seat 3 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+2pw']; held ore3 credits2 knowledge4 qic3
pair-000/game-0-A02 step 348 R6 seat 3 Terrans: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore1 credits10 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 1 seat-games: 8VP+1QIC 1 [1], 8VP+2pw 1 [1], 7VP+2ore [2], 7VP+6cr [2], 6VP+2kn [2], 12VP [2], Eclipse:LF 8VP+8cr [1], Twilight:LF 4VP+2ore1QIC [1]
HadschHallas    2 in 1 seat-games: Rebellion:LF 7VP+2pw3 1, 7VP+6cr 1 [1], 7VP+2ore [2], 8VP+1QIC [2], 6VP+2kn [2], 8VP+2pw [2], TFMars:LF 4VP+4kn [2], 12VP [2]
Terrans         3 in 1 seat-games: Twilight:LF 4VP+2ore1QIC 1, 8VP+1QIC 1 [2], 12VP 1 [2], 6VP+2kn [3], 8VP+2pw [3], 7VP+2ore [3], 7VP+6cr [1]
Xenos           3 in 1 seat-games: 7VP+6cr 2 [1], Eclipse:LF 8VP+8cr 1, 7VP+2ore [3], 8VP+1QIC [3], 6VP+2kn [3], 8VP+2pw [3], 12VP [3], Rebellion:LF 7VP+2pw3 [1], TFMars:LF 4VP+4kn [1]

by round
Ambas         R2: 8VP+1QIC 1  R4: 8VP+2pw 1
HadschHallas  R3: Rebellion:LF 7VP+2pw3 1  R5: 7VP+6cr 1
Terrans       R3: Twilight:LF 4VP+2ore1QIC 1  R5: 8VP+1QIC 1  R6: 12VP 1
Xenos         R3: Eclipse:LF 8VP+8cr 1  R4: 7VP+6cr 1  R5: 7VP+6cr 1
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
   "A_decisions": 88,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1531,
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
   "B_unsearched_decisions": 16,
   "B_unsearched_comparisons": 1861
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
   "B_decisions": 111,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 19,
   "B_unsearched_comparisons": 2346
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 87,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 2746,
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
   "A_unsearched_decisions": 35,
   "A_unsearched_comparisons": 4277,
   "B_decisions": 183,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 35,
   "B_unsearched_comparisons": 4207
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

<sub>agentmaco · 커밋 ce399267 · 2026-12-14T14:55:53+09:00 → 2026-12-14T15:11:21+09:00</sub>
