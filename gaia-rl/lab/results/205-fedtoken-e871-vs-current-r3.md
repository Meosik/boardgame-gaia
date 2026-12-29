# 205-fedtoken-e871-vs-current-r3 — 완료

사용자(2026-12-30 「해」; HANDOFF E879 · E877, 토론 1/1 · 2/2): 첫 A/B. A = teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4(199 스펙), B = A + 스위치 fed_token_e871(a578eba: 1–5R, 같은 연방(같은 건물 · 위성) 안에서 E871 값 최고 연방 타일만 남기고 나머지 금지; 값 = 점수 × charges_per_vp + 자원 단가, 토큰은 필요 수까지). 설계 = 199의 12시드(쿼텟 a–e · geo 각 2) × 좌석 교대 2판 = 24판, 3R에서 끝, 비교 4 · 15초 상한 · 4프로세스, 같은 엔진 env. 판정(사전 등록, 끝에 한 번): (가) B팔 switch_hits fed_token_e871(교사 자신의 1순위 타일이 막힌 결정 = 바뀐 선택) 수를 종족별로 센다; 0건이면 판정 보류(미발동). (나) 판정은 종족별 — 바뀐 선택이 있는 종족마다 charge_rounds 1–3R 충전 B ≥ A(그 종족 좌석 평균), 그리고 federation_token_counts의 1–3R 연방 수가 그 종족에서 B < A가 아니어야 통과 후보; 합산은 참고만. (다) 통과는 후보일 뿐, 채택은 새 시드 12개에서 같은 종족이 다시 발동해 같은 기준을 넘은 뒤(미발동이면 재확인 보류, 새 시드에서만 바뀐 종족은 근거 아님). 측정 주의: charge_rounds는 녹색 연방 토큰을 10충전(E846)으로 센다 — B가 회색 12점 타일(1번)을 더 고르면 B에 불리하게 잡히니, 종족별로 B가 고른 1번 타일 수를 함께 적는다. 함께 볼 것: 건강(완주 24/24, 오류 · 폴백 0), 종족별 바뀐 타일(A가 고른 것 → B가 고른 것), 결성 직후 그릇 토큰 ≥2. 예상 ≈20분(199: 12판 9분), 제한 3시간.

종료 코드 0

```
pair-011/game-1-A03 step 115 R3 seat 3 Terrans: took Rebellion:LF tech tile; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore1 credits0 knowledge3 qic3
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           4 in 4 seat-games: Eclipse:LF 8VP+8cr 2, Rebellion:LF 4VP+4kn 1 [1], 8VP+2pw 1 [3], 8VP+1QIC [4], 12VP [4], 7VP+6cr [4], 6VP+2kn [4], 7VP+2ore [4], TFMars:LF 12VP [2], Rebellion:LF 7VP+2pw3 [2], Eclipse:LF mine 3 steps [1]
BalTaks         0 in 4 seat-games: 
Bescods         4 in 4 seat-games: 7VP+6cr 2 [2], Rebellion:LF tech tile 2, 12VP [4], 8VP+2pw [4], 8VP+1QIC [4], 6VP+2kn [4], 7VP+2ore [4], Rebellion:LF 7VP+2pw3 [2], Twilight:LF 12VP [2], Twilight:LF 4VP+2ore1QIC [2]
Darkanians      4 in 4 seat-games: 8VP+1QIC 4, 12VP [4], 8VP+2pw [4], 7VP+6cr [4], 6VP+2kn [4], 7VP+2ore [4], TFMars:LF 12VP [2], Rebellion:LF 8VP+8cr [2], TFMars:LF 7VP+2pw3 [2]
Firaks          0 in 4 seat-games: 
Geodens         2 in 8 seat-games: Rebellion:LF 4VP+2ore1QIC 2, 12VP [2], 8VP+2pw [2], 8VP+1QIC [2], 7VP+6cr [2], 6VP+2kn [2], 7VP+2ore [2]
Gleens          2 in 4 seat-games: TFMars:LF 4VP+4kn 2, 12VP [2], 8VP+2pw [2], 8VP+1QIC [2], 7VP+6cr [2], 6VP+2kn [2], 7VP+2ore [2]
HadschHallas    4 in 4 seat-games: 7VP+6cr 3 [1], 8VP+1QIC 1 [3], 12VP [4], 8VP+2pw [4], 6VP+2kn [4], 7VP+2ore [4], Rebellion:LF 7VP+2pw3 [2], TFMars:LF 4VP+4kn [2], Twilight:LF 4VP+2ore1QIC [2]
Itars           2 in 4 seat-games: 8VP+1QIC 2, 12VP [2], 8VP+2pw [2], 7VP+6cr [2], 6VP+2kn [2], 7VP+2ore [2], Twilight:LF 4VP+2ore1QIC [2]
Ivits           4 in 4 seat-games: 7VP+2ore 2 [2], Eclipse:LF 4VP+4kn 2, 8VP+1QIC [4], 8VP+2pw [4], 12VP [4], 7VP+6cr [4], 6VP+2kn [4], Eclipse:LF mine any range [2]
Lantids         0 in 4 seat-games: 
Moweyds         2 in 4 seat-games: Eclipse:LF 4VP+4kn 2, 8VP+1QIC [2], 12VP [2], Rebellion:LF 4VP+2ore1QIC [2], 8VP+2pw [2], 7VP+6cr [2], 7VP+2ore [2], 6VP+2kn [2], TFMars:LF tech tile [2]
Nevlas          2 in 4 seat-games: 8VP+2pw 2, 12VP [2], 8VP+1QIC [2], 7VP+6cr [2], 6VP+2kn [2], 7VP+2ore [2], Twilight:LF 4VP+2ore1QIC [2], Eclipse:LF mine any range [1]
SpaceGiants     4 in 4 seat-games: 7VP+6cr 4, 12VP [4], 8VP+2pw [4], 8VP+1QIC [4], 6VP+2kn [4], 7VP+2ore [4], Twilight:LF 4VP+2ore1QIC [2], Eclipse:LF 12VP [2]
Taklons         0 in 8 seat-games: 
Terrans         7 in 12 seat-games: 8VP+1QIC 3 [4], Rebellion:LF tech tile 2, 6VP+2kn 1 [6], 7VP+2ore 1 [6], 12VP [7], 8VP+2pw [7], 7VP+6cr [7], Rebellion:LF 7VP+2pw3 [3], Twilight:LF mine 3 steps [2], TFMars:LF 12VP [2], Eclipse:LF mine 3 steps [1]
Tinkeroids      4 in 4 seat-games: 7VP+2ore 2 [2], Eclipse:LF 4VP+2ore1QIC 2, 8VP+1QIC [4], 8VP+2pw [4], 12VP [4], 7VP+6cr [4], 6VP+2kn [4], Eclipse:LF 4VP+4kn [2]
Xenos           7 in 12 seat-games: 7VP+6cr 7, 8VP+1QIC [7], 8VP+2pw [7], 12VP [7], 6VP+2kn [7], 7VP+2ore [7], Rebellion:LF 4VP+4kn [3], Rebellion:LF 8VP+8cr [2], Eclipse:LF 12VP [2], Eclipse:LF mine any range [2]

by round
Ambas         R2: Eclipse:LF 8VP+8cr 2  R3: 8VP+2pw 1, Rebellion:LF 4VP+4kn 1
BalTaks       
Bescods       R1: Rebellion:LF tech tile 2  R3: 7VP+6cr 2
Darkanians    R2: 8VP+1QIC 2  R3: 8VP+1QIC 2
Firaks        
Geodens       R3: Rebellion:LF 4VP+2ore1QIC 2
Gleens        R2: TFMars:LF 4VP+4kn 2
HadschHallas  R2: 7VP+6cr 1, 8VP+1QIC 1  R3: 7VP+6cr 2
Itars         R3: 8VP+1QIC 2
Ivits         R1: 7VP+2ore 2, Eclipse:LF 4VP+4kn 2
Lantids       
Moweyds       R3: Eclipse:LF 4VP+4kn 2
Nevlas        R3: 8VP+2pw 2
SpaceGiants   R2: 7VP+6cr 4
Taklons       
Terrans       R2: 6VP+2kn 1  R3: 7VP+2ore 1, 8VP+1QIC 3, Rebellion:LF tech tile 2
Tinkeroids    R1: Eclipse:LF 4VP+2ore1QIC 2  R2: 7VP+2ore 2
Xenos         R2: 7VP+6cr 4  R3: 7VP+6cr 3
```

지표

```json
{
 "factions": {
  "Ambas": {
   "pairs": 2,
   "mean_B_minus_A": -3,
   "ci95": [
    -15.706204736174694,
    9.706204736174694
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 66,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 20,
   "A_unsearched_comparisons": 1922,
   "B_decisions": 73,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 18,
   "B_unsearched_comparisons": 1737
  },
  "BalTaks": {
   "pairs": 2,
   "mean_B_minus_A": 0,
   "ci95": [
    0.0,
    0.0
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 53,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 17,
   "A_unsearched_comparisons": 1535,
   "B_decisions": 53,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 17,
   "B_unsearched_comparisons": 1535
  },
  "Bescods": {
   "pairs": 2,
   "mean_B_minus_A": 0,
   "ci95": [
    0.0,
    0.0
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 63,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 23,
   "A_unsearched_comparisons": 2377,
   "B_decisions": 63,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 23,
   "B_unsearched_comparisons": 2377
  },
  "Darkanians": {
   "pairs": 2,
   "mean_B_minus_A": 1.5,
   "ci95": [
    -17.55930710426204,
    20.55930710426204
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 56,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 23,
   "A_unsearched_comparisons": 2138,
   "B_decisions": 56,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 22,
   "B_unsearched_comparisons": 2031
  },
  "Firaks": {
   "pairs": 2,
   "mean_B_minus_A": 0,
   "ci95": [
    0.0,
    0.0
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 46,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 15,
   "A_unsearched_comparisons": 1557,
   "B_decisions": 46,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 15,
   "B_unsearched_comparisons": 1557
  },
  "Geodens": {
   "pairs": 4,
   "mean_B_minus_A": 0,
   "ci95": [
    0.0,
    0.0
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 127,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 39,
   "A_unsearched_comparisons": 4563,
   "B_decisions": 127,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 39,
   "B_unsearched_comparisons": 4563
  },
  "Gleens": {
   "pairs": 2,
   "mean_B_minus_A": 0,
   "ci95": [
    0.0,
    0.0
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 50,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions
```

<sub>agentmaco · 커밋 920ebd08 · 2026-12-30T01:28:27+09:00 → 2026-12-30T01:45:15+09:00</sub>
