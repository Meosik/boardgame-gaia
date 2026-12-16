# 198-oreterra2-supply-183seeds-r3 — 완료

사용자(2026-12-16 「그렇게 해봐」, E793): 관찰, A/B 아님. 197 스펙 + 3f1ed0c 다카니안 예외 1R만 + 0ee1f8e ore_terraform = 광산 하나에 테라포밍 광석 2개까지(모든 단계) + 6eae133 계획 쪽 보정(1–2R, 금지로 허용 광산이 하나도 없고 테라포밍(12) · 거리(8) 부스터 패스가 있으면 다른 부스터 패스 금지). 183 같은 12시드 × 1판 · 3R 멈춤, 196 · 197과 짝으로 읽음(lab/scratch_196_tfore.py · scratch_197_resbal.py · scratch_197_after_ban.py · scratch_197_alt.py에 run 이름만 바꿔). 읽을 것(사전 등록): ① 건강 — 완주 12/12, 오류 · 타임아웃 · 폴백 0, 최대 결정 초 ② switch_hits ore_terraform · ore_terraform_supply 수, 1–3R 광산 중 테라포밍 광석 3개 이상 낸 것 0(다카니안 1R 예외 밖) ③ 1–3R 광산 수(196: 134 · 197: 105 같은 셈법 scratch_196_tfore) — 197보다 늘어야 보정 효과, 196 근처면 회복 ④ 금지 결정 중 허용 광산 0인 결정 수(197: 68/148)와 그때 고른 것 ⑤ 첫 연방 R3 이하 /48(196: 29 · 197: 27) ⑥ 돈 > 1.8 × (광석 + 수입) 패스(197: 6/144). 한계: 1판씩, 분기 잡음 종족별 ±4. 예상 ≈10분, 제한 3시간.

종료 코드 0

```
pair-011/game-0-A03 step 132 R3 seat 1 Taklons: took 8VP+1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+2pw']; held ore0 credits0 knowledge0 qic1
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 2 seat-games: 8VP+1QIC 2, 7VP+6cr [2], 6VP+2kn [2], 8VP+2pw [2], 12VP [2], 7VP+2ore [2], TFMars:LF 12VP [1], Rebellion:LF 7VP+2pw3 [1], Twilight:LF 4VP+2ore1QIC [1], Eclipse:LF 8VP+8cr [1]
BalTaks         1 in 2 seat-games: Rebellion:LF 7VP+2pw3 1, 7VP+6cr [1], 6VP+2kn [1], 8VP+2pw [1], 12VP [1], 8VP+1QIC [1], 7VP+2ore [1]
Bescods         2 in 2 seat-games: TFMars:LF 8VP+8cr 1, Rebellion:LF tech tile 1, 7VP+6cr [2], 6VP+2kn [2], 8VP+2pw [2], 12VP [2], 8VP+1QIC [2], 7VP+2ore [2], Twilight:LF 4VP+2ore1QIC [1]
Darkanians      2 in 2 seat-games: 8VP+1QIC 1 [1], 7VP+2ore 1 [1], 7VP+6cr [2], 6VP+2kn [2], 8VP+2pw [2], 12VP [2], Rebellion:LF 8VP+8cr [1]
Firaks          1 in 2 seat-games: 8VP+1QIC 1, 7VP+6cr [1], 6VP+2kn [1], 8VP+2pw [1], 12VP [1], Eclipse:LF mine any range [1], 7VP+2ore [1]
Geodens         0 in 4 seat-games: 
Gleens          1 in 2 seat-games: 8VP+2pw 1, 7VP+6cr [1], 6VP+2kn [1], 12VP [1], TFMars:LF 4VP+4kn [1], 8VP+1QIC [1], 7VP+2ore [1]
HadschHallas    2 in 2 seat-games: 8VP+2pw 1 [1], Rebellion:LF 7VP+2pw3 1, 7VP+6cr [2], 6VP+2kn [2], 12VP [2], 8VP+1QIC [2], 7VP+2ore [2], TFMars:LF 12VP [1], Twilight:LF 4VP+2ore1QIC [1], TFMars:LF 4VP+4kn [1]
Itars           1 in 2 seat-games: 8VP+1QIC 1, 7VP+6cr [1], 6VP+2kn [1], 8VP+2pw [1], 12VP [1], 7VP+2ore [1]
Ivits           2 in 2 seat-games: 8VP+1QIC 1 [1], Eclipse:LF 4VP+4kn 1, 7VP+6cr [2], 6VP+2kn [2], 8VP+2pw [2], 12VP [2], 7VP+2ore [2], Eclipse:LF mine any range [1]
Lantids         1 in 2 seat-games: Twilight:LF 4VP+2ore1QIC 1, 7VP+6cr [1], 6VP+2kn [1], 8VP+2pw [1], 12VP [1], 8VP+1QIC [1], 7VP+2ore [1]
Moweyds         0 in 2 seat-games: 
Nevlas          1 in 2 seat-games: 7VP+2ore 1, 7VP+6cr [1], 6VP+2kn [1], 8VP+2pw [1], 12VP [1], Eclipse:LF mine any range [1]
SpaceGiants     2 in 2 seat-games: Eclipse:LF mine 3 steps 1, 8VP+1QIC 1 [1], 7VP+6cr [2], 6VP+2kn [2], 8VP+2pw [2], 12VP [2], 7VP+2ore [2], Twilight:LF 4VP+2ore1QIC [1], Eclipse:LF 12VP [1]
Taklons         1 in 4 seat-games: 8VP+1QIC 1, 7VP+6cr [1], 6VP+2kn [1], 8VP+2pw [1], 12VP [1], 7VP+2ore [1]
Terrans         4 in 6 seat-games: 8VP+1QIC 3 [1], Rebellion:LF tech tile 1, 7VP+6cr [4], 6VP+2kn [4], 12VP [4], 8VP+2pw [4], 7VP+2ore [4], Eclipse:LF mine 3 steps [1], Twilight:LF mine any range [1], Rebellion:LF 4VP+4kn [1], Rebellion:LF 7VP+2pw3 [1], Twilight:LF mine 3 steps [1], TFMars:LF 12VP [1]
Tinkeroids      2 in 2 seat-games: Eclipse:LF 4VP+4kn 1, Eclipse:LF 4VP+2ore1QIC 1, 7VP+6cr [2], 6VP+2kn [2], 8VP+2pw [2], 12VP [2], 8VP+1QIC [2], 7VP+2ore [2]
Xenos           3 in 6 seat-games: Rebellion:LF 4VP+4kn 1, 7VP+2ore 1 [2], Eclipse:LF 7VP+2pw3 1, 7VP+6cr [3], 6VP+2kn [3], 8VP+2pw [3], 12VP [3], 8VP+1QIC [3], Rebellion:LF 7VP+2pw3 [1]

by round
Ambas         R2: 8VP+1QIC 2
BalTaks       R2: Rebellion:LF 7VP+2pw3 1
Bescods       R1: Rebellion:LF tech tile 1  R3: TFMars:LF 8VP+8cr 1
Darkanians    R3: 7VP+2ore 1, 8VP+1QIC 1
Firaks        R3: 8VP+1QIC 1
Geodens       
Gleens        R2: 8VP+2pw 1
HadschHallas  R3: 8VP+2pw 1, Rebellion:LF 7VP+2pw3 1
Itars         R2: 8VP+1QIC 1
Ivits         R1: 8VP+1QIC 1, Eclipse:LF 4VP+4kn 1
Lantids       R2: Twilight:LF 4VP+2ore1QIC 1
Moweyds       
Nevlas        R3: 7VP+2ore 1
SpaceGiants   R2: 8VP+1QIC 1  R3: Eclipse:LF mine 3 steps 1
Taklons       R3: 8VP+1QIC 1
Terrans       R3: 8VP+1QIC 3, Rebellion:LF tech tile 1
Tinkeroids    R2: Eclipse:LF 4VP+2ore1QIC 1, Eclipse:LF 4VP+4kn 1
Xenos         R2: Eclipse:LF 7VP+2pw3 1, Rebellion:LF 4VP+4kn 1  R3: 7VP+2ore 1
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
   "B_decisions": 18,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 8,
   "B_unsearched_comparisons": 758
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
   "A_unsearched_comparisons": 1108,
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
   "A_decisions": 27,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 8,
   "A_unsearched_comparisons": 840,
   "B_decisions": 35,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 7,
   "B_unsearched_comparisons": 683
  },
  "Geodens": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 40,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 10,
   "A_unsearched_comparisons": 1025,
   "B_decisions": 93,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 30,
   "B_unsearched_comparisons": 3083
  },
  "Gleens": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 52,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 1612,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 
```

<sub>agentmaco · 커밋 d1a34f7c · 2026-12-16T14:25:38+09:00 → 2026-12-16T14:33:47+09:00</sub>
