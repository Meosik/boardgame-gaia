# 221-rs-queue-free-activation-r3 — 완료

221(HANDOFF E909 (ㄱ) 1단계, 220c 토론 1/1 뒤 코덱스 이상 없음 → 진행). A = teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4(206–210 스펙), B = A + 스위치 rs_queue_free(3b3b706, R1–R3: 큐에 광산이 없고 남은 광산이 전부 range_site 금지일 때 큐 버리고 그 결정에서만 range_site 해제). 시드 = 220의 8좌석이 나온 206–210 다섯 시드 quartet-a-2470 · quartet-b-5187 · quartet-c-60 · quartet-d-2145 · quartet-e-2697 × 좌석 교대 2판 = 10판, 3R에서 끝, 비교 4 · 15초 상한, 206과 같은 엔진 env. **충전 판정 없음**(5시드 · 종족별 1판은 088 읽기 선 25 밖, 단일 쌍 ±90; 토론 1/1). 읽을 것(사전 등록): (가) 발동 = B팔 결정 기록 switch_hits의 rs_queue_free 수, 종족 · 라운드별; (나) 발동 결정에서 고른 수의 종류(광산 · 그 밖), 광산이면 range_qic 필요 QIC; (다) B팔 R1–R3 광산류 건설 수 · 쓴 QIC vs A팔(같은 좌석 종족); (라) 건강: 완주 10/10, 오류 · 폴백 0, 결정 시간 A/B. 다음 단계 조건: 발동 종족마다 R1–R3에 발동 ≥2회이고 그중 광산 선택 ≥1이면 그 종족을 088 방식 별도 6시드(새 시드, 좌석 교대)로 충전 판정 A/B 후보; 발동 0이면 스위치 조건이 220c 분류보다 좁은 것(발동 ②)으로 읽고 조건 재검토. charge_rounds는 참고로만 같이 계산. 예상: 205b 24판 17분 기준 10판 ≈8분 + 빌드 ≈5분 → ≈15분, 제한 1시간.

종료 코드 0

```
| BalTaks | 1 | +1.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 8 / 13 |
| Bescods | 1 | -6.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 9 / 8 |
| Darkanians | 1 | -1.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 9 / 11 |
| Firaks | 1 | -7.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 11 / 10 |
| Geodens | 1 | -2.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 10 / 10 |
| Gleens | 1 | +8.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 10 / 11 |
| HadschHallas | 1 | +4.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 13 / 12 |
| Itars | 1 | -1.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 9 / 13 |
| Ivits | 1 | +5.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 9 / 12 |
| Lantids | 1 | +3.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 10 / 11 |
| Moweyds | 1 | -13.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 9 / 9 |
| Nevlas | 1 | +0.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 7 / 9 |
| SpaceGiants | 1 | +5.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 9 / 11 |
| Taklons | 1 | -2.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 8 / 7 |
| Terrans | 2 | -1.0 | [-64.5, +62.5] | 0 | 0 | 0 / 0 | 0 / 0 | 23 / 29 |
| Tinkeroids | 1 | -4.0 | — | 0 | 0 | 0 / 0 | 0 / 0 | 10 / 14 |
| Xenos | 2 | -3.0 | [-91.9, +85.9] | 0 | 0 | 0 / 0 | 0 / 0 | 20 / 24 |
| **전체 (좌석 평균)** | 5 | -0.8 | [-4.6, +3.1] | 0 | 0 | 0 / 0 | 0 / 0 | 192 / 223 |

Charges gained, rounds 1-3 (round-1 start to round-4 start, 1 VP = 1.5 charges; 10 games reached round 4, 0 of them did not finish)
faction   pairs       A       B     B-A  95% CI
Ambas         1    77.0    94.8   +17.8  [+nan, +nan]
BalTaks       1   134.7   111.4   -23.4  [+nan, +nan]
Bescods       1   240.5   245.3    +4.8  [+nan, +nan]
Darkanians     1    87.9    86.3    -1.5  [+nan, +nan]
Firaks        1   172.8   153.3   -19.6  [+nan, +nan]
Geodens       1   115.1   102.1   -13.0  [+nan, +nan]
Gleens        1   123.1   131.4    +8.2  [+nan, +nan]
HadschHallas     1   248.6   211.5   -37.1  [+nan, +nan]
Itars         1   163.1   163.7    +0.7  [+nan, +nan]
Ivits         1   155.8   169.3   +13.6  [+nan, +nan]
Lantids       1   105.2    79.4   -25.9  [+nan, +nan]
Moweyds       1   106.6   100.8    -5.9  [+nan, +nan]
Nevlas        1    37.3    47.9   +10.6  [+nan, +nan]
SpaceGiants     1   167.6   155.3   -12.3  [+nan, +nan]
Taklons       1    98.1    88.1   -10.0  [+nan, +nan]
Terrans       2    95.3   120.3   +25.0  [+6.3, +43.8]
Tinkeroids     1    83.9   166.6   +82.8  [+nan, +nan]
Xenos         2   155.0   128.6   -26.5  [-87.1, +34.2]
ALL           5                    -0.6  [-10.5, +9.2]
```

지표

```json
{
 "factions": {
  "Ambas": {
   "pairs": 1,
   "mean_B_minus_A": 3,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 19,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 8,
   "A_unsearched_comparisons": 748,
   "B_decisions": 21,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 9,
   "B_unsearched_comparisons": 835
  },
  "BalTaks": {
   "pairs": 1,
   "mean_B_minus_A": 1,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 31,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 8,
   "A_unsearched_comparisons": 738,
   "B_decisions": 35,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 13,
   "B_unsearched_comparisons": 1206
  },
  "Bescods": {
   "pairs": 1,
   "mean_B_minus_A": -6,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 30,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 871,
   "B_decisions": 35,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 8,
   "B_unsearched_comparisons": 860
  },
  "Darkanians": {
   "pairs": 1,
   "mean_B_minus_A": -1,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 33,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 9,
   "A_unsearched_comparisons": 736,
   "B_decisions": 41,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 11,
   "B_unsearched_comparisons": 908
  },
  "Firaks": {
   "pairs": 1,
   "mean_B_minus_A": -7,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 50,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 11,
   "A_unsearched_comparisons": 1196,
   "B_decisions": 37,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 10,
   "B_unsearched_comparisons": 1050
  },
  "Geodens": {
   "pairs": 1,
   "mean_B_minus_A": -2,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 33,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 10,
   "A_unsearched_comparisons": 959,
   "B_decisions": 38,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 10,
   "B_unsearched_comparisons": 926
  },
  "Gleens": {
   "pairs": 1,
   "mean_B_minus_A": 8,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 29,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 10,
   "A_unsearched_comparisons": 985,
   "B_decisions": 26,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 11,
   "B_unsearched_comparisons": 1135
  },
  "Hads
```

<sub>agentmaco · 커밋 54b9bbc0 · 2027-01-01T15:23:23+09:00 → 2027-01-01T15:30:46+09:00</sub>
