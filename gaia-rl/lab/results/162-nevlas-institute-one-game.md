# 162-nevlas-institute-one-game — 완료

네블라가 들어간 한 판(관찰; 사용자 2026-12-04 「그렇게 해. 코드 작성할거 다 하고, 게임 돌려」, 이론 단계 한 판 예외; HANDOFF E555). 161과 같은 맵 · 예산(비교 4, 60초), 아이타 자리에 네블라(모행성 색이 같음). 161 공장(…_bigfirst_order)과 다른 것: idle_credit(E551) · big_first가 네블라의 1R 의회도 지킴(E555) · 엔진에 네블라 의회 변환 「4파워 → 1광석 + 1돈」(PowerToOreAndCredit, 토큰 2개). 엔진은 이 작업이 새로 빌드해 runs/lab-162-nevlas-institute-one-game-engine에 사본을 두고 그것만 씀: lab에 설치된 엔진은 그대로. **이 판을 재생하는 분석은 PYTHONPATH/sys.path 앞에 그 사본 폴더를 놓을 것**(의회 네블라 차례의 후보 번호가 설치된 엔진과 다름). 판정 없음(한 판, 종족과 규칙이 함께 바뀜). 볼 것(정리 턴): ① 건강: complete true, 오류 · 타임아웃 · 폴백 0, 걸린 시간(161과 나란히), 결정 시간 평균 · 최대 · 60초 초과 ② 네블라: 의회 라운드(목표 1R; E554의 26판 중 3판만 지음), 그 뒤 연구소 · 아카데미 시점, 첫 연방 라운드 ③ 네블라의 파워: PowerToOreAndCredit를 쓴 수와 그때 모자란 자원, 변환마다 낸 토큰, 3그릇 → 지식 능력을 쓴 수와 라운드, 의회 능력으로 한 파워 행동 ④ 네블라의 파워 변환 후보 수(`lab/scratch_power_bundle.py`, 새 엔진 사본으로) ⑤ 좌석별 연방 수 · 라운드 · 최종 전력(목표 좌석마다 연방 3) ⑥ 1–3R 충전(`lab/scratch_151d_charges.py`), 다른 세 종족은 161과 나란히(상대가 바뀌어 규칙 효과로 읽지 않음) ⑦ idle_credit: 1–5R에 쓸 데 없이 파워를 돈으로 바꾼 수 ⑧ 연방이 3 미만인 좌석마다 막힌 까닭. 최종 VP는 참고. 예상 ≈1–1.5시간(빌드 몇 분 포함), 제한 4시간.

종료 코드 0

```
   Compiling pyo3-build-config v0.23.5
   Compiling pyo3-ffi v0.23.5
   Compiling pyo3-macros-backend v0.23.5
   Compiling pyo3 v0.23.5
   Compiling pyo3-macros v0.23.5
   Compiling gaia-rl v0.1.0 (/home/sohegi/projects/gaia-lab/gaia-rl)
    Finished `release` profile [optimized] target(s) in 10.27s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-162-nevlas-institute-one-game-engine/gaia_rl/__init__.py 3f075cf931618e3c88fd6e77ccc1a4cda9dbd7de5d622f87d6e0aedff263f210
{"game": "runs/lab-162-nevlas-institute-one-game/pair-000/game-0-A02", "complete": true, "scores": {"0": 117, "1": 74, "2": 97, "3": 102}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 16 / 0 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 18 / 0 |
| Nevlas | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 20 |
| Xenos | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 13 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 34 / 33 |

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
   "A_decisions": 95,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 16,
   "A_unsearched_comparisons": 2205,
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
   "A_decisions": 85,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 18,
   "A_unsearched_comparisons": 2142,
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
   "B_decisions": 65,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 20,
   "B_unsearched_comparisons": 1874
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
   "B_decisions": 76,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 13,
   "B_unsearched_comparisons": 1700
  },
  "ALL": {
   "pairs": 0,
   "mean_B_minus_A": null,
   "ci95": null,
   "error_games": 0,
   "timeout_games": 0,
   "A_decisions": 180,
   "A_fallback_timeouts": 0,
   "A_federation_limit_hits": 0,
   "A_unsearched_decisions": 34,
   "A_unsearched_comparisons": 4347,
   "B_decisions": 141,
   "B_fallback_timeouts": 0,
   "B_federation_limit_hits": 0,
   "B_unsearched_decisions": 33,
   "B_unsearched_comparisons": 3574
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

<sub>agentmaco · 커밋 65bbe455 · 2026-12-04T21:57:11+09:00 → 2026-12-04T22:33:45+09:00</sub>
