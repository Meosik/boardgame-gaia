# 193-fedroom-183seeds-r3 — 완료

사용자(2026-12-16 「추천대로 한번 해봐」; HANDOFF E763 다음 = E760 (ㄴ)): 관찰, A/B 아님. place_rules 새 단계 fed_room(9fdbe3d5, 상대 옆 시작 둘레 먹기 쉬운 빈 행성 사슬 ≥4) 뒤 배치와 첫 연방. 네 좌석 같은 교사 = 192f 스펙(cap15 · p4) · 같은 엔진 플래그, 183과 같은 12시드(쿼텟 a–e · geo 각 2, 재사용 — 관찰용) × 1판, 3R에서 멈춤(첫 연방 R3 이하가 주 지표라 4–6R 불필요). 읽을 것(사전 등록): ① 건강 — 완주 12/12, 오류 · 타임아웃 · 폴백 0, 최대 결정 초 ② 배치 — 183 같은 시드와 시작 건물 좌표가 바뀐 좌석 수 / 48, 좌석별 시작 건물 사이 거리(183: 1–5칸 11 · 6칸 4 · 7+ 23), fed_room switch_hits ③ 주 지표 — 첫 연방 R3 이하 좌석 수 / 48(183 기준값은 정리 턴에서 같은 셈으로 다시 계산), 거리 구간별 ④ 1–3R 충전 참고. 한계: 183 뒤 코드 변경(fed_by_r3 · formed_mine · target_mine · pa_first 등)이 섞여 있어 R3 연방 차이를 fed_room 하나로 돌리지 않음 — 배치가 바뀐 좌석과 안 바뀐 좌석을 나눠 봄. 예상 ≈1시간, 제한 3시간.

종료 코드 0

```
pair-011/game-0-A03 step 103 R3 seat 2 Geodens: took Eclipse:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits2 knowledge7 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           1 in 2 seat-games: Eclipse:LF 8VP+8cr 1, 7VP+2ore [1], Twilight:LF 4VP+2ore1QIC [1], 8VP+1QIC [1], Rebellion:LF 7VP+2pw3 [1], 7VP+6cr [1], 12VP [1], 8VP+2pw [1], 6VP+2kn [1]
BalTaks         1 in 2 seat-games: 8VP+1QIC 1, 7VP+2ore [1], 7VP+6cr [1], 8VP+2pw [1], 12VP [1], 6VP+2kn [1]
Bescods         2 in 2 seat-games: Rebellion:LF 7VP+2pw3 1, Twilight:LF 4VP+2ore1QIC 1, 7VP+2ore [2], 8VP+1QIC [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2]
Darkanians      2 in 2 seat-games: 8VP+1QIC 1 [1], Rebellion:LF 8VP+8cr 1, 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2]
Firaks          2 in 2 seat-games: 8VP+1QIC 2, 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2], TFMars:LF mine any range [1]
Geodens         1 in 4 seat-games: Eclipse:LF 7VP+2pw3 1, 7VP+2ore [1], 8VP+1QIC [1], 7VP+6cr [1], 12VP [1], 8VP+2pw [1], 6VP+2kn [1]
Gleens          2 in 2 seat-games: 8VP+2pw 1 [1], Rebellion:LF tech tile 1, 7VP+2ore [2], 8VP+1QIC [2], 7VP+6cr [2], 12VP [2], 6VP+2kn [2], TFMars:LF 4VP+4kn [1]
HadschHallas    2 in 2 seat-games: 8VP+2pw 1 [1], Rebellion:LF 7VP+2pw3 1, 7VP+2ore [2], 8VP+1QIC [2], 7VP+6cr [2], 12VP [2], 6VP+2kn [2], TFMars:LF 12VP [1], TFMars:LF 4VP+4kn [1]
Itars           1 in 2 seat-games: 8VP+1QIC 1, 7VP+2ore [1], 7VP+6cr [1], 8VP+2pw [1], 12VP [1], 6VP+2kn [1]
Ivits           2 in 2 seat-games: 8VP+1QIC 2, 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2], Eclipse:LF 4VP+4kn [1]
Lantids         2 in 2 seat-games: Rebellion:LF 8VP+8cr 1, Eclipse:LF 4VP+4kn 1, 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2], 8VP+1QIC [1], TFMars:LF mine any range [1]
Moweyds         2 in 2 seat-games: TFMars:LF tech tile 1, 8VP+1QIC 1 [1], 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2], Rebellion:LF mine any range [1], TFMars:LF 12VP [1]
Nevlas          0 in 2 seat-games: 
SpaceGiants     2 in 2 seat-games: 8VP+1QIC 2, 7VP+2ore [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2], 6VP+2kn [2], Eclipse:LF 12VP [1]
Taklons         2 in 4 seat-games: 8VP+2pw 1 [1], 8VP+1QIC 1 [1], 7VP+2ore [2], 7VP+6cr [2], 12VP [2], 6VP+2kn [2], Eclipse:LF 7VP+2pw3 [1], Twilight:LF 4VP+2ore1QIC [1]
Terrans         3 in 6 seat-games: 8VP+1QIC 1 [2], Rebellion:LF 7VP+2pw3 1, Rebellion:LF tech tile 1, 7VP+2ore [3], 7VP+6cr [3], 8VP+2pw [3], 12VP [3], 6VP+2kn [3], Eclipse:LF mine 3 steps [1], Twilight:LF mine 3 steps [1], TFMars:LF 12VP [1]
Tinkeroids      2 in 2 seat-games: 6VP+2kn 1 [1], Eclipse:LF 4VP+2ore1QIC 1, 7VP+2ore [2], 8VP+1QIC [2], 7VP+6cr [2], 8VP+2pw [2], 12VP [2]
Xenos           3 in 6 seat-games: 7VP+2ore 2 [1], TFMars:LF 7VP+2pw3 1, 8VP+1QIC [3], 7VP+6cr [3], 8VP+2pw [3], 12VP [3], 6VP+2kn [3], Rebellion:LF 4VP+4kn [1], Rebellion:LF 8VP+8cr [1], Rebellion:LF 7VP+2pw3 [1], TFMars:LF tech tile [1]

by round
Ambas         R3: Eclipse:LF 8VP+8cr 1
BalTaks       R3: 8VP+1QIC 1
Bescods       R2: Rebellion:LF 7VP+2pw3 1, Twilight:LF 4VP+2ore1QIC 1
Darkanians    R3: 8VP+1QIC 1, Rebellion:LF 8VP+8cr 1
Firaks        R3: 8VP+1QIC 2
Geodens       R3: Eclipse:LF 7VP+2pw3 1
Gleens        R2: 8VP+2pw 1, Rebellion:LF tech tile 1
HadschHallas  R2: 8VP+2pw 1  R3: Rebellion:LF 7VP+2pw3 1
Itars         R3: 8VP+1QIC 1
Ivits         R1: 8VP+1QIC 2
Lantids       R3: Eclipse:LF 4VP+4kn 1, Rebellion:LF 8VP+8cr 1
Moweyds       R2: TFMars:LF tech tile 1  R3: 8VP+1QIC 1
Nevlas        
SpaceGiants   R2: 8VP+1QIC 1  R3: 8VP+1QIC 1
Taklons       R3: 8VP+1QIC 1, 8VP+2pw 1
Terrans       R2: Rebellion:LF tech tile 1  R3: 8VP+1QIC 1, Rebellion:LF 7VP+2pw3 1
Tinkeroids    R1: 6VP+2kn 1  R2: Eclipse:LF 4VP+2ore1QIC 1
Xenos         R2: 7VP+2ore 1  R3: 7VP+2ore 1, TFMars:LF 7VP+2pw3 1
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
   "A_decisions": 40,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 11,
   "A_unsearched_comparisons": 1133,
   "B_decisions": 28,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 876
  },
  "BalTaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 41,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 10,
   "A_unsearched_comparisons": 958,
   "B_decisions": 29,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 846
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 35,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 11,
   "A_unsearched_comparisons": 1237,
   "B_decisions": 29,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 922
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
   "A_unsearched_decisions": 8,
   "A_unsearched_comparisons": 903,
   "B_decisions": 29,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 12,
   "B_unsearched_comparisons": 1121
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
   "A_decisions": 37,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 11,
   "A_unsearched_comparisons": 1092,
   "B_decisions": 104,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 30,
   "B_unsearched_comparisons": 3065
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
   "A_unsearched_decisions": 23,
   "A_unsearched_comparisons": 2354,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons"
```

<sub>agentmaco · 커밋 90716ca0 · 2026-12-16T04:44:22+09:00 → 2026-12-16T04:51:48+09:00</sub>
