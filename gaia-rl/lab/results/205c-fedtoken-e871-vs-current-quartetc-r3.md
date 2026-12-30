# 205c-fedtoken-e871-vs-current-quartetc-r3 — 완료

205c(HANDOFF E881, 사용자 「계속 돌려」, 코덱스 토론 1/1 · 2/2): 205b에서 fed_token_e871이 바꾼 선택은 하드쉬 할라 quartet-c-75715 R2 1건뿐이라, 발동이 확인된 quartet-c 쿼텟(제노스 · 테란 · 암바스 · 하드쉬 할라)에 새 시드를 모은다. A = teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4(199 스펙), B = A + 스위치 fed_token_e871(owner_bans 25번, 1–5R, 같은 연방 경로 안에서 E871 값 최고 연방 타일만). 설계 = 새 quartet-c 시드 24개(205의 75715 · 79300 제외, tools/find_seeds.py --prefix quartet-c로 찾음) × 좌석 교대 2판 = 48판, 3R에서 끝, 비교 4 · 15초 상한 · 4프로세스, 205b와 같은 엔진 env · 코드 경로. 판정(사전 등록, 205 note 그대로, 끝에 한 번): (가) 바뀐 선택 = B팔에서 둔 FormFederation 중 blocked_reasons에 'fed_token_e871 top <id>'가 있고 그 id가 둔 연방의 owner_bans.fed_family_key와 같은 것, 종족별; lab/scratch_205b_act.py로 자동 집계(205b에서 1건, 수동 검증과 같음); 0건이면 판정 보류(미발동). (나) 판정 종족 = 하드쉬 할라(205b 첫 판정이 그 종족뿐): 바뀐 선택이 있으면 charge_rounds 1–3R 충전 B ≥ A(좌석 평균)이고 federation_token_counts 1–3R 연방 수가 B < A가 아니어야 통과 후보; 제노스 · 테란 · 암바스는 발동해도 참고만, 합산도 참고만. 판독선 25 · 같은 코드 흔들림 ±30 안이면 읽을 수 없음. (다) 통과는 후보일 뿐 채택은 사용자 결정; 재보류는 보류로만 적는다(효과 크기 근거 아님). 측정 주의: charge_rounds는 녹색 연방 토큰을 10충전(E846)으로 세니 팔별 · 종족별 타일 번호별 수(1번 회색 12점 포함)와 라운드를 뺀 타일 번호 목록 차이를 함께 적는다. 건강: 완주 48/48, 오류 · 폴백 0. 예상 ≈35분(205b 24판 17분), 제한 3시간.

종료 코드 0

```
pair-018/game-1-A13 step 70 R2 seat 2 Ambas B: took Rebellion:LF 8VP+8cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore2 credits0 knowledge3 qic0
pair-018/game-1-A13 step 120 R3 seat 1 HadschHallas A: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC']; held ore0 credits2 knowledge6 qic0
pair-018/game-1-A13 step 131 R3 seat 0 Terrans B: took TFMars:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore1 credits5 knowledge1 qic1
pair-019/game-0-A23 step 107 R2 seat 1 Xenos B: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 4VP+4kn']; held ore2 credits1 knowledge3 qic1
pair-019/game-1-A01 step 107 R2 seat 1 Xenos A: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF 4VP+4kn']; held ore2 credits1 knowledge3 qic1
pair-020/game-0-A03 step 115 R3 seat 0 HadschHallas A: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore4 credits5 knowledge2 qic0
pair-020/game-1-A12 step 115 R3 seat 0 HadschHallas B: took 7VP+6cr; passed over ['12VP', '6VP+2kn', '7VP+2ore', '8VP+1QIC', '8VP+2pw', 'TFMars:LF 12VP']; held ore4 credits5 knowledge2 qic0
pair-021/game-0-A13 step 107 R2 seat 1 Terrans A: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF 12VP']; held ore2 credits0 knowledge2 qic1
pair-021/game-0-A13 step 144 R3 seat 2 Xenos B: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Rebellion:LF mine 3 steps', 'TFMars:LF mine any range']; held ore1 credits2 knowledge4 qic1
pair-021/game-0-A13 step 151 R3 seat 3 Ambas A: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF 12VP', 'Twilight:LF 7VP+2pw3']; held ore0 credits1 knowledge0 qic0
pair-021/game-1-A02 step 107 R2 seat 1 Terrans B: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF 12VP']; held ore2 credits0 knowledge2 qic1
pair-021/game-1-A02 step 144 R3 seat 2 Xenos A: took 8VP+2pw; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', 'Rebellion:LF mine 3 steps', 'TFMars:LF mine any range']; held ore1 credits2 knowledge4 qic1
pair-021/game-1-A02 step 151 R3 seat 3 Ambas B: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF 12VP', 'Twilight:LF 7VP+2pw3']; held ore0 credits1 knowledge0 qic0
pair-022/game-0-A01 step 89 R3 seat 3 HadschHallas B: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF mine any range']; held ore1 credits3 knowledge4 qic0
pair-022/game-0-A01 step 92 R3 seat 0 Terrans A: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF 4VP+2ore1QIC']; held ore3 credits9 knowledge4 qic0
pair-022/game-1-A23 step 89 R3 seat 3 HadschHallas A: took 7VP+2ore; passed over ['12VP', '6VP+2kn', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'TFMars:LF mine any range']; held ore1 credits3 knowledge4 qic0
pair-022/game-1-A23 step 92 R3 seat 0 Terrans B: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw', 'Eclipse:LF 4VP+2ore1QIC']; held ore3 credits9 knowledge4 qic0
pair-023/game-0-A12 step 104 R3 seat 2 Terrans A: took Eclipse:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF tech tile']; held ore1 credits1 knowledge7 qic1
pair-023/game-0-A12 step 109 R3 seat 1 Ambas A: took TFMars:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF 12VP']; held ore0 credits3 knowledge0 qic1
pair-023/game-1-A03 step 104 R3 seat 2 Terrans B: took Eclipse:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Rebellion:LF tech tile']; held ore1 credits1 knowledge7 qic1
pair-023/game-1-A03 step 109 R3 seat 1 Ambas B: took TFMars:LF 7VP+2pw3; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw', 'Twilight:LF 12VP']; held ore0 credits3 knowledge0 qic1
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas A        18 in 24 seat-games: 8VP+1QIC 8 [9], 8VP+2pw 3 [15], Rebellion:LF tech tile 2, 7VP+2ore 1 [17], Eclipse:LF 7VP+2pw3 1, Eclipse:LF tech tile 1, Rebellion:LF 8VP+8cr 1 [1], TFMars:LF 7VP+2pw3 1, 12VP [18], 6VP+2kn [18], 7VP+6cr [18], Eclipse:LF 12VP [3], Twilight:LF 4VP+4kn [2], Rebellion:LF 4VP+2ore1QIC [2], TFMars:LF 4VP+4kn [2], Eclipse:LF mine any range [2], Twilight:LF tech tile [1], Rebellion:LF 12VP [1], Rebellion:LF 4VP+4kn [1], Eclipse:LF mine 3 steps [1], Twilight:LF 4VP+2ore1QIC [1], Twilight:LF 8VP+8cr [1], Twilight:LF 7VP+2pw3 [1], Twilight:LF 12VP [1]
Ambas B        17 in 24 seat-games: 8VP+1QIC 8 [9], 8VP+2pw 3 [14], Rebellion:LF tech tile 2, Eclipse:LF 7VP+2pw3 1, Eclipse:LF tech tile 1, Rebellion:LF 8VP+8cr 1 [1], TFMars:LF 7VP+2pw3 1, 12VP [17], 7VP+2ore [17], 6VP+2kn [17], 7VP+6cr [17], Eclipse:LF 12VP [3], Twilight:LF 4VP+4kn [2], Rebellion:LF 4VP+2ore1QIC [2], TFMars:LF 4VP+4kn [2], Eclipse:LF mine any range [2], Twilight:LF tech tile [1], Rebellion:LF 12VP [1], Rebellion:LF 4VP+4kn [1], Eclipse:LF mine 3 steps [1], Twilight:LF 4VP+2ore1QIC [1], Twilight:LF 8VP+8cr [1], Twilight:LF 7VP+2pw3 [1], Twilight:LF 12VP [1]
HadschHallas A 17 in 24 seat-games: 7VP+6cr 9 [8], Rebellion:LF tech tile 3, 8VP+2pw 3 [14], Twilight:LF tech tile 1, 7VP+2ore 1 [16], 12VP [17], 6VP+2kn [17], 8VP+1QIC [17], Rebellion:LF 4VP+2ore1QIC [1], Rebellion:LF 12VP [1], TFMars:LF mine 3 steps [1], Twilight:LF 4VP+2ore1QIC [1], Twilight:LF 12VP [1], TFMars:LF 7VP+2pw3 [1], TFMars:LF 12VP [1], TFMars:LF mine any range [1]
HadschHallas B 16 in 24 seat-games: 8VP+1QIC 7 [9], 7VP+6cr 3 [13], Rebellion:LF tech tile 3, 8VP+2pw 1 [15], Twilight:LF tech tile 1, 7VP+2ore 1 [15], 12VP [16], 6VP+2kn [16], Rebellion:LF 4VP+2ore1QIC [1], Rebellion:LF 12VP [1], TFMars:LF mine 3 steps [1], Twilight:LF 12VP [1], TFMars:LF 7VP+2pw3 [1], TFMars:LF 12VP [1], TFMars:LF mine any range [1]
Terrans A      13 in 24 seat-games: 8VP+1QIC 9 [4], Eclipse:LF 4VP+4kn 1, Rebellion:LF 4VP+2ore1QIC 1 [1], TFMars:LF 7VP+2pw3 1, Eclipse:LF 4VP+2ore1QIC 1 [1], 8VP+2pw [13], 12VP [13], 7VP+2ore [13], 6VP+2kn [13], 7VP+6cr [13], Eclipse:LF 12VP [2], Rebellion:LF 8VP+8cr [1], TFMars:LF mine any range [1], TFMars:LF mine 3 steps [1], Eclipse:LF mine 3 steps [1], Rebellion:LF 4VP+4kn [1], Eclipse:LF mine any range [1], Rebellion:LF mine any range [1], Rebellion:LF tech tile [1]
Terrans B      13 in 24 seat-games: 8VP+1QIC 9 [4], Eclipse:LF 4VP+4kn 1, Rebellion:LF 4VP+2ore1QIC 1 [1], TFMars:LF 7VP+2pw3 1, Eclipse:LF 4VP+2ore1QIC 1 [1], 8VP+2pw [13], 12VP [13], 7VP+2ore [13], 6VP+2kn [13], 7VP+6cr [13], TFMars:LF mine 3 steps [2], Eclipse:LF 12VP [2], Rebellion:LF 8VP+8cr [1], TFMars:LF mine any range [1], Eclipse:LF mine 3 steps [1], Rebellion:LF 4VP+4kn [1], Eclipse:LF mine any range [1], Rebellion:LF mine any range [1], Rebellion:LF tech tile [1]
Xenos A        11 in 24 seat-games: 7VP+6cr 6 [5], 7VP+2ore 2 [9], 8VP+2pw 2 [9], Eclipse:LF 7VP+2pw3 1, 12VP [11], 6VP+2kn [11], 8VP+1QIC [10], Rebellion:LF 4VP+4kn [3], TFMars:LF mine any range [2], Eclipse:LF mine any range [2], Rebellion:LF 4VP+2ore1QIC [2], Rebellion:LF 7VP+2pw3 [1], Rebellion:LF 8VP+8cr [1], TFMars:LF mine 3 steps [1], Twilight:LF tech tile [1], TFMars:LF 4VP+4kn [1], Rebellion:LF 12VP [1], TFMars:LF 7VP+2pw3 [1], Eclipse:LF 4VP+2ore1QIC [1], Rebellion:LF mine 3 steps [1]
Xenos B        11 in 24 seat-games: 7VP+6cr 6 [5], 7VP+2ore 2 [9], 8VP+2pw 2 [9], Eclipse:LF 7VP+2pw3 1, 12VP [11], 6VP+2kn [11], 8VP+1QIC [10], Rebellion:LF 4VP+4kn [3], TFMars:LF mine any range [2], Eclipse:LF mine any range [2], Rebellion:LF 4VP+2ore1QIC [2], Rebellion:LF 7VP+2pw3 [1], Rebellion:LF 8VP+8cr [1], TFMars:LF mine 3 steps [1], Twilight:LF tech tile [1], TFMars:LF 4VP+4kn [1], Rebellion:LF 12VP [1], TFMars:LF 7VP+2pw3 [1], Eclipse:LF 4VP+2ore1QIC [1], Rebellion:LF mine 3 steps [1]

by round
Ambas A       R2: 8VP+1QIC 1, Rebellion:LF 8VP+8cr 1, Rebellion:LF tech tile 2  R3: 7VP+2ore 1, 8VP+1QIC 7, 8VP+2pw 3, Eclipse:LF 7VP+2pw3 1, Eclipse:LF tech tile 1, TFMars:LF 7VP+2pw3 1
Ambas B       R2: 8VP+1QIC 1, Rebellion:LF 8VP+8cr 1, Rebellion:LF tech tile 2  R3: 8VP+1QIC 7, 8VP+2pw 3, Eclipse:LF 7VP+2pw3 1, Eclipse:LF tech tile 1, TFMars:LF 7VP+2pw3 1
HadschHallas AR2: 7VP+6cr 1, Rebellion:LF tech tile 1, Twilight:LF tech tile 1  R3: 7VP+2ore 1, 7VP+6cr 8, 8VP+2pw 3, Rebellion:LF tech tile 2
HadschHallas BR2: 8VP+1QIC 1, Rebellion:LF tech tile 1, Twilight:LF tech tile 1  R3: 7VP+2ore 1, 7VP+6cr 3, 8VP+1QIC 6, 8VP+2pw 1, Rebellion:LF tech tile 2
Terrans A     R2: 8VP+1QIC 1  R3: 8VP+1QIC 8, Eclipse:LF 4VP+2ore1QIC 1, Eclipse:LF 4VP+4kn 1, Rebellion:LF 4VP+2ore1QIC 1, TFMars:LF 7VP+2pw3 1
Terrans B     R2: 8VP+1QIC 1  R3: 8VP+1QIC 8, Eclipse:LF 4VP+2ore1QIC 1, Eclipse:LF 4VP+4kn 1, Rebellion:LF 4VP+2ore1QIC 1, TFMars:LF 7VP+2pw3 1
Xenos A       R2: 7VP+6cr 2, Eclipse:LF 7VP+2pw3 1  R3: 7VP+2ore 2, 7VP+6cr 4, 8VP+2pw 2
Xenos B       R2: 7VP+6cr 2, Eclipse:LF 7VP+2pw3 1  R3: 7VP+2ore 2, 7VP+6cr 4, 8VP+2pw 2
```

지표

```json
{
 "factions": {
  "Ambas": {
   "pairs": 24,
   "mean_B_minus_A": 0.20833333333333334,
   "ci95": [
    -0.006588964059568353,
    0.42325563072623507
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 754,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 236,
   "A_unsearched_comparisons": 21130,
   "B_decisions": 750,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 238,
   "B_unsearched_comparisons": 21338
  },
  "HadschHallas": {
   "pairs": 24,
   "mean_B_minus_A": -0.875,
   "ci95": [
    -1.9769188652269645,
    0.22691886522696447
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 789,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 231,
   "A_unsearched_comparisons": 25360,
   "B_decisions": 780,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 230,
   "B_unsearched_comparisons": 25146
  },
  "Terrans": {
   "pairs": 24,
   "mean_B_minus_A": 0.3333333333333333,
   "ci95": [
    -0.2046483139302065,
    0.8713149805968732
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 924,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 254,
   "A_unsearched_comparisons": 32750,
   "B_decisions": 925,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 255,
   "B_unsearched_comparisons": 32863
  },
  "Xenos": {
   "pairs": 24,
   "mean_B_minus_A": 0.08333333333333333,
   "ci95": [
    -0.24414494417532523,
    0.41081161084199186
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 958,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 251,
   "A_unsearched_comparisons": 36540,
   "B_decisions": 962,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 252,
   "B_unsearched_comparisons": 36620
  },
  "ALL": {
   "pairs": 24,
   "mean_B_minus_A": -0.0625,
   "ci95": [
    -0.24732199065199553,
    0.12232199065199553
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 3425,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 972,
   "A_unsearched_comparisons": 115780,
   "B_decisions": 3417,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 975,
   "B_unsearched_comparisons": 115967
  }
 },
 "failures": {},
 "games_planned": 48,
 "games_complete": 48,
 "pairs_complete": 24,
 "seeds_repeated": 0,
 "single": false,
 "pairs": [
  [
   {
    "seat": 0,
    "faction": "Ambas",
    "A": 6,
    "B": 7,
    "B_minus_A": 1
   },
   {
    "seat": 1,
    "faction": "Terrans",
    "A": 0,
    "B": 6,
    "B_minus_A": 6
   },
   {
    "seat": 2,
    "faction": "HadschHallas",
    "A": 13,
    "B": 10,
    "B_minus_A": -3
   },
   {
    "seat": 3,
    "faction": "Xenos",
    "A": 10
```

<sub>agentmaco · 커밋 ebcd03b8 · 2026-12-30T14:54:35+09:00 → 2026-12-30T15:31:59+09:00</sub>
