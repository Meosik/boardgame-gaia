# 183-allrules-fed3-observe — 완료

사용자(2026-12-13 「고급 기술 선호는 C급 이하는 건들지 말고 B급 이상에 적용해 … 종족별 a/b 하지 말고 바로 … 3연방 만드는지부터 테스트해」, 「전에 했던 종족대로 12시드?」; HANDOFF E682, 토론 1/1 수정 반영): 관찰 실험, A/B 아님. 네 좌석 모두 같은 교사 = teacher_current + place_rules · own3 · 18종족 규칙 스위치 전부 · advanced_lead(E682 고급 타일 선호, B급 이상만 — LF02 등급, C급 1 · 5 · 6 · 9 · 12 · 15 · 16 · 이클립스 없는 14는 손대지 않음, 즉시 점수 2 · 10 · 13은 5R부터). 175와 같은 12시드(쿼텟 a · b · c · d · e · geo 각 2개 — 재사용, 관찰이라 판정용 아님) × 1판 = 12판, 6R 끝까지, 비교 4 · 60초 · 2프로세스. 읽을 것(사전 등록, PPO 시작 조건 통과 판정은 하지 않음 — 토론 1/1): ① 건강 — 완주 12/12, 오류 · 타임아웃 · 폴백 0, 결정 시간(중앙 · p90 · 최대) ② 주 지표 — 6R 끝 좌석별 연방 수(federation_token_counts --list의 좌석별 결성 수, 48좌석), 3개 이상 좌석 수 / 48, 종족별 3개 이상 비율과 평균 연방 수 ③ 따로 기록 — 좌석별 연방 토큰 사용(뒤집기 · 남은 토큰), 첫 연방 라운드, 결성 직후 그릇 토큰 2개 이상 여부 ④ advanced_lead · 종족 스위치 switch_hits(작동 흔적). 3개 미만인 종족은 다음 사이클에서 HANDOFF 1 순서(활성 → 범위 → 상호작용 …)로 원인을 봄. 예상 12판 × ≈20분 ÷ 동시 판 수(≈2–4시간), 제한 6시간.

종료 코드 0

```
pair-011/game-0-A03 step 268 R6 seat 2 Geodens: took 12VP; passed over ['6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore0 credits4 knowledge0 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           3 in 2 seat-games: 8VP+1QIC 1 [2], 8VP+2pw 1 [1], 12VP 1 [2], 7VP+6cr [3], 6VP+2kn [3], 7VP+2ore [3], Twilight:LF 4VP+2ore1QIC [2], TFMars:LF 12VP [1], Eclipse:LF 8VP+8cr [1]
BalTaks         4 in 2 seat-games: 8VP+1QIC 2 [2], 12VP 2 [2], 7VP+6cr [4], 6VP+2kn [4], 8VP+2pw [4], 7VP+2ore [4], TFMars:LF 4VP+4kn [2], Eclipse:LF 12VP [1]
Bescods         4 in 2 seat-games: 7VP+6cr 1 [3], TFMars:LF 8VP+8cr 1, Rebellion:LF tech tile 1, Twilight:LF 4VP+2ore1QIC 1 [1], 6VP+2kn [4], 12VP [4], 8VP+2pw [4], 7VP+2ore [4], 8VP+1QIC [4], Rebellion:LF 7VP+2pw3 [1], Twilight:LF 12VP [1], Eclipse:LF 12VP [1]
Darkanians      4 in 2 seat-games: Eclipse:LF mine 3 steps 1, TFMars:LF 12VP 1, Rebellion:LF 8VP+8cr 1, Eclipse:LF 12VP 1, 7VP+6cr [4], 6VP+2kn [4], 12VP [4], 8VP+2pw [4], 7VP+2ore [4], 8VP+1QIC [4], Rebellion:LF 4VP+4kn [1]
Firaks          3 in 2 seat-games: 8VP+2pw 1 [2], 8VP+1QIC 1 [2], 12VP 1 [2], 7VP+6cr [3], 6VP+2kn [3], 7VP+2ore [3], TFMars:LF mine any range [1]
Geodens         6 in 4 seat-games: 8VP+1QIC 2 [4], 12VP 2 [4], Twilight:LF 7VP+2pw3 1, Rebellion:LF tech tile 1, 7VP+6cr [6], 6VP+2kn [6], 8VP+2pw [6], 7VP+2ore [6], Eclipse:LF 4VP+2ore1QIC [1], Eclipse:LF 7VP+2pw3 [1]
Gleens          4 in 2 seat-games: Rebellion:LF 7VP+2pw3 1, Twilight:LF 12VP 1 [1], 8VP+2pw 1 [3], Eclipse:LF 12VP 1, 7VP+6cr [4], 6VP+2kn [4], 12VP [4], 7VP+2ore [4], 8VP+1QIC [4], TFMars:LF 4VP+4kn [2]
HadschHallas    5 in 2 seat-games: 7VP+6cr 3 [1], 7VP+2ore 1 [4], Rebellion:LF 7VP+2pw3 1, 6VP+2kn [5], 12VP [5], 8VP+2pw [5], 8VP+1QIC [5], Twilight:LF mine any range [2], Rebellion:LF 4VP+4kn [2], Eclipse:LF mine 3 steps [2], TFMars:LF 4VP+4kn [2], Twilight:LF 4VP+2ore1QIC [2]
Itars           3 in 2 seat-games: 8VP+1QIC 1 [2], 12VP 1 [2], 8VP+2pw 1 [2], 7VP+6cr [3], 6VP+2kn [3], 7VP+2ore [3], Eclipse:LF 12VP [1], Twilight:LF 4VP+2ore1QIC [1]
Ivits           4 in 2 seat-games: Eclipse:LF mine any range 1, TFMars:LF tech tile 1, Eclipse:LF 4VP+4kn 1, Twilight:LF 7VP+2pw3 1, 7VP+6cr [4], 6VP+2kn [4], 12VP [4], 7VP+2ore [4], 8VP+1QIC [4], 8VP+2pw [3], Rebellion:LF 12VP [1]
Lantids         3 in 2 seat-games: 8VP+2pw 3, 7VP+6cr [3], 6VP+2kn [3], 12VP [3], 7VP+2ore [3], 8VP+1QIC [3], Rebellion:LF 12VP [2], Rebellion:LF 8VP+8cr [1]
Moweyds         4 in 2 seat-games: 7VP+6cr 2 [2], Eclipse:LF 4VP+4kn 1, 8VP+1QIC 1 [3], 6VP+2kn [4], 8VP+2pw [4], 7VP+2ore [4], 12VP [2], TFMars:LF tech tile [2], TFMars:LF 12VP [2], Eclipse:LF 4VP+2ore1QIC [1]
Nevlas          3 in 2 seat-games: 8VP+2pw 1 [2], 8VP+1QIC 1 [2], Rebellion:LF 12VP 1 [1], 7VP+6cr [3], 6VP+2kn [3], 12VP [3], 7VP+2ore [3]
SpaceGiants     3 in 2 seat-games: Twilight:LF 4VP+2ore1QIC 1, 12VP 1 [2], 8VP+1QIC 1 [2], 7VP+6cr [3], 6VP+2kn [3], 8VP+2pw [3], 7VP+2ore [3], Eclipse:LF 12VP [1]
Taklons         7 in 4 seat-games: 8VP+1QIC 3 [3], 12VP 3 [4], 8VP+2pw 1 [6], 7VP+6cr [7], 6VP+2kn [7], 7VP+2ore [7], Eclipse:LF 4VP+2ore1QIC [2], Rebellion:LF mine any range [1]
Terrans        11 in 6 seat-games: 8VP+1QIC 4 [6], 12VP 3 [8], 7VP+2ore 2 [9], 8VP+2pw 1 [9], Rebellion:LF 4VP+4kn 1 [2], 7VP+6cr [11], 6VP+2kn [11], Twilight:LF mine any range [2], Eclipse:LF mine 3 steps [2], Eclipse:LF 12VP [1], Twilight:LF mine 3 steps [1]
Tinkeroids      4 in 2 seat-games: Rebellion:LF 4VP+2ore1QIC 1, Twilight:LF 12VP 1, 8VP+2pw 1 [3], 12VP 1 [3], 7VP+6cr [4], 6VP+2kn [4], 7VP+2ore [4], 8VP+1QIC [4], Eclipse:LF 4VP+2ore1QIC [2], Twilight:LF 7VP+2pw3 [1]
Xenos          15 in 6 seat-games: 7VP+6cr 7 [8], 8VP+2pw 4 [10], Eclipse:LF 8VP+8cr 1, 7VP+2ore 1 [14], Rebellion:LF 7VP+2pw3 1 [1], Eclipse:LF 7VP+2pw3 1, 6VP+2kn [15], 12VP [15], 8VP+1QIC [14], TFMars:LF 12VP [7], Rebellion:LF 4VP+4kn [3], TFMars:LF 4VP+4kn [3], Twilight:LF mine any range [1]

by round
Ambas         R3: 8VP+1QIC 1, 8VP+2pw 1  R6: 12VP 1
BalTaks       R3: 8VP+1QIC 1  R5: 8VP+1QIC 1  R6: 12VP 2
Bescods       R1: Rebellion:LF tech tile 1  R2: 7VP+6cr 1  R3: TFMars:LF 8VP+8cr 1  R4: Twilight:LF 4VP+2ore1QIC 1
Darkanians    R3: Eclipse:LF mine 3 steps 1, Rebellion:LF 8VP+8cr 1  R6: Eclipse:LF 12VP 1, TFMars:LF 12VP 1
Firaks        R3: 8VP+1QIC 1  R4: 8VP+2pw 1  R6: 12VP 1
Geodens       R3: Rebellion:LF tech tile 1  R4: Twilight:LF 7VP+2pw3 1  R5: 8VP+1QIC 2  R6: 12VP 2
Gleens        R3: Rebellion:LF 7VP+2pw3 1  R4: 8VP+2pw 1  R6: Eclipse:LF 12VP 1, Twilight:LF 12VP 1
HadschHallas  R1: 7VP+6cr 1  R4: 7VP+6cr 1  R5: 7VP+6cr 1, Rebellion:LF 7VP+2pw3 1  R6: 7VP+2ore 1
Itars         R3: 8VP+2pw 1  R4: 8VP+1QIC 1  R6: 12VP 1
Ivits         R1: Eclipse:LF 4VP+4kn 1, Eclipse:LF mine any range 1  R4: Twilight:LF 7VP+2pw3 1  R5: TFMars:LF tech tile 1
Lantids       R2: 8VP+2pw 2  R4: 8VP+2pw 1
Moweyds       R2: 8VP+1QIC 1  R3: Eclipse:LF 4VP+4kn 1  R6: 7VP+6cr 2
Nevlas        R4: 8VP+1QIC 1, 8VP+2pw 1  R6: Rebellion:LF 12VP 1
SpaceGiants   R2: 8VP+1QIC 1, Twilight:LF 4VP+2ore1QIC 1  R6: 12VP 1
Taklons       R3: 8VP+1QIC 1  R4: 8VP+1QIC 1, 8VP+2pw 1  R5: 8VP+1QIC 1  R6: 12VP 3
Terrans       R2: 8VP+1QIC 1  R3: 7VP+2ore 1, 8VP+1QIC 1  R4: 8VP+2pw 1  R5: 7VP+2ore 1, 8VP+1QIC 2, Rebellion:LF 4VP+4kn 1  R6: 12VP 3
Tinkeroids    R2: 8VP+2pw 1  R3: Rebellion:LF 4VP+2ore1QIC 1  R6: 12VP 1, Twilight:LF 12VP 1
Xenos         R2: 8VP+2pw 1, Rebellion:LF 7VP+2pw3 1  R3: 7VP+6cr 1, 8VP+2pw 1, Eclipse:LF 7VP+2pw3 1  R4: Eclipse:LF 8VP+8cr 1  R5: 7VP+6cr 3, 8VP+2pw 2  R6: 7VP+2ore 1, 7VP+6cr 3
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
   "A_unsearched_decisions": 18,
   "A_unsearched_comparisons": 1775,
   "B_decisions": 59,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 18,
   "B_unsearched_comparisons": 1772
  },
  "BalTaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 92,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 23,
   "A_unsearched_comparisons": 2317,
   "B_decisions": 75,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 22,
   "B_unsearched_comparisons": 3975
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 91,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 20,
   "A_unsearched_comparisons": 2048,
   "B_decisions": 76,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 25,
   "B_unsearched_comparisons": 2434
  },
  "Darkanians": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 50,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 17,
   "A_unsearched_comparisons": 1746,
   "B_decisions": 50,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 17,
   "B_unsearched_comparisons": 1619
  },
  "Firaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 77,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 24,
   "A_unsearched_comparisons": 2453,
   "B_decisions": 61,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 15,
   "B_unsearched_comparisons": 1512
  },
  "Geodens": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 60,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 27,
   "A_unsearched_comparisons": 4519,
   "B_decisions": 196,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 54,
   "B_unsearched_comparisons": 5666
  },
  "Gleens": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 120,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 32,
   "A_unsearched_comparisons": 3328,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearche
```

<sub>agentmaco · 커밋 79fa8922 · 2026-12-13T17:48:38+09:00 → 2026-12-13T19:05:22+09:00</sub>
