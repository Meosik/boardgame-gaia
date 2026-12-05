# 170-fedround-one-game — 완료

163과 같은 판을 fed_round_keep 켠 교사로 한 판(관찰; E590 (4) 사용자 「기본으로 키고 추천대로 한 후 괜찮으면 겜 돌려」, 169r 깨끗 · 해 없음 → E595 (ㄱ), 코덱스 이상 없음 진행). 163과 다른 것은 공장 접미사 _fedround(E584 fed_round_keep, 연방 큐를 라운드 큐 안에서 지킴) 하나뿐 — 맵 · 시드 · 종족 · 예산(비교 4, 60초, 2프로세스) · 엔진 사본 만드는 법 같음. 엔진 사본은 runs/lab-170-fedround-one-game-engine, 이 판을 재생하는 분석은 그 사본 폴더를 sys.path 맨 앞에 놓을 것. 판정 없음(한 판, 잡음과 분리 못 함). 볼 것(정리 턴, 163과 나란히): ① 건강: complete true, 오류 · 타임아웃 · 폴백 0, 걸린 시간(163 24분), 60초 초과 결정 ② 좌석별 첫 연방 라운드 · 연방 수 · ≥3 좌석(163: 2 · 2 · 2 · 3, ≥3 1/4) ③ 라운드 큐가 연방 큐에 깨진 차례 수와 연방 큐 결성이 라운드 큐 안 자기 순서로 둔 차례 ④ 첫 연방 선언 앞 이상한 수(같은 라운드에 결성 가능했는데 미룬 차례) ⑤ 1–3R 충전(표준 charge_rounds.py; 163 고친 집계 205.0 · 141.3 · 169.2 · 105.8). 최종 VP는 참고. 예상 ≈40분–1.5시간(빌드 포함), 제한 4시간.

종료 코드 0

```
    Finished `release` profile [optimized] target(s) in 0.07s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-170-fedround-one-game-engine/gaia_rl/__init__.py 3f075cf931618e3c88fd6e77ccc1a4cda9dbd7de5d622f87d6e0aedff263f210
{"game": "runs/lab-170-fedround-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 91, "1": 109, "2": 100, "3": 86}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 15 / 0 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 14 / 0 |
| Nevlas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 19 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 12 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 29 / 31 |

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
   "A_decisions": 90,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 15,
   "A_unsearched_comparisons": 1500,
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
   "A_decisions": 64,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 14,
   "A_unsearched_comparisons": 1281,
   "B_decisions": 0,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 0,
   "B_unsearched_comparisons": 0
  },
  "Nevlas": {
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
   "B_decisions": 87,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 19,
   "B_unsearched_comparisons": 1526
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
   "B_decisions": 79,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 12,
   "B_unsearched_comparisons": 1683
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 154,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 29,
   "A_unsearched_comparisons": 2781,
   "B_decisions": 166,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 31,
   "B_unsearched_comparisons": 3209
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

<sub>agentmaco · 커밋 616ba5f3 · 2026-12-05T20:14:58+09:00 → 2026-12-05T20:40:16+09:00</sub>
