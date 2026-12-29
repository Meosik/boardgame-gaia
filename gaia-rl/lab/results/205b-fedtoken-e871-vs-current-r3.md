# 205b-fedtoken-e871-vs-current-r3 — 완료

205b(HANDOFF E880, 코덱스 이상 없음 진행): 205 재실행. 205는 실행 코드 920ebd08이 최종 사전 등록(아래 (가)의 'fed_token_e871 top <id>', ff43b801) 이전이었고, 스위치가 round_queue · fed_queue가 수를 고정한 뒤에 돌아 루트 기록이 0건이었다(바뀐 타일 26조합 중 5) — 0b86d9b(스위치를 _owner_ban_scores, 큐가 수를 고르기 전에서도 적용) · 32acad7(큐 유지 · 취소 시험) 이후 코드로, 설계 · 시드 · 판정 기준은 아래 205 note 그대로. 205와 같은 12시드라 (다)의 새 시드 재확인이 아니다. 아래는 205 note: 사용자(2026-12-30 「해」; HANDOFF E879 · E877, 토론 1/1 · 2/2): 첫 A/B. A = teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4(199 스펙), B = A + 스위치 fed_token_e871(a578eba: 1–5R, 같은 연방(같은 건물 · 위성) 안에서 E871 값 최고 연방 타일만 남기고 나머지 금지; 값 = 점수 × charges_per_vp + 자원 단가, 토큰은 필요 수까지). 설계 = 199의 12시드(쿼텟 a–e · geo 각 2) × 좌석 교대 2판 = 24판, 3R에서 끝, 비교 4 · 15초 상한 · 4프로세스, 같은 엔진 env. 판정(사전 등록, 끝에 한 번): (가) 바뀐 선택 = B팔에서 실제로 둔 FormFederation 결정 중 blocked_reasons에 'fed_token_e871 top <id>'가 있고 그 id가 둔 연방의 owner_bans.fed_family_key(chosen 행동)와 같은 것(그 연방 경로 안에서 교사 1순위 타일이 막힘; 다른 경로의 막힘 · 연방이 아닌 수의 switch_hits는 참고만 — 코덱스 토론 1/1 · 2/2, ff43b80), 종족별로 센다; 0건이면 판정 보류(미발동). 따로 A/B 실제 선택 차이: 같은 시드 · 같은 종족 좌석의 1–3R 연방 타일 목록(순서대로)을 A와 B로 나란히 적고 다른 쌍 수, 그리고 팔별 · 종족별 타일 번호별 수. (나) 판정은 종족별 — 바뀐 선택이 있는 종족마다 charge_rounds 1–3R 충전 B ≥ A(그 종족 좌석 평균), 그리고 federation_token_counts의 1–3R 연방 수가 그 종족에서 B < A가 아니어야 통과 후보; 합산은 참고만. (다) 통과는 후보일 뿐, 채택은 새 시드 12개에서 같은 종족이 다시 발동해 같은 기준을 넘은 뒤(미발동이면 재확인 보류, 새 시드에서만 바뀐 종족은 근거 아님). 측정 주의: charge_rounds는 녹색 연방 토큰을 10충전(E846)으로 센다 — B가 회색 12점 타일(1번)을 더 고르면 B에 불리하게 잡히니, 종족별로 B가 고른 1번 타일 수를 함께 적는다. 함께 볼 것: 건강(완주 24/24, 오류 · 폴백 0), 종족별 바뀐 타일(A가 고른 것 → B가 고른 것), 결성 직후 그릇 토큰 ≥2. 예상 ≈20분(199: 12판 9분), 제한 3시간.

종료 코드 0

```
Xenos A         4 in 6 seat-games: 7VP+6cr 4, 12VP [4], 6VP+2kn [4], 8VP+2pw [4], 7VP+2ore [4], 8VP+1QIC [4], Rebellion:LF 4VP+4kn [2], Eclipse:LF 12VP [1], Rebellion:LF 8VP+8cr [1], Eclipse:LF mine any range [1]
Xenos B         3 in 6 seat-games: 7VP+6cr 3, 12VP [3], 6VP+2kn [3], 8VP+2pw [3], 7VP+2ore [3], 8VP+1QIC [3], Rebellion:LF 4VP+4kn [1], Eclipse:LF 12VP [1], Rebellion:LF 8VP+8cr [1], Eclipse:LF mine any range [1]

by round
Ambas A       R2: Eclipse:LF 8VP+8cr 1  R3: 8VP+2pw 1
Ambas B       R2: Eclipse:LF 8VP+8cr 1  R3: Rebellion:LF 4VP+4kn 1
BalTaks A     
BalTaks B     
Bescods A     R1: Rebellion:LF tech tile 1  R3: 7VP+6cr 1
Bescods B     R1: Rebellion:LF tech tile 1  R3: 7VP+6cr 1
Darkanians A  R2: 8VP+1QIC 1  R3: 8VP+1QIC 1
Darkanians B  R2: 8VP+1QIC 1  R3: 8VP+1QIC 1
Firaks A      
Firaks B      
Geodens A     R3: Rebellion:LF 4VP+2ore1QIC 1
Geodens B     R3: Rebellion:LF 4VP+2ore1QIC 1
Gleens A      R2: TFMars:LF 4VP+4kn 1
Gleens B      R2: TFMars:LF 4VP+4kn 1
HadschHallas AR2: 7VP+6cr 1  R3: 7VP+6cr 1
HadschHallas BR2: 8VP+1QIC 1  R3: 7VP+6cr 1
Itars A       R3: 8VP+1QIC 1
Itars B       R3: 8VP+1QIC 1
Ivits A       R1: 7VP+2ore 1, Eclipse:LF 4VP+4kn 1
Ivits B       R1: 7VP+2ore 1, Eclipse:LF 4VP+4kn 1
Lantids A     
Lantids B     
Moweyds A     R3: Eclipse:LF 4VP+4kn 1
Moweyds B     R3: Eclipse:LF 4VP+4kn 1
Nevlas A      R3: 8VP+2pw 1
Nevlas B      R3: 8VP+2pw 1
SpaceGiants A R2: 7VP+6cr 2
SpaceGiants B R2: 7VP+6cr 2
Taklons A     
Taklons B     
Terrans A     R2: 6VP+2kn 1  R3: 8VP+1QIC 1, Rebellion:LF tech tile 1
Terrans B     R3: 7VP+2ore 1, 8VP+1QIC 1, Rebellion:LF tech tile 1
Tinkeroids A  R1: Eclipse:LF 4VP+2ore1QIC 1  R2: 7VP+2ore 1
Tinkeroids B  R1: Eclipse:LF 4VP+2ore1QIC 1  R2: 7VP+2ore 1
Xenos A       R2: 7VP+6cr 2  R3: 7VP+6cr 2
Xenos B       R2: 7VP+6cr 2  R3: 7VP+6cr 1
```

지표

```json
{
 "factions": {
  "Ambas": {
   "pairs": 2,
   "mean_B_minus_A": -2,
   "ci95": [
    -27.41240947234939,
    23.41240947234939
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 72,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 19,
   "A_unsearched_comparisons": 1846,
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
   "mean_B_minus_A": 2.5,
   "ci95": [
    -29.265511840436734,
    34.26551184043673
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 57,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 22,
   "A_unsearched_comparisons": 2009,
   "B_decisions": 57,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 21,
   "B_unsearched_comparisons": 1930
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

<sub>agentmaco · 커밋 48c558eb · 2026-12-30T04:15:50+09:00 → 2026-12-30T04:32:26+09:00</sub>
