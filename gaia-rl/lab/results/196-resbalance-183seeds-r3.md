# 196-resbalance-183seeds-r3 — 완료

사용자(2026-12-16 「자료에 기반해서 자원 밸런스를 맞출 수 있도록 해봐」, E783): 관찰, A/B 아님. 195와 같은 스펙 · 12시드 × 1판 · 3R 멈춤 + resource_balance(4fa7c79, B1-1 광석:돈 1:1.8 — 보유 돈은 1.8 × (광석 + 다음 수입 광석)까지만 가치). 195와 짝으로 읽음. 읽을 것(사전 등록): ① 건강 — 완주 12/12, 오류 · 타임아웃 · 폴백 0, 최대 결정 초 ② R1–R3 패스 때 돈 > 1.8 × (광석 + 광석 수입) 좌석-라운드 수(195 대비 줄어야) · 광석→돈 전환 수 · 파워 행동 7돈 대 2광석 선택 수 ③ 첫 연방 R3 이하 좌석 수 / 48(195 대비) ④ 1–3R 충전 참고. 한계: 1판씩, 195와 분기 잡음. 예상 ≈10분, 제한 3시간.

종료 코드 0

```
pair-011/game-0-A03 step 121 R3 seat 3 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'TFMars:LF 12VP']; held ore3 credits3 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           1 in 2 seat-games: 8VP+1QIC 1, 6VP+2kn [1], 12VP [1], Twilight:LF 4VP+2ore1QIC [1], Eclipse:LF 8VP+8cr [1], 8VP+2pw [1], 7VP+6cr [1], Rebellion:LF 7VP+2pw3 [1], 7VP+2ore [1]
BalTaks         1 in 2 seat-games: 8VP+1QIC 1, 6VP+2kn [1], 12VP [1], Twilight:LF 12VP [1], 8VP+2pw [1], 7VP+6cr [1], 7VP+2ore [1]
Bescods         2 in 2 seat-games: Rebellion:LF 7VP+2pw3 1, Rebellion:LF tech tile 1, 6VP+2kn [2], 12VP [2], 8VP+2pw [2], 8VP+1QIC [2], 7VP+6cr [2], 7VP+2ore [2], Twilight:LF 4VP+2ore1QIC [1]
Darkanians      1 in 2 seat-games: 8VP+1QIC 1, 6VP+2kn [1], Eclipse:LF mine 3 steps [1], 12VP [1], 8VP+2pw [1], 7VP+6cr [1], 7VP+2ore [1]
Firaks          0 in 2 seat-games: 
Geodens         2 in 4 seat-games: Rebellion:LF 4VP+2ore1QIC 1, 8VP+1QIC 1 [1], 6VP+2kn [2], 12VP [2], 8VP+2pw [2], 7VP+6cr [2], 7VP+2ore [2]
Gleens          1 in 2 seat-games: TFMars:LF 4VP+4kn 1, 6VP+2kn [1], 12VP [1], 8VP+2pw [1], 8VP+1QIC [1], 7VP+6cr [1], 7VP+2ore [1]
HadschHallas    1 in 2 seat-games: Rebellion:LF 7VP+2pw3 1, 6VP+2kn [1], 12VP [1], Twilight:LF 4VP+2ore1QIC [1], 8VP+2pw [1], 8VP+1QIC [1], 7VP+6cr [1], TFMars:LF 4VP+4kn [1], 7VP+2ore [1]
Itars           1 in 2 seat-games: Twilight:LF 4VP+2ore1QIC 1, 6VP+2kn [1], 12VP [1], 8VP+2pw [1], 8VP+1QIC [1], 7VP+6cr [1], 7VP+2ore [1]
Ivits           2 in 2 seat-games: 8VP+1QIC 2, 6VP+2kn [2], 12VP [2], 8VP+2pw [2], 7VP+6cr [2], 7VP+2ore [2], Eclipse:LF 4VP+4kn [1]
Lantids         1 in 2 seat-games: 8VP+1QIC 1, 6VP+2kn [1], 12VP [1], Rebellion:LF 8VP+8cr [1], 8VP+2pw [1], 7VP+6cr [1], 7VP+2ore [1]
Moweyds         2 in 2 seat-games: TFMars:LF tech tile 1, 8VP+1QIC 1 [1], 6VP+2kn [2], 12VP [2], 8VP+2pw [2], 7VP+6cr [2], 7VP+2ore [2], TFMars:LF 12VP [1], Rebellion:LF mine any range [1]
Nevlas          1 in 2 seat-games: Twilight:LF 4VP+2ore1QIC 1, 6VP+2kn [1], 12VP [1], Rebellion:LF 8VP+8cr [1], 8VP+2pw [1], 8VP+1QIC [1], 7VP+6cr [1], 7VP+2ore [1]
SpaceGiants     2 in 2 seat-games: 8VP+1QIC 2, 6VP+2kn [2], 12VP [2], 8VP+2pw [2], 7VP+6cr [2], 7VP+2ore [2], Eclipse:LF 12VP [1]
Taklons         1 in 4 seat-games: 7VP+2ore 1, 6VP+2kn [1], 12VP [1], 8VP+2pw [1], 8VP+1QIC [1], 7VP+6cr [1]
Terrans         4 in 6 seat-games: 8VP+1QIC 2 [2], Eclipse:LF 8VP+8cr 1, Rebellion:LF 7VP+2pw3 1, 6VP+2kn [4], 12VP [4], 8VP+2pw [4], 7VP+6cr [4], 7VP+2ore [4], Eclipse:LF mine 3 steps [1], Twilight:LF mine 3 steps [1], TFMars:LF 12VP [1]
Tinkeroids      2 in 2 seat-games: Eclipse:LF 4VP+4kn 1, Eclipse:LF 4VP+2ore1QIC 1, 6VP+2kn [2], 12VP [2], 8VP+2pw [2], 8VP+1QIC [2], 7VP+6cr [2], 7VP+2ore [2]
Xenos           4 in 6 seat-games: 7VP+2ore 2 [2], Rebellion:LF 8VP+8cr 1, Eclipse:LF 7VP+2pw3 1, 6VP+2kn [4], 12VP [4], 8VP+2pw [4], 8VP+1QIC [4], 7VP+6cr [4], Rebellion:LF 4VP+4kn [1], TFMars:LF 7VP+2pw3 [1], Rebellion:LF 7VP+2pw3 [1]

by round
Ambas         R2: 8VP+1QIC 1
BalTaks       R3: 8VP+1QIC 1
Bescods       R1: Rebellion:LF tech tile 1  R2: Rebellion:LF 7VP+2pw3 1
Darkanians    R3: 8VP+1QIC 1
Firaks        
Geodens       R3: 8VP+1QIC 1, Rebellion:LF 4VP+2ore1QIC 1
Gleens        R2: TFMars:LF 4VP+4kn 1
HadschHallas  R3: Rebellion:LF 7VP+2pw3 1
Itars         R3: Twilight:LF 4VP+2ore1QIC 1
Ivits         R1: 8VP+1QIC 2
Lantids       R3: 8VP+1QIC 1
Moweyds       R2: TFMars:LF tech tile 1  R3: 8VP+1QIC 1
Nevlas        R3: Twilight:LF 4VP+2ore1QIC 1
SpaceGiants   R2: 8VP+1QIC 2
Taklons       R3: 7VP+2ore 1
Terrans       R3: 8VP+1QIC 2, Eclipse:LF 8VP+8cr 1, Rebellion:LF 7VP+2pw3 1
Tinkeroids    R1: Eclipse:LF 4VP+4kn 1  R2: Eclipse:LF 4VP+2ore1QIC 1
Xenos         R2: 7VP+2ore 1, Eclipse:LF 7VP+2pw3 1  R3: 7VP+2ore 1, Rebellion:LF 8VP+8cr 1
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
   "A_decisions": 39,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 902,
   "B_decisions": 33,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 10,
   "B_unsearched_comparisons": 986
  },
  "BalTaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 42,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 854,
   "B_decisions": 19,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 7,
   "B_unsearched_comparisons": 655
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 37,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 12,
   "A_unsearched_comparisons": 1176,
   "B_decisions": 34,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 920
  },
  "Darkanians": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 17,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 8,
   "A_unsearched_comparisons": 868,
   "B_decisions": 26,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 850
  },
  "Firaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 33,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 988,
   "B_decisions": 25,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 8,
   "B_unsearched_comparisons": 827
  },
  "Geodens": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 36,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 10,
   "A_unsearched_comparisons": 1030,
   "B_decisions": 112,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 34,
   "B_unsearched_comparisons": 3332
  },
  "Gleens": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 66,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1684,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0

```

<sub>agentmaco · 커밋 01f4c8fe · 2026-12-16T08:38:33+09:00 → 2026-12-16T08:46:16+09:00</sub>
