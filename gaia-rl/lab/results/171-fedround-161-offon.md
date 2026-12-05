# 171-fedround-161-offon — 완료

161 라인업 판을 fed_round_keep 끔 · 켬 교사로 한 판씩(관찰; E597 (ㄱ), 코덱스 이상 없음 진행). 170은 163 판에서 첫 연방 큐가 1걸음뿐이라 끔/켬이 갈릴 자리가 없었다(320/320 같은 수) → 169r이 끔/켬 갈림을 본 161 라인업(e362-20388 Bescods/Itars/BalTaks/Xenos)에서 다시. off = `…_qicore` cap60-p2, on = `…_qicore-fedround` cap60-p2, 두 교사 차이는 fed_round_keep 하나(4좌석 같은 교사). 맵 · 시드 · 종족 · 예산(비교 4, 60초, 2프로세스) · 엔진 사본 같음, off 먼저 on 다음, 결과 runs/lab-171-fedround-161-offon/{off,on}(metrics = on). 엔진 사본 runs/lab-171-fedround-161-offon-engine, 재생 분석은 그 폴더를 sys.path 맨 앞에. 판정 없음(한 판씩, 잡음과 분리 못 함). 볼 것(정리 턴): ① 건강 둘 다(complete, 오류 · 타임아웃 · 폴백 0, 60초 초과 수, 시간) ② off 대 on 첫 갈림 결정(step · 라운드 · 좌석, chosen/digest 대조) — 갈림이 없으면 활성 0으로 읽음 ③ fed-queue가 이긴 결정 수 · 각 큐의 남은 걸음 수(on에서 라운드 큐가 이어 둔 것) ④ 좌석별 첫 연방 라운드 · 연방 수 · ≥3 좌석 ⑤ 1–3R 충전(charge_rounds.py) 좌석별 off · on. 최종 VP는 참고. 예상 ≈1–1.5시간(빌드 포함), 제한 4시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.06s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-171-fedround-161-offon-engine/gaia_rl/__init__.py 3f075cf931618e3c88fd6e77ccc1a4cda9dbd7de5d622f87d6e0aedff263f210
{"game": "runs/lab-171-fedround-161-offon/off/pair-000/game-0-A02", "complete": true, "scores": {"0": 126, "1": 77, "2": 124, "3": 94}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 20 / 0 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 14 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 16 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 14 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 34 / 30 |

{"game": "runs/lab-171-fedround-161-offon/on/pair-000/game-0-A02", "complete": true, "scores": {"0": 115, "1": 81, "2": 132, "3": 95}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 18 / 0 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 15 / 0 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 18 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 14 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 33 / 32 |

```

지표

```json
{
 "factions": {
  "BalTaks": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 96,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 18,
   "A_unsearched_comparisons": 3476,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Bescods": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 81,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 15,
   "A_unsearched_comparisons": 1451,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Itars": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 74,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 18,
   "B_unsearched_comparisons": 2207
  },
  "Xenos": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 0,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 0,
   "A_unsearched_comparisons": 0,
   "B_decisions": 82,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 14,
   "B_unsearched_comparisons": 2167
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 177,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 33,
   "A_unsearched_comparisons": 4927,
   "B_decisions": 156,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 32,
   "B_unsearched_comparisons": 4374
  }
 },
 "failures": {},
 "games_planned": 1,
 "games_complete": 1,
 "pairs_complete": 0,
 "seeds_repeated": 0,
 "single": true,
 "pairs": []
}
```

<sub>agentmaco · 커밋 59a12988 · 2026-12-05T20:45:21+09:00 → 2026-12-05T21:45:47+09:00</sub>
