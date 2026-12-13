# 182-baltaks-advtile-compare — 완료

E666/E679 다음 단계(사용자 12-13 「다른 종족 스위치 다 구현하고 시작햐」): 발타크 고급 타일 선택 때 다른 고급 타일이 탐색 비교(비교 4칸)에 드는지. 쿼텟 b quartet-b-5187(재사용 시드 — 진단 한 판이라 판정용 아님), 네 좌석 teacher_current + place_rules · own3 · baltaks_rules, 비교 4 · 60초 · 2프로세스, 6라운드 끝까지. 사전 등록: ① 건강 — 완주, 오류 · 타임아웃 0 ② 발타크 고급 타일 결정 수 ③ 결정마다 완료 비교 수(4/4인지)와 그중 고급 타일 수가 2종 이상인 결정 비율 — 2종 이상이 대부분이면 탐색이 고급 타일을 비교하고 있으니 선호 순서(LEAD_ADVANCED)는 보류, 대부분 1종 이하면 선호 순서 구현을 제안. 예상 ≈1시간, 제한 3시간. 토론 1/1 수정: 판정 분모는 합법 후보에 고급 타일이 2종 이상인 결정만(없으면 판단 보류), 재분석도 spec parallel 2 적용.

종료 코드 0

```
   Compiling pyo3-build-config v0.23.5
   Compiling pyo3-ffi v0.23.5
   Compiling pyo3-macros-backend v0.23.5
   Compiling pyo3 v0.23.5
   Compiling pyo3-macros v0.23.5
   Compiling gaia-rl v0.1.0 (/home/sohegi/projects/gaia-lab/gaia-rl)
    Finished `release` profile [optimized] target(s) in 10.26s
/home/sohegi/projects/gaia-lab/gaia-rl/runs/lab-182-baltaks-advtile-compare-engine/gaia_rl/__init__.py 8219ed51c05d8b9485553c1278a771d860c760c27639218f0cae42aba1ae95d4
{"game": "runs/lab-182-baltaks-advtile-compare/pair-000/game-0-A02", "complete": true, "scores": {"0": 131, "1": 125, "2": 101, "3": 70}, "failure": null}
| 종족 | 완료 쌍 | 평균 점수 차이 (B−A) | 95% 신뢰구간 | 오류 중단 판 | 타임아웃 중단 판 | 폴백 타임아웃 결정 A / B | 연방 후보 누락 A / B | 비교 미탐색 결정 A / B |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| BalTaks | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 21 |
| Bescods | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 21 / 0 |
| Gleens | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 0 / 21 |
| Itars | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 19 / 0 |
| **전체 (좌석 평균)** | 0 | — | — | 0 | 0 | 0 / 0 | 0 / 0 | 40 / 42 |

BalTaks advanced-tile decisions: 1; eligible (2+ distinct advanced tiles legal): 1; with 2+ advanced tiles compared: 0; verdict: not_compared; completed comparisons per decision: [0]
```

지표

```json
{
 "steps": [
  {
   "step": 190,
   "round": 4,
   "chosen_tech_tile_choice": {
    "kind": "Advanced",
    "track": "ArtificialIntelligence",
    "covered_tile": 11,
    "advance_track": "Economy"
   },
   "chosen_tile": 10,
   "advanced_candidates": 48,
   "advanced_candidate_tiles": [
    "10",
    "17",
    "8"
   ],
   "advanced_by_index": {
    "33": 10,
    "34": 10,
    "35": 10,
    "36": 10,
    "37": 10,
    "38": 10,
    "39": 10,
    "40": 10,
    "41": 10,
    "42": 10,
    "43": 10,
    "44": 10,
    "45": 10,
    "46": 10,
    "47": 10,
    "48": 10,
    "49": 8,
    "50": 8,
    "51": 8,
    "52": 8,
    "53": 8,
    "54": 8,
    "55": 8,
    "56": 8,
    "57": 8,
    "58": 8,
    "59": 8,
    "60": 8,
    "61": 8,
    "62": 8,
    "63": 8,
    "64": 8,
    "65": 17,
    "66": 17,
    "67": 17,
    "68": 17,
    "69": 17,
    "70": 17,
    "71": 17,
    "72": 17,
    "73": 17,
    "74": 17,
    "75": 17,
    "76": 17,
    "77": 17,
    "78": 17,
    "79": 17,
    "80": 17
   },
   "eligible": true,
   "comparisons_completed": 0,
   "comparisons_advanced_first": 0,
   "advanced_tiles_compared": []
  }
 ],
 "explain_text": "",
 "summary": {
  "decisions": 1,
  "eligible_decisions": 1,
  "decisions_with_2plus_advanced_compared": 0,
  "comparisons_completed_per_decision": [
   0
  ],
  "verdict": "not_compared"
 }
}
```

<sub>agentmaco · 커밋 986e6816 · 2026-12-13T16:58:15+09:00 → 2026-12-13T17:18:30+09:00</sub>
