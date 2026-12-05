# Cycle 171 — fed_round_keep 끔 vs 켬 — 161 라인업 한 판씩, 6R

A(off) = `…_nevlastracks_qicore` cap60-p2 비교 4(fed_round_keep 끔). B(on) = `…_nevlastracks_qicore_fedround`: A + fed_round_keep
(이긴 첫 연방 큐를 `_fed_queue` 대신 round_queue 하나로만 이어 둠, E583–E584; 두 공장 차이는 `_guide['fed_round_keep']` 하나,
`tools/teacher_patches.py:9745–9750`, 읽는 곳은 `:9179` 하나). 4좌석 같은 교사. Queued 2026-12-05 by E597 (ㄱ) → E598(코덱스 이상 없음 진행).
Pre-registered verdict: 없음(한 판씩, 잡음과 분리 못 함, 관찰). 볼 것: 건강 · 첫 갈림 결정 · fed-queue 이긴 수 · 좌석별 연방 · 1–3R 충전.
e362-20388 Bescods(좌석 0)/Itars(1)/BalTaks(2)/Xenos(3), 한 판씩(off 먼저), 비교 4 · 60초 · 2프로세스, 6R, 엔진 사본
`runs/lab-171-fedround-161-offon-engine`, agentmaco, commit 59a12988, 2026-12-05 20:45 → 21:45(1시간). Result: lab/results/171-fedround-161-offon.md.

**Health: 깨끗.** 두 판 complete, 오류 · 타임아웃 · 폴백 0. 결정 off 318 / on 333, 최대 60.09 / 60.99초, 60초 초과 5 / 6
(`lab/scratch_171_compare.py`, decisions.jsonl.gz 직접).

## Charges in rounds 1–3 (판정 아님 — 한 판씩)

| Faction | off | on | on−off |
|---|---:|---:|---:|
| Bescods | 206 | 206 | 0 |
| Itars | 199 | 199 | 0 |
| BalTaks | 154 | 154 | 0 |
| Xenos | 140 | 140 | 0 |

(`charge_rounds.py --games`, 엔진 사본을 먼저 import하는 감싸개 `lab/scratch_171_charges.py`; 그냥 돌리면 저장소 엔진이 앞서 `candidate index 38 out of bounds`.)
최종 VP(참고): off 126 · 77 · 124 · 94, on 115 · 81 · 132 · 95.

## Activation

- **step 0–115(배치 · R1 · R2 · R3 초반) 116결정 전부 같은 수**(`chosen` · `digest` 같음). 첫 갈림 = step 116 R3 좌석 1 아이타, 같은 상태(digest 같음)에서
  비교 없는 `local-baseline`: off 가이아 포밍(-12,5), on 가이아 연구.
- fed-queue(fed-seed 목표)가 이긴 결정 R1–R2: 두 판 같음 3번 — step 25 R1 Xenos(오프닝 via fed-seed@0,-4), step 65 R2 Bescods
  (menu-tie fed-seed@-3,-1), step 66 R2 Itars(fed-seed@-6,0). 이어진 R2 결성 step 77 Itars · 82 Bescods · 84 BalTaks도 두 판 같음
  → 스위치가 바꿀 수 있는 R1–R2 연방 큐 구간에서 행동 차이 0.
- 큐가 이긴 뒤 좌석 자기 수(토론 1/1, `lab/scratch_171_compare.py` 같은 기록): Bescods step 65 교역소 → 71 연구 → 76 의회 → 82 결성(뒤 3수),
  Itars 66 반란 교역소 → 72 광산(-11,3) → 77 결성(뒤 2수), Xenos 25(오프닝 경로)는 R1–R2 결성 없음(첫 연방 R5, 큐가 깨졌거나 버려짐).
  두 판 같은 수. 즉 여러 걸음 남은 큐가 2개 있어 끔(_fed_queue)/켬(round_queue)이 갈릴 **기회는 있었고 행동은 같았다**.
  각 큐의 남은 걸음 수와 on에서 round_queue가 큐를 이어 받았는지는 기록에 없음(`compared`에 목표는 spec 해시뿐) → **미확인**.
- 갈림의 출처: 좌석 1의 메뉴 계획이 step 95(R2 패스, menu-tie)부터 off `colony@-12,5` / on `colony@-1,-2`(값 같음 291.26)로 달랐고,
  R3에서 local-baseline이 그 메뉴를 따라 step 116에서 갈림. `colony@` 메뉴 좌표 차이는 **step 13(R1)부터** 있음 — 첫 fed-queue 승리(step 25)보다
  앞이고, 스위치는 `observe`(`:9179`)에서만 읽힘 → 이 차이는 스위치가 아니라 같은 코드의 실행 간 비결정성(170의 「`colony@` 좌표 표기 44결정」과 같은 현상, 원인 미확인).
- 좌석별 연방(FormFederation): off Bescods 2(R2 · R5) · Itars 1(R2) · BalTaks 2(R2 · R5) · Xenos 3(R5 · R6 · R6);
  on 2(R2 · R5) · 1(R2) · 2(R2 · R5) · 3(R5 · R5 · R6). ≥3 좌석 1/4 둘 다. 첫 연방 라운드 같음(Xenos R5).

## Reading (HANDOFF 1 order)

- ② activation: 스위치가 작용할 R1–R2 첫 연방 큐 구간에서 두 판 수가 같음 → 행동 차이 0(170에 이어 두 번째), 효과는 미확인
  (큐 남은 걸음 · round_queue 계승이 기록에 없음, 토론 1/1 수용 — 「효과 기회 0」은 철회). R3 이후 갈림은 ① 잡음(`colony@` 메뉴 동점 좌표의 실행 간 차이)에서 왔고 스위치 효과로 읽지 않음.
  최종 VP 차이(−11 · +4 · +8 · +1)도 같은 이유로 읽지 않음.
- 169r의 끔/켬 갈림(BalTaks R3 첫 연방 결정 131 대 125)은 이 판에서 재현되지 않음: 여기서는 BalTaks 첫 연방이 R2 step 84(두 판 같음).
  교사 스택 · 시계(60초, 2프로세스) 조건이 169r(시계 없음 · 직렬)과 달라 판 흐름 자체가 다름(⑥ 조건).
- 건강 · 시간 깨끗. 검수 절 없음(결과 페이지에 `## 검수` 없음).

코드 · 배포 변경 없음. lab 큐 비어 있음.

## Proposal (user decision, nothing queued)

- (ㄱ) fed_round_keep 기본 켬 유지, 판정은 「행동 차이 0 · 효과 미확인」으로 둠(검증된 해 없음으로 닫지 않음). 비용 0.
  확인하려면 큐를 고른 결정에 남은 걸음과 그 뒤 차례마다 어느 큐가 이었는지를 기록하는 계측이 먼저 필요(봇 턴, Sonnet).
- (ㄴ) `colony@` 메뉴 좌표가 같은 상태 · 같은 코드에서 실행마다 달라지는 원인 찾기(봇 턴, 게임 없음): 170 · 171 두 번 나왔고
  한 판 끔/켬 비교를 잡음으로 오염시킴. 동점 후보의 집합 · 해시 순서(PYTHONHASHSEED) 의심, 확인 뒤 결정적 동점 깨기로 고침.
- (ㄷ) 163 숙제(네블라 광석 부족, E568), 봇 턴.
Bot recommendation: (ㄱ) + (ㄴ) 먼저, 그다음 (ㄷ).

## 후속 (E600, 2026-12-05)

(ㄴ) 원인: `gaia-engine/src/game_state.rs:734` `hexes: HashMap<HexCoord, Hex>`가 프로세스마다 다른 순서로 직렬화됨(같은 seed 세 번 띄운 hexes 앞 6개가 매번 다름, `lab/scratch_171_hexorder.py`). `goals_for`(`baseline-teacher-20260917/four_factions/preparation.py:230–234`)가 그 순서로 `colony@` 목표를 만들어 값 같은 메뉴 동점(step 95, 291.26)에서 판마다 다른 좌표가 뽑힘. 제안: 엔진에서 키 정렬 직렬화(봇 턴).

## 판정 정정 · 스위치 삭제 (E601, 2026-12-06)

사용자 「라운드에 할거 생각하면서 연방 될거 같을때 계획하는 건데 수가 달라질 필요가 있나?」 — fed_round_keep는 두 큐를 하나로 합친 정리라 목표가 「수 변화 없음」. 판정: **통일 목적, 켬 확정 · 판정 종료.** 근거 범위(토론 1/1 수용): 170은 판 전체(320/320), 171은 step 0–115(R1–R2 연방 큐 구간 포함)에서 수가 같음 — 171 전체가 같은 것은 아님(step 116부터 엔진 칸 순서 탓으로 갈림, E600; 결정 318 · 333). 라운드 큐 인계는 이 두 판에서는 기록이 없어 직접 확인 못 함; 159 장면 2곳(행 78 · 107) 단위 테스트에서는 켬일 때 기억에 라운드 큐만 남고 계획대로 결성까지 둠(`tools/test_fed_round_keep.py`). 이어서 스위치와 끔 경로 삭제(07b32e2): round_queue가 있으면 이긴 첫 연방 큐는 늘 라운드 큐가 이어 둠, 연방 큐는 후보 생성 · 비교 안 결성까지 롤아웃 · 라운드 큐의 「더 나은 연방」 끊기 판단만 남음; `…_qicore_fedround` 공장은 `…_qicore`와 같은 교사(스펙 호환용). 테스트 test_fed_round_keep 3/3, test_teacher_patches 318/318 OK.
