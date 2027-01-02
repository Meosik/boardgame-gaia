# 227-burn-needless-tail — 완료

E922 (ㄱ) ⏩(코덱스 이상 없음, 토론 1/1 반영). 223 좌석(223 런 pair-006/game-1-A13 s3 발타크 A팔)의 기록 끝(R1 step 40, 원래 판 예외 결정)에서 교사로 한 번 더 고름(scratch_221_replay.py --tail), 스위치 끔/켬. burn_route_r1 발동명은 pa_first 예외와 burn_needless가 같이 쓰므로 burn_needless_scores를 감싸 루트의 살아 있는 태움 후보 수 · 새로 막힌 수 · 호출 여부(미호출 = 꺼짐 또는 가이아포머 규칙이 먼저 반환, former 칸으로 구분)를 따로 출력(코덱스 메모). 판정(사전 등록): 두 실행 모두 예외 0 · 종료 0; 켬에서 burn_needless called True · live_burns ≥1 · newly_blocked = live_burns · 고른 수가 BurnPower 아님 → 「새 규칙이 그 결정에서 태움을 막음」; 켬에서 called False · former True → 「가이아포머 규칙이 먼저 반환」; live_burns 0 → 「그 결정엔 태움 후보 없음」; 끔은 참고(called False 예상). 효과 판정 없음. 예상 수 분, 제한 1시간.

종료 코드 0

```
== off
221 pair-006/game-1-A13 s3 BalTaks arm A {'root hit place_rules': 2, 'root former rule': 0, 'agree': 9, 'decisions': 9, 'recorded hits': 0, 'root hit burn_floor': 1, 'root hit ore_terraform': 2, 'root hit own3': 2, 'root hit prefilter': 5, 'root hit ts_cheap': 2, 'R1 burn recorded': 0, 'R1 burn chosen': 0}
  R1 step 17 chose {'type': 'ResearchAdvance', 'track': 'GaiaProject'} agree True root_hits ['burn_floor', 'ore_terraform', 'own3', 'prefilter', 'ts_cheap'] former False recorded 31 recorded_action {'type': 'ResearchAdvance', 'track': 'GaiaProject'} burn_needless {'called': False}
  R1 step 23 chose {'type': 'FreeAction', 'kind': 'GaiaformerToQic', 'count': 1} agree True root_hits ['prefilter'] former False recorded 4 recorded_action {'type': 'FreeAction', 'kind': 'GaiaformerToQic', 'count': 1} burn_needless {'called': False}
  R1 step 24 chose {'type': 'ExploreSpaceship', 'ship': 'Eclipse'} agree True root_hits ['prefilter'] former False recorded 8 recorded_action {'type': 'ExploreSpaceship', 'ship': 'Eclipse'} burn_needless {'called': False}
  R1 step 29 chose {'type': 'Upgrade', 'coord': '5,-4', 'to': 'TradingStation', 'tech_tile_choice': None} agree True root_hits ['prefilter'] former False recorded 24 recorded_action {'type': 'Upgrade', 'coord': '5,-4', 'to': 'TradingStation', 'tech_tile_choice': None} burn_needless {'called': False}
  R1 step 34 chose {'type': 'Upgrade', 'coord': '5,-4', 'to': 'ResearchLab', 'tech_tile_choice': {'kind': 'Standard', 'tile': 4, 'advance_track': None, 'bonus_build_coord': None}} agree True root_hits ['ore_terraform', 'own3', 'prefilter', 'ts_cheap'] former False recorded 36 recorded_action {'type': 'Upgrade', 'coord': '5,-4', 'to': 'ResearchLab', 'tech_tile_choice': {'kind': 'Standard', 'tile': 4, 'advance_track': None, 'bonus_build_coord': None}} burn_needless {'called': False}
  qic spent R1-R3: Bescods(B) 1 · Gleens(A) 0 · Itars(B) 1 · BalTaks(A) 1
  TAIL R1 step end chose {'type': 'FreeAction', 'kind': 'PowerToOre', 'count': 1} root_hits ['own3', 'prefilter'] former False burn_needless {'called': False}
== on
switches on: ['burn_route_r1']
221 pair-006/game-1-A13 s3 BalTaks arm A {'root hit place_rules': 2, 'root former rule': 0, 'agree': 9, 'decisions': 9, 'recorded hits': 0, 'root hit burn_floor': 1, 'root hit ore_terraform': 2, 'root hit own3': 2, 'root hit prefilter': 5, 'root hit ts_cheap': 2, 'R1 burn recorded': 0, 'R1 burn chosen': 0}
  R1 step 17 chose {'type': 'ResearchAdvance', 'track': 'GaiaProject'} agree True root_hits ['burn_floor', 'ore_terraform', 'own3', 'prefilter', 'ts_cheap'] former False recorded 31 recorded_action {'type': 'ResearchAdvance', 'track': 'GaiaProject'} burn_needless {'called': True, 'live_burns': 1, 'newly_blocked': 0}
  R1 step 23 chose {'type': 'FreeAction', 'kind': 'GaiaformerToQic', 'count': 1} agree True root_hits ['prefilter'] former False recorded 4 recorded_action {'type': 'FreeAction', 'kind': 'GaiaformerToQic', 'count': 1} burn_needless {'called': True, 'live_burns': 2, 'newly_blocked': 0}
  R1 step 24 chose {'type': 'ExploreSpaceship', 'ship': 'Eclipse'} agree True root_hits ['prefilter'] former False recorded 8 recorded_action {'type': 'ExploreSpaceship', 'ship': 'Eclipse'} burn_needless {'called': True, 'live_burns': 2, 'newly_blocked': 0}
  R1 step 29 chose {'type': 'Upgrade', 'coord': '5,-4', 'to': 'TradingStation', 'tech_tile_choice': None} agree True root_hits ['prefilter'] former False recorded 24 recorded_action {'type': 'Upgrade', 'coord': '5,-4', 'to': 'TradingStation', 'tech_tile_choice': None} burn_needless {'called': True, 'live_burns': 2, 'newly_blocked': 0}
  R1 step 34 chose {'type': 'Upgrade', 'coord': '5,-4', 'to': 'ResearchLab', 'tech_tile_choice': {'kind': 'Standard', 'tile': 4, 'advance_track': None, 'bonus_build_coord': None}} agree True root_hits ['ore_terraform', 'own3', 'prefilter', 'ts_cheap'] former False recorded 36 recorded_action {'type': 'Upgrade', 'coord': '5,-4', 'to': 'ResearchLab', 'tech_tile_choice': {'kind': 'Standard', 'tile': 4, 'advance_track': None, 'bonus_build_coord': None}} burn_needless {'called': True, 'live_burns': 2, 'newly_blocked': 0}
  qic spent R1-R3: Bescods(B) 1 · Gleens(A) 0 · Itars(B) 1 · BalTaks(A) 1
  TAIL R1 step end chose {'type': 'FreeAction', 'kind': 'PowerToOre', 'count': 1} root_hits ['own3', 'prefilter'] former False burn_needless {'called': True, 'live_burns': 3, 'newly_blocked': 0}
```

<sub>agentmaco · 커밋 0eb93122 · 2027-01-02T15:34:27+09:00 → 2027-01-02T15:34:47+09:00</sub>
