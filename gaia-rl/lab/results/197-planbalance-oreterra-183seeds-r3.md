# 197-planbalance-oreterra-183seeds-r3 — 완료

사용자(2026-12-16 「1. 지우고 2. 아직도 테라포밍에 2 3광석 쓰는거 금지안된건가? … 4. 진행해」, E788): 관찰, A/B 아님. 196 스펙 + d75081b resource_balance 비율을 건설 단계별(credit_ratio, 룰북 건물 비용: 시작 2.17 · 교역소 뒤 1.75 · 연구소 뒤 1.47) + 5408d4e owner_bans upgrade_ore 삭제 · ore_terraform(테라포밍 0–1단계에서 3광석 단계를 낸 광산 금지, 다카니안 테라포밍 공급 0이면 예외; C1 B01-S47 · SH03-S05). 183 같은 12시드 × 1판 · 3R 멈춤, 196과 짝으로 읽음(lab/scratch_196_resbal.py · scratch_196_tfore.py · scratch_196_watch.py에 run 이름만 바꿔). 읽을 것(사전 등록): ① 건강 — 완주 12/12, 오류 · 타임아웃 · 폴백 0, 최대 결정 초 ② switch_hits ore_terraform 수, 1–3R 광석 테라포밍 광산(196: 다카니안 6/6 · 제노스 4/14 · 전체 34) — 다카니안 예외 밖은 0이어야 ③ 1–3R 광산 수 종족별(196 대비 크게 줄면 금지가 확장을 막는 것) ④ 패스 때 돈 > 비율 × (광석 + 광석 수입) 좌석-라운드(196 기준 1.8로 11/144; 같은 1.8 잣대로도 셈) ⑤ 첫 연방 R3 이하 /48(196: 29) ⑥ 충전 참고. 한계: 1판씩, 분기 잡음 ±4. 예상 ≈10분, 제한 3시간.

종료 코드 0

```
pair-011/game-0-A03 step 130 R3 seat 1 Taklons: took Twilight:LF 4VP+2ore1QIC; passed over ['12VP', '6VP+2kn', '7VP+2ore', '7VP+6cr', '8VP+1QIC', '8VP+2pw']; held ore2 credits1 knowledge1 qic0
federation tokens taken per faction (count, and in brackets how often that token was legal but another was taken)
Ambas           2 in 2 seat-games: 8VP+1QIC 2, 6VP+2kn [2], 8VP+2pw [2], 7VP+6cr [2], 12VP [2], 7VP+2ore [2], TFMars:LF 12VP [1], Eclipse:LF 8VP+8cr [1], Rebellion:LF 7VP+2pw3 [1], Twilight:LF 4VP+2ore1QIC [1]
BalTaks         1 in 2 seat-games: Rebellion:LF 7VP+2pw3 1, 6VP+2kn [1], 8VP+2pw [1], 7VP+6cr [1], 12VP [1], 7VP+2ore [1], 8VP+1QIC [1]
Bescods         2 in 2 seat-games: TFMars:LF 8VP+8cr 1, Rebellion:LF tech tile 1, 6VP+2kn [2], 8VP+2pw [2], 7VP+6cr [2], 12VP [2], 7VP+2ore [2], 8VP+1QIC [2], Twilight:LF 4VP+2ore1QIC [1]
Darkanians      1 in 2 seat-games: 8VP+1QIC 1, 6VP+2kn [1], 8VP+2pw [1], 7VP+6cr [1], 12VP [1], 7VP+2ore [1]
Firaks          1 in 2 seat-games: 8VP+1QIC 1, 6VP+2kn [1], 8VP+2pw [1], 7VP+6cr [1], 12VP [1], Eclipse:LF mine any range [1], 7VP+2ore [1]
Geodens         0 in 4 seat-games: 
Gleens          1 in 2 seat-games: 8VP+2pw 1, 6VP+2kn [1], 7VP+6cr [1], 12VP [1], TFMars:LF 4VP+4kn [1], 7VP+2ore [1], 8VP+1QIC [1]
HadschHallas    2 in 2 seat-games: 8VP+2pw 1 [1], Rebellion:LF 7VP+2pw3 1, 6VP+2kn [2], 7VP+6cr [2], 12VP [2], 7VP+2ore [2], 8VP+1QIC [2], TFMars:LF 12VP [1], Twilight:LF 4VP+2ore1QIC [1], TFMars:LF 4VP+4kn [1]
Itars           1 in 2 seat-games: 8VP+1QIC 1, 6VP+2kn [1], 8VP+2pw [1], 7VP+6cr [1], 12VP [1], 7VP+2ore [1]
Ivits           2 in 2 seat-games: 8VP+1QIC 1 [1], Eclipse:LF 4VP+4kn 1, 6VP+2kn [2], 8VP+2pw [2], 7VP+6cr [2], 12VP [2], 7VP+2ore [2], Eclipse:LF mine any range [1]
Lantids         1 in 2 seat-games: Twilight:LF 4VP+2ore1QIC 1, 6VP+2kn [1], 8VP+2pw [1], 7VP+6cr [1], 12VP [1], 7VP+2ore [1], 8VP+1QIC [1]
Moweyds         0 in 2 seat-games: 
Nevlas          1 in 2 seat-games: 7VP+2ore 1, 6VP+2kn [1], 8VP+2pw [1], 7VP+6cr [1], 12VP [1], Eclipse:LF mine any range [1]
SpaceGiants     2 in 2 seat-games: Eclipse:LF mine 3 steps 1, 8VP+1QIC 1 [1], 6VP+2kn [2], 8VP+2pw [2], 7VP+6cr [2], 12VP [2], 7VP+2ore [2], Twilight:LF 4VP+2ore1QIC [1], Eclipse:LF 12VP [1]
Taklons         1 in 4 seat-games: Twilight:LF 4VP+2ore1QIC 1, 6VP+2kn [1], 8VP+2pw [1], 7VP+6cr [1], 12VP [1], 7VP+2ore [1], 8VP+1QIC [1]
Terrans         4 in 6 seat-games: 8VP+1QIC 3 [1], Rebellion:LF tech tile 1, 6VP+2kn [4], 8VP+2pw [4], 7VP+6cr [4], 12VP [4], 7VP+2ore [4], Twilight:LF mine any range [1], Eclipse:LF mine 3 steps [1], Rebellion:LF 4VP+4kn [1], Rebellion:LF 7VP+2pw3 [1], Twilight:LF mine 3 steps [1], TFMars:LF 12VP [1]
Tinkeroids      2 in 2 seat-games: Eclipse:LF 4VP+4kn 1, Eclipse:LF 4VP+2ore1QIC 1, 6VP+2kn [2], 8VP+2pw [2], 7VP+6cr [2], 12VP [2], 7VP+2ore [2], 8VP+1QIC [2]
Xenos           3 in 6 seat-games: Rebellion:LF 4VP+4kn 1, 7VP+2ore 1 [2], Eclipse:LF 7VP+2pw3 1, 6VP+2kn [3], 8VP+2pw [3], 7VP+6cr [3], 12VP [3], 8VP+1QIC [3], Rebellion:LF 7VP+2pw3 [1]

by round
Ambas         R2: 8VP+1QIC 2
BalTaks       R2: Rebellion:LF 7VP+2pw3 1
Bescods       R1: Rebellion:LF tech tile 1  R3: TFMars:LF 8VP+8cr 1
Darkanians    R3: 8VP+1QIC 1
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
Taklons       R3: Twilight:LF 4VP+2ore1QIC 1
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
   "A_decisions": 18,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 997,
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
   "B_decisions": 91,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 30,
   "B_unsearched_comparisons": 3086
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
   "A_unsearched_decisions": 17,
   "A_unsearched_comparisons": 1704,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 
```

<sub>agentmaco · 커밋 c597789e · 2026-12-16T09:26:28+09:00 → 2026-12-16T09:34:40+09:00</sub>
