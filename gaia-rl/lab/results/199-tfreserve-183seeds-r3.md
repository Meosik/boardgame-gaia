# 199-tfreserve-183seeds-r3 — 완료

사용자(2026-12-16 「그렇게 해.」, E797 · E798): 관찰, A/B 아님. 198 스펙 + owner_bans tf_reserve(1–3R, ore_terraform으로 허용 광산 0인 좌석은 그릇 III를 3 밑으로 떨어뜨리는 파워 행동(1·2테라포밍 제외) · 파워 변환 금지). 183 같은 12시드 × 1판 · 3R, 198과 짝(lab/scratch_198_power.py · scratch_198_check.py에 run 이름만 바꿔). 읽을 것(사전 등록): ① 건강 — 완주 12/12, 오류 · 타임아웃 · 폴백 0 ② switch_hits tf_reserve 수 ③ 막힌 좌석 다음 라운드 첫 차례 그릇 III ≥3 (198: 7/32) — 늘어야 작동 ④ 1–3R 광산(198: 104, 196: 134) — 늘어야 효과 ⑤ 첫 연방 R3 이하 /48(198: 28) — 크게 줄면 부작용. 한계: 1판씩, 분기 잡음 종족별 ±4. 예상 ≈10분, 제한 3시간.

종료 코드 0

```
pair-011/game-0-A03 step 143 R3 seat 0 Xenos: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw']; held ore0 credits1 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 2 seat-games: 8VP+1QIC 2, 7VP+6cr [2], 6VP+2kn [2], 7VP+2ore [2], 12VP [2], 8VP+2pw [2], TFMars:LF 12VP [1], Twilight:LF 4VP+2ore1QIC [1], Eclipse:LF 8VP+8cr [1], Rebellion:LF 7VP+2pw3 [1]
BalTaks         1 in 2 seat-games: Rebellion:LF 7VP+2pw3 1, 7VP+6cr [1], 6VP+2kn [1], 8VP+1QIC [1], 7VP+2ore [1], 12VP [1], 8VP+2pw [1]
Bescods         2 in 2 seat-games: TFMars:LF 8VP+8cr 1, Rebellion:LF tech tile 1, 7VP+6cr [2], 6VP+2kn [2], 8VP+1QIC [2], 7VP+2ore [2], 12VP [2], 8VP+2pw [2], Twilight:LF 4VP+2ore1QIC [1]
Darkanians      2 in 2 seat-games: 8VP+1QIC 1 [1], 7VP+2ore 1 [1], 6VP+2kn [2], 8VP+2pw [2], 12VP [2], 7VP+6cr [2], Rebellion:LF 8VP+8cr [1]
Firaks          1 in 2 seat-games: 8VP+1QIC 1, 7VP+6cr [1], 6VP+2kn [1], 7VP+2ore [1], TFMars:LF tech tile [1], 12VP [1], Eclipse:LF mine any range [1], 8VP+2pw [1]
Geodens         1 in 4 seat-games: 8VP+1QIC 1, 6VP+2kn [1], 8VP+2pw [1], 7VP+2ore [1], 12VP [1], 7VP+6cr [1]
Gleens          1 in 2 seat-games: 8VP+2pw 1, 7VP+6cr [1], 7VP+2ore [1], 6VP+2kn [1], 8VP+1QIC [1], TFMars:LF 4VP+4kn [1], 12VP [1]
HadschHallas    2 in 2 seat-games: 8VP+2pw 1 [1], Rebellion:LF 7VP+2pw3 1, 7VP+6cr [2], 6VP+2kn [2], 8VP+1QIC [2], 7VP+2ore [2], 12VP [2], TFMars:LF 12VP [1], Twilight:LF 4VP+2ore1QIC [1], TFMars:LF 4VP+4kn [1]
Itars           1 in 2 seat-games: 8VP+1QIC 1, 6VP+2kn [1], 8VP+2pw [1], 7VP+2ore [1], 12VP [1], 7VP+6cr [1]
Ivits           2 in 2 seat-games: 7VP+2ore 1 [1], Eclipse:LF 4VP+4kn 1, 6VP+2kn [2], 8VP+2pw [2], 8VP+1QIC [2], 12VP [2], 7VP+6cr [2]
Lantids         1 in 2 seat-games: 7VP+6cr 1, 6VP+2kn [1], 8VP+1QIC [1], 7VP+2ore [1], 12VP [1], Eclipse:LF mine any range [1], 8VP+2pw [1]
Moweyds         0 in 2 seat-games: 
Nevlas          1 in 2 seat-games: 8VP+1QIC 1, 7VP+6cr [1], 6VP+2kn [1], 7VP+2ore [1], 12VP [1], Eclipse:LF mine any range [1], 8VP+2pw [1]
SpaceGiants     2 in 2 seat-games: Eclipse:LF mine 3 steps 1, 8VP+1QIC 1 [1], 7VP+6cr [2], 6VP+2kn [2], 7VP+2ore [2], 12VP [2], 8VP+2pw [2], Twilight:LF 4VP+2ore1QIC [1], Eclipse:LF 12VP [1]
Taklons         1 in 4 seat-games: 8VP+2pw 1, 7VP+6cr [1], Twilight:LF 4VP+2ore1QIC [1], 6VP+2kn [1], 8VP+1QIC [1], 7VP+2ore [1], 12VP [1]
Terrans         4 in 6 seat-games: 8VP+1QIC 2 [2], Rebellion:LF 7VP+2pw3 1, Rebellion:LF tech tile 1, 7VP+6cr [4], 6VP+2kn [4], 7VP+2ore [4], 12VP [4], 8VP+2pw [4], Eclipse:LF mine 3 steps [1], Rebellion:LF 4VP+4kn [1], Twilight:LF mine any range [1], Twilight:LF mine 3 steps [1], TFMars:LF 12VP [1]
Tinkeroids      2 in 2 seat-games: Eclipse:LF 4VP+4kn 1, Eclipse:LF 4VP+2ore1QIC 1, 7VP+6cr [2], 7VP+2ore [2], 6VP+2kn [2], 8VP+1QIC [2], 12VP [2], 8VP+2pw [2]
Xenos           4 in 6 seat-games: Rebellion:LF 4VP+4kn 1, 7VP+2ore 1 [3], Eclipse:LF 7VP+2pw3 1, 7VP+6cr 1 [3], 6VP+2kn [4], 8VP+1QIC [4], 12VP [4], 8VP+2pw [4], Rebellion:LF 7VP+2pw3 [1]

by round
Ambas         R2: 8VP+1QIC 2
BalTaks       R2: Rebellion:LF 7VP+2pw3 1
Bescods       R1: Rebellion:LF tech tile 1  R3: TFMars:LF 8VP+8cr 1
Darkanians    R3: 7VP+2ore 1, 8VP+1QIC 1
Firaks        R3: 8VP+1QIC 1
Geodens       R3: 8VP+1QIC 1
Gleens        R2: 8VP+2pw 1
HadschHallas  R3: 8VP+2pw 1, Rebellion:LF 7VP+2pw3 1
Itars         R2: 8VP+1QIC 1
Ivits         R1: 7VP+2ore 1, Eclipse:LF 4VP+4kn 1
Lantids       R2: 7VP+6cr 1
Moweyds       
Nevlas        R3: 8VP+1QIC 1
SpaceGiants   R2: 8VP+1QIC 1  R3: Eclipse:LF mine 3 steps 1
Taklons       R3: 8VP+2pw 1
Terrans       R3: 8VP+1QIC 2, Rebellion:LF 7VP+2pw3 1, Rebellion:LF tech tile 1
Tinkeroids    R2: Eclipse:LF 4VP+2ore1QIC 1, Eclipse:LF 4VP+4kn 1
Xenos         R2: Eclipse:LF 7VP+2pw3 1, Rebellion:LF 4VP+4kn 1  R3: 7VP+2ore 1, 7VP+6cr 1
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
   "A_decisions": 44,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 869,
   "B_decisions": 30,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 10,
   "B_unsearched_comparisons": 909
  },
  "BalTaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 48,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 12,
   "A_unsearched_comparisons": 1045,
   "B_decisions": 21,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 8,
   "B_unsearched_comparisons": 746
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 40,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 12,
   "A_unsearched_comparisons": 1227,
   "B_decisions": 33,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 877
  },
  "Darkanians": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 23,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 8,
   "A_unsearched_comparisons": 865,
   "B_decisions": 30,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 11,
   "B_unsearched_comparisons": 895
  },
  "Firaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 29,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 889,
   "B_decisions": 34,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 10,
   "B_unsearched_comparisons": 1031
  },
  "Geodens": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 37,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 10,
   "A_unsearched_comparisons": 1030,
   "B_decisions": 96,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 32,
   "B_unsearched_comparisons": 3401
  },
  "Gleens": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 55,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1608,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons"
```

<sub>agentmaco · 커밋 d49641fc · 2026-12-16T15:24:01+09:00 → 2026-12-16T15:32:50+09:00</sub>
