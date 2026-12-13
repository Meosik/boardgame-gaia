# 183-best-replay — 183 최고 판 리플레이 게시 (command, 게임 없음)

- A/B: 없음(리플레이 내보내기만). 부품: 없음. 자료 id: 없음.
- 큐 이유: 사용자 「그냥 가장 잘 나온판 하나 골라서 리플레이 올려봐」(2026-12-13).
- 고른 판: 183 12판 중 연방 합 최다(9, 제노스 3연방) · 최고점 132 → `pair-005/game-0-A03`
  (쿼텟 c: 암바스 · 하드쉬 할라 · 제노스 · 테란), 초점 좌석 2 제노스.
- 사전 등록 판정: 없음(게시만).
- 엔진: `runs/lab-183-allrules-fed3-observe-engine`(183 사본), 큐 커밋 5a32ddf4, host agentmaco, 2초.
- 결과: `lab/results/183-best-replay.md`.

## 건강
종료 코드 0. 리플레이 1개(`ab-lab-183-allrules-fed3-observe-pair-005-game-0-a03-b2b76836`, 제노스 132점, 결정 315개) + index.json.

## 충전 표
해당 없음(게임 없음).

## 활성
게시: `tools/publish_replays.py --source runs/lab-183-best-replay/ab-lab-183-allrules-fed3-observe-pair-005 --destination ~/gaia-media/ai-replays`
→ 「1 visible; 1 retained」. 사이트 목록은 이 1개만(5b 「최신 실험 것만」 규칙대로 이전 실험 리플레이는 내려감), 배포 불필요.

## 읽기
판정 대상 아님. 이 판은 183 기준 「잘 풀린 판」 표본: 제노스만 3연방, 나머지 좌석은 183r(E686)대로 2연방에서 멈춤 가능성이 높다 —
리플레이로 사용자가 직접 확인할 거리. 결과 쪽 검수 절 없음(command).

## 제안
없음(사용자가 보고 지적하면 `explain`으로 해당 결정을 연다). E686 (ㄱ)(ㄴ) 답 대기는 그대로.
