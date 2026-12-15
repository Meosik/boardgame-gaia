# 195-todayfixes-183seeds-r3 — 완료

사용자(2026-12-16 「그거만 적용하고 돌려봐」, E779–E783): 관찰, A/B 아님. 194 스펙 · 엔진 플래그 · 같은 12시드 × 1판, 3R 멈춤, 오늘 수정 전부 — 지오덴 의회 전 가이아 광산 · 패스 금지(307629a), 네블라 파워→지식 상한 2/1(4eff685), _block_out 지식 소비 패스 풀기(42364d0), 아이타 A-4 1R 테라포밍 1 예외(61668d5), owner_bans 14 upgrade_ore(타클론 · 네블라 R2–R3 가장 싼 광산 광석을 남기지 않는 업그레이드 금지, 911fd37), 15 fed_gather(엠바스 · 아이타 R1–R3 첫 연방 전 주 묶음 2칸 안 광산 우선, 5bb5507). 읽을 것(사전 등록): ① 건강 — 완주 12/12, 오류 · 타임아웃 · 폴백 0, 최대 결정 초 ② switch_hits upgrade_ore · fed_gather · geodens_rules · nevlas_pi_knowledge 작동 수 ③ 주 지표 첫 연방 R3 이하 좌석 수 / 48(194: 28), 종족별로 엠바스 · 아이타 · 타클론 · 네블라 · 지오덴(194 모두 0) ④ 타클론 · 네블라 R2–R3 새 광산 수(194 타클론 4좌석 합 4), 엠바스 · 아이타 R3 끝 2칸 묶음 최대 파워(194 최대 6), 지오덴 R2 광산(194 4좌석 합 1) ⑤ 1–3R 충전 참고. 한계: 1판씩이라 잡음 큼. 예상 ≈10분, 제한 3시간.

종료 코드 0

```
pair-011/game-0-A03 step 121 R3 seat 3 Terrans: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'TFMars:LF 12VP']; held ore3 credits3 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           1 in 2 seat-games: 8VP+1QIC 1, 8VP+2pw [1], Eclipse:LF 8VP+8cr [1], 12VP [1], 7VP+6cr [1], 6VP+2kn [1], Rebellion:LF 7VP+2pw3 [1], 7VP+2ore [1], Twilight:LF 4VP+2ore1QIC [1]
BalTaks         1 in 2 seat-games: 8VP+1QIC 1, 8VP+2pw [1], Twilight:LF 12VP [1], 12VP [1], 7VP+6cr [1], 6VP+2kn [1], 7VP+2ore [1]
Bescods         2 in 2 seat-games: Rebellion:LF 7VP+2pw3 1, Rebellion:LF tech tile 1, 8VP+2pw [2], 8VP+1QIC [2], 12VP [2], 7VP+6cr [2], 6VP+2kn [2], 7VP+2ore [2], Twilight:LF 4VP+2ore1QIC [1]
Darkanians      2 in 2 seat-games: 8VP+1QIC 2, 8VP+2pw [2], 12VP [2], 7VP+6cr [2], 6VP+2kn [2], 7VP+2ore [2]
Firaks          1 in 2 seat-games: 8VP+1QIC 1, 8VP+2pw [1], 12VP [1], 7VP+6cr [1], 6VP+2kn [1], 7VP+2ore [1]
Geodens         1 in 4 seat-games: Eclipse:LF 4VP+4kn 1, 8VP+2pw [1], 8VP+1QIC [1], 12VP [1], 7VP+6cr [1], 6VP+2kn [1], 7VP+2ore [1]
Gleens          1 in 2 seat-games: TFMars:LF 4VP+4kn 1, 8VP+2pw [1], 8VP+1QIC [1], 12VP [1], 7VP+6cr [1], 6VP+2kn [1], 7VP+2ore [1]
HadschHallas    2 in 2 seat-games: 7VP+6cr 1 [1], Rebellion:LF 7VP+2pw3 1, 8VP+2pw [2], 8VP+1QIC [2], 12VP [2], 6VP+2kn [2], 7VP+2ore [2], TFMars:LF 12VP [1], TFMars:LF 4VP+4kn [1], Twilight:LF 4VP+2ore1QIC [1]
Itars           1 in 2 seat-games: Twilight:LF 4VP+2ore1QIC 1, 8VP+2pw [1], 8VP+1QIC [1], 12VP [1], 7VP+6cr [1], 6VP+2kn [1], 7VP+2ore [1]
Ivits           2 in 2 seat-games: 7VP+2ore 1 [1], 8VP+1QIC 1 [1], 8VP+2pw [2], 12VP [2], 7VP+6cr [2], 6VP+2kn [2], Eclipse:LF 4VP+4kn [1]
Lantids         1 in 2 seat-games: Rebellion:LF 8VP+8cr 1, 8VP+2pw [1], 8VP+1QIC [1], 12VP [1], 7VP+6cr [1], 6VP+2kn [1], 7VP+2ore [1]
Moweyds         1 in 2 seat-games: 8VP+1QIC 1, 8VP+2pw [1], TFMars:LF 12VP [1], 12VP [1], 7VP+6cr [1], 6VP+2kn [1], 7VP+2ore [1]
Nevlas          0 in 2 seat-games: 
SpaceGiants     2 in 2 seat-games: 8VP+1QIC 2, 8VP+2pw [2], 12VP [2], 7VP+6cr [2], 6VP+2kn [2], 7VP+2ore [2], Eclipse:LF 12VP [1]
Taklons         0 in 4 seat-games: 
Terrans         5 in 6 seat-games: 8VP+1QIC 2 [3], Eclipse:LF 8VP+8cr 1, 8VP+2pw 1 [4], Rebellion:LF 7VP+2pw3 1, 12VP [5], 7VP+6cr [5], 6VP+2kn [5], 7VP+2ore [5], Eclipse:LF mine 3 steps [2], Twilight:LF mine any range [1], Rebellion:LF 4VP+4kn [1], Twilight:LF mine 3 steps [1], TFMars:LF 12VP [1]
Tinkeroids      2 in 2 seat-games: 6VP+2kn 1 [1], Eclipse:LF 4VP+2ore1QIC 1, 8VP+2pw [2], 8VP+1QIC [2], 12VP [2], 7VP+6cr [2], 7VP+2ore [2]
Xenos           4 in 6 seat-games: 7VP+2ore 2 [2], Rebellion:LF 8VP+8cr 1, Eclipse:LF 7VP+2pw3 1, 8VP+2pw [4], 8VP+1QIC [4], 12VP [4], 7VP+6cr [4], 6VP+2kn [4], Rebellion:LF 4VP+4kn [1], Rebellion:LF 7VP+2pw3 [1]

by round
Ambas         R2: 8VP+1QIC 1
BalTaks       R3: 8VP+1QIC 1
Bescods       R1: Rebellion:LF tech tile 1  R2: Rebellion:LF 7VP+2pw3 1
Darkanians    R2: 8VP+1QIC 1  R3: 8VP+1QIC 1
Firaks        R3: 8VP+1QIC 1
Geodens       R3: Eclipse:LF 4VP+4kn 1
Gleens        R2: TFMars:LF 4VP+4kn 1
HadschHallas  R3: 7VP+6cr 1, Rebellion:LF 7VP+2pw3 1
Itars         R3: Twilight:LF 4VP+2ore1QIC 1
Ivits         R1: 7VP+2ore 1, 8VP+1QIC 1
Lantids       R3: Rebellion:LF 8VP+8cr 1
Moweyds       R3: 8VP+1QIC 1
Nevlas        
SpaceGiants   R2: 8VP+1QIC 2
Taklons       
Terrans       R3: 8VP+1QIC 2, 8VP+2pw 1, Eclipse:LF 8VP+8cr 1, Rebellion:LF 7VP+2pw3 1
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
   "A_decisions": 39,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 902,
   "B_decisions": 24,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 813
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
   "A_decisions": 33,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 988,
   "B_decisions": 28,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 8,
   "B_unsearched_comparisons": 804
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
   "B_decisions": 100,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 28,
   "B_unsearched_comparisons": 2837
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
   "A_unsearched_comparisons": 1687,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0

```

<sub>agentmaco · 커밋 60667ac1 · 2026-12-16T08:25:26+09:00 → 2026-12-16T08:33:27+09:00</sub>
