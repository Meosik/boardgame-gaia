# 223-rs-queue-free-stage2-r3 — 완료

E912 ⏩(222 부분 결과 뒤 코덱스 이상 없음, 메모: 제노스 판정은 e 조합 한정 · 광산 변경 재현 기록). 221 2단계(E911 (ㄴ); 222에서 비광산으로 바뀜 12/32, 발타크 4건을 다 더해도 16 < 18이라 스위치 좁히지 않음). A = teacher-current-allrules-advlead-bigbooster-cmp4-cap15-p4, B = A + rs_queue_free(3b3b706). 후보 다섯 종족 = 발타크 · 아이타(쿼텟 b) · 파이락(a) · 스페이스 자이언트 · 제노스(e). 새 시드 쿼텟 a · b · e 각 6개(미사용) × 좌석 교대 = 36판, R1–R3(stop 3), 비교 4 · 15초, 221과 같은 엔진 env. 판정: 1–3R 충전 종족별 B−A(6쌍, 95% CI, 쌍 부호 n/6) — B−A ≥ +25(088 읽기 선)이고 B>A ≥4/6이면 그 종족 채택 후보, ≤ −25면 그 종족 해롭다, 그 사이는 읽을 수 없음(동일 코드 흔들림 ±30). 제노스는 쿼텟 e 6쌍에만 있으니 판정이 e 조합에 한정됨(221의 제노스 광산 변경은 c 판, e 판 발동 1건은 업그레이드 — 코덱스 메모). 나머지 일곱 종족(아이비츠 · 란티다 · 네블라 · 매드 안드로이드 · 글린 · 다카니안 · 테란)은 참고만. 함께 볼 것: 종족별 rs_queue_free 발동 수와 발동 결정에서 고른 광산 수(lab/scratch_221_hits.py 방식, 제노스 광산 변경이 e에서 재현되는지 포함), R1–R3 광산 선택 수 A/B, 건강(완주 36/36, 오류 · 폴백 0, 결정 시간 A/B). 예상: 221 10판 7분 → 36판 ≈27분 + 빌드 ≈5분 ≈35분, 제한 2시간.

종료 코드 0

```
{"game": "runs/lab-223-rs-queue-free-stage2-r3/pair-012/game-1-A13", "complete": true, "scores": {"0": 32, "1": 2, "2": 7, "3": 14}, "failure": null}
{"game": "runs/lab-223-rs-queue-free-stage2-r3/pair-014/game-1-A12", "complete": true, "scores": {"0": 12, "1": 1, "2": 18, "3": 26}, "failure": null}
{"game": "runs/lab-223-rs-queue-free-stage2-r3/pair-014/game-0-A03", "complete": true, "scores": {"0": 6, "1": 3, "2": 19, "3": 20}, "failure": null}
{"game": "runs/lab-223-rs-queue-free-stage2-r3/pair-015/game-0-A13", "complete": true, "scores": {"0": 16, "1": 17, "2": 5, "3": 7}, "failure": null}
{"game": "runs/lab-223-rs-queue-free-stage2-r3/pair-017/game-0-A12", "complete": true, "scores": {"0": 4, "1": 0, "2": 10, "3": 25}, "failure": null}
{"game": "runs/lab-223-rs-queue-free-stage2-r3/pair-016/game-0-A01", "complete": true, "scores": {"0": 9, "1": 17, "2": 4, "3": 23}, "failure": null}
{"game": "runs/lab-223-rs-queue-free-stage2-r3/pair-016/game-1-A23", "complete": true, "scores": {"0": 3, "1": 8, "2": 18, "3": 11}, "failure": null}
{"game": "runs/lab-223-rs-queue-free-stage2-r3/pair-017/game-1-A03", "complete": true, "scores": {"0": 1, "1": 14, "2": 10, "3": 11}, "failure": null}
{"game": "runs/lab-223-rs-queue-free-stage2-r3/pair-015/game-1-A02", "complete": true, "scores": {"0": 12, "1": 23, "2": 3, "3": 12}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 5 | +3.8 | [+0.4, +7.2] | 1 | 0 | 0 / 0 | 0 / 0 | 55 / 69 |
| Bescods | 5 | -3.6 | [-13.6, +6.4] | 1 | 0 | 0 / 0 | 0 / 0 | 59 / 59 |
| Darkanians | 6 | +1.8 | [-6.6, +10.3] | 0 | 0 | 0 / 0 | 0 / 0 | 59 / 57 |
| Firaks | 6 | -2.3 | [-6.5, +1.8] | 0 | 0 | 0 / 0 | 0 / 0 | 46 / 58 |
| Gleens | 5 | +1.2 | [-1.8, +4.2] | 1 | 0 | 0 / 0 | 0 / 0 | 47 / 58 |
| Itars | 5 | +0.0 | [-8.1, +8.1] | 1 | 0 | 0 / 0 | 0 / 0 | 60 / 60 |
| Ivits | 6 | -3.0 | [-6.7, +0.7] | 0 | 0 | 0 / 0 | 0 / 0 | 61 / 66 |
| Lantids | 6 | -1.3 | [-3.9, +1.2] | 0 | 0 | 0 / 0 | 0 / 0 | 51 / 52 |
| Nevlas | 6 | +1.2 | [-3.7, +6.1] | 0 | 0 | 0 / 0 | 0 / 0 | 60 / 59 |
| SpaceGiants | 6 | +5.0 | [+0.7, +9.3] | 0 | 0 | 0 / 0 | 0 / 0 | 54 / 65 |
| Terrans | 6 | -1.5 | [-7.6, +4.6] | 0 | 0 | 0 / 0 | 0 / 0 | 70 / 84 |
| Xenos | 6 | +2.8 | [-7.4, +13.1] | 0 | 0 | 0 / 0 | 0 / 0 | 82 / 80 |
| **전체 (좌석 평균)** | 17 | +0.3 | [-1.4, +2.0] | 1 | 0 | 0 / 0 | 0 / 0 | 704 / 767 |

Charges gained, rounds 1-3 (round-1 start to round-4 start, 1 VP = 1.5 charges; 35 games reached round 4, 0 of them did not finish)
faction   pairs       A       B     B-A  95% CI
BalTaks       5   128.4   142.8   +14.4  [-4.8, +33.6]
Bescods       5   176.7   169.6    -7.1  [-29.7, +15.4]
Darkanians     6   103.1    98.4    -4.7  [-21.4, +12.1]
Firaks        6    84.0    80.4    -3.5  [-26.1, +19.0]
Gleens        5   135.2   136.5    +1.4  [-7.9, +10.7]
Itars         5   141.4   153.3   +11.9  [-16.5, +40.3]
Ivits         6   183.3   182.0    -1.3  [-24.9, +22.3]
Lantids       6   110.6   114.3    +3.7  [-19.7, +27.1]
Nevlas        6    91.9    89.0    -2.9  [-47.6, +41.8]
SpaceGiants     6   170.4   170.8    +0.4  [-19.8, +20.7]
Terrans       6   165.1   148.6   -16.5  [-75.5, +42.5]
Xenos         6   190.3   203.2   +12.9  [-69.7, +95.6]
ALL          17                    +0.5  [-8.0, +8.9]
```

지표

```json
{
 "factions": {
  "BalTaks": {
   "pairs": 5,
   "mean_B_minus_A": 3.8,
   "ci95": [
    0.35452223484866296,
    7.245477765151337
   ],
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 207,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 55,
   "A_unsearched_comparisons": 4982,
   "B_decisions": 226,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 69,
   "B_unsearched_comparisons": 6187
  },
  "Bescods": {
   "pairs": 5,
   "mean_B_minus_A": -3.6,
   "ci95": [
    -13.633690015823133,
    6.433690015823133
   ],
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 177,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 59,
   "A_unsearched_comparisons": 5879,
   "B_decisions": 153,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 59,
   "B_unsearched_comparisons": 5967
  },
  "Darkanians": {
   "pairs": 6,
   "mean_B_minus_A": 1.8333333333333333,
   "ci95": [
    -6.625317566369508,
    10.291984233036175
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 166,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 59,
   "A_unsearched_comparisons": 5143,
   "B_decisions": 178,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 57,
   "B_unsearched_comparisons": 4984
  },
  "Firaks": {
   "pairs": 6,
   "mean_B_minus_A": -2.3333333333333335,
   "ci95": [
    -6.460520572845359,
    1.793853906178692
   ],
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 130,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 46,
   "A_unsearched_comparisons": 4832,
   "B_decisions": 126,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 58,
   "B_unsearched_comparisons": 6210
  },
  "Gleens": {
   "pairs": 5,
   "mean_B_minus_A": 1.2,
   "ci95": [
    -1.7644321650666146,
    4.164432165066614
   ],
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 141,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 47,
   "A_unsearched_comparisons": 4772,
   "B_decisions": 187,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 58,
   "B_unsearched_comparisons": 5912
  },
  "Itars": {
   "pairs": 5,
   "mean_B_minus_A": 0,
   "ci95": [
    -8.094658923543516,
    8.094658923543516
   ],
   "error_games": 1,
   "timeout_games": 0,
   "A_decisions": 198,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 60,
   "A_unsearched_comparisons": 6798,
   "B_decisions": 191,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 60,
   "B_unsearched_comparisons": 7478
  },
  "Ivits": {
   "pairs": 6,
   "mean_B_minus_A": -3,
   "ci95": [
    -6.695
```

<sub>agentmaco · 커밋 11e1dd3d · 2027-01-01T22:59:51+09:00 → 2027-01-01T23:25:04+09:00</sub>
