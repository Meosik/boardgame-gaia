# 194-approach-fedadj-183seeds-r3 — 완료

사용자(2026-12-16 「한번 해봐」, E773–E775 ⏩): 관찰, A/B 아님. 새 owner_bans — 연방 건물 5개 상한(1a4bcb4, fed_sat_ok + fed_plan_goals), 11 fed_adjacent(R1–R5 자기 연방 1칸 옆 광산 금지, 예외 없음, 95000f8 · 52fa8bb), 12 approach(R1–R4 상대 2칸 안 건물이 없으면 광산을 상대 쪽으로 좁힘, 52fa8bb). 193과 같은 스펙 · 엔진 플래그 · 12시드 × 1판, 3R 멈춤. 읽을 것(사전 등록): ① 건강 — 완주 12/12, 오류 · 타임아웃 · 폴백 0, 최대 결정 초 ② switch_hits approach · fed_adjacent · fed_sat5(건물 상한 포함) 작동 수 ③ 상대 2칸 안 건물이 없는 좌석 수 R1 끝 · R3 끝(193 대비), R1–R3 새 광산의 상대 최근접 거리(193: 중앙 3, 2칸 이내 47%) ④ 주 지표 첫 연방 R3 이하 좌석 수 / 48(193: 32), 연방 건물 수 분포(6+ 0이어야) ⑤ 1–3R 충전 참고. 한계: 1판씩이라 잡음 큼(193 안에서도 ±2). 예상 ≈10분, 제한 3시간.

종료 코드 0

```
pair-011/game-0-A03 step 105 R3 seat 3 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'TFMars:LF 12VP']; held ore2 credits8 knowledge4 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           0 in 2 seat-games: 
BalTaks         1 in 2 seat-games: 8VP+1QIC 1, 12VP [1], 6VP+2kn [1], 7VP+2ore [1], 7VP+6cr [1], Twilight:LF 12VP [1], 8VP+2pw [1]
Bescods         2 in 2 seat-games: Rebellion:LF 7VP+2pw3 1, Rebellion:LF tech tile 1, 12VP [2], 6VP+2kn [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+1QIC [2], 8VP+2pw [2], Twilight:LF 4VP+2ore1QIC [1]
Darkanians      2 in 2 seat-games: 8VP+1QIC 2, 12VP [2], 6VP+2kn [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2]
Firaks          2 in 2 seat-games: 8VP+1QIC 2, 12VP [2], 6VP+2kn [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], TFMars:LF mine any range [1]
Geodens         0 in 4 seat-games: 
Gleens          1 in 2 seat-games: TFMars:LF 4VP+4kn 1, 12VP [1], 6VP+2kn [1], 7VP+2ore [1], 7VP+6cr [1], 8VP+1QIC [1], 8VP+2pw [1]
HadschHallas    2 in 2 seat-games: 8VP+2pw 1 [1], 7VP+6cr 1 [1], 12VP [2], 6VP+2kn [2], 7VP+2ore [2], 8VP+1QIC [2], TFMars:LF 12VP [1], Rebellion:LF 7VP+2pw3 [1], TFMars:LF 4VP+4kn [1]
Itars           0 in 2 seat-games: 
Ivits           2 in 2 seat-games: 8VP+1QIC 2, 12VP [2], 6VP+2kn [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], Eclipse:LF 4VP+4kn [1]
Lantids         2 in 2 seat-games: Rebellion:LF 8VP+8cr 1, Eclipse:LF 4VP+4kn 1, 12VP [2], 6VP+2kn [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], 8VP+1QIC [1], TFMars:LF mine any range [1]
Moweyds         2 in 2 seat-games: TFMars:LF tech tile 1, 8VP+1QIC 1 [1], 12VP [2], 6VP+2kn [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], TFMars:LF 12VP [1]
Nevlas          0 in 2 seat-games: 
SpaceGiants     2 in 2 seat-games: 8VP+1QIC 2, 12VP [2], 6VP+2kn [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], Eclipse:LF 12VP [1]
Taklons         0 in 4 seat-games: 
Terrans         4 in 6 seat-games: Eclipse:LF 8VP+8cr 1, 8VP+2pw 1 [3], Rebellion:LF 7VP+2pw3 1 [1], 8VP+1QIC 1 [3], 12VP [4], 6VP+2kn [4], 7VP+2ore [4], 7VP+6cr [4], Eclipse:LF mine 3 steps [1], Twilight:LF mine 3 steps [1], TFMars:LF 12VP [1]
Tinkeroids      2 in 2 seat-games: 6VP+2kn 1 [1], Eclipse:LF 4VP+2ore1QIC 1, 12VP [2], 7VP+2ore [2], 7VP+6cr [2], 8VP+1QIC [2], 8VP+2pw [2]
Xenos           4 in 6 seat-games: 7VP+2ore 2 [2], Rebellion:LF 8VP+8cr 1, Eclipse:LF 7VP+2pw3 1, 12VP [4], 6VP+2kn [4], 7VP+6cr [4], 8VP+1QIC [4], 8VP+2pw [4], Rebellion:LF 4VP+4kn [1], Rebellion:LF 7VP+2pw3 [1]

by round
Ambas         
BalTaks       R3: 8VP+1QIC 1
Bescods       R1: Rebellion:LF tech tile 1  R2: Rebellion:LF 7VP+2pw3 1
Darkanians    R2: 8VP+1QIC 1  R3: 8VP+1QIC 1
Firaks        R3: 8VP+1QIC 2
Geodens       
Gleens        R2: TFMars:LF 4VP+4kn 1
HadschHallas  R2: 8VP+2pw 1  R3: 7VP+6cr 1
Itars         
Ivits         R1: 8VP+1QIC 2
Lantids       R3: Eclipse:LF 4VP+4kn 1, Rebellion:LF 8VP+8cr 1
Moweyds       R3: 8VP+1QIC 1, TFMars:LF tech tile 1
Nevlas        
SpaceGiants   R2: 8VP+1QIC 2
Taklons       
Terrans       R3: 8VP+1QIC 1, 8VP+2pw 1, Eclipse:LF 8VP+8cr 1, Rebellion:LF 7VP+2pw3 1
Tinkeroids    R1: 6VP+2kn 1  R2: Eclipse:LF 4VP+2ore1QIC 1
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
   "A_decisions": 33,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 896,
   "B_decisions": 28,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 874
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
   "B_unsearched_decisions": 6,
   "B_unsearched_comparisons": 565
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 36,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 11,
   "A_unsearched_comparisons": 1083,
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
   "A_decisions": 26,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 1000,
   "B_decisions": 24,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 831
  },
  "Firaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 40,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 940,
   "B_decisions": 26,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 7,
   "B_unsearched_comparisons": 707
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
   "B_decisions": 105,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 30,
   "B_unsearched_comparisons": 3726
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
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 1969,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0

```

<sub>agentmaco · 커밋 afdce043 · 2026-12-16T06:07:07+09:00 → 2026-12-16T06:14:58+09:00</sub>
