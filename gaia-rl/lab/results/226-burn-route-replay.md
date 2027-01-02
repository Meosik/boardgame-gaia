# 226-burn-route-replay — 완료

E921 ⏩(코덱스 이상 없음). E919/E920 스위치 burn_route_r1(4ff2f76 · dd604e1 · 3d733db, 기본 꺼짐)을 켠 채 발타크 좌석 둘을 lab/scratch_221_replay.py --switch burn_route_r1(7e19a6b: 루트 스위치 발동 · 가이아포머 규칙 발동 · R1 태움 줄 기록)로 재생, R1–R3. ① 222 좌석 = 221 런 pair-001/game-0-A23 s1(B팔), ② 223 좌석 = 223 런 pair-006/game-1-A13 s3(A팔, 실패 덤프가 나온 판). 판정(사전 등록): 건강 = 두 재생이 예외 없이 R3 끝까지(‘No eligible continuation’ 0). 발동 읽기(코덱스 메모): 'root hit burn_route_r1' 수와 R1 줄을 기록; 223에서 R1 줄 중 기록된 태움 결정에 root hit burn_route_r1이 있으면 「새 규칙이 루트에서 작동」, 그 결정에 former True면 「가이아포머 규칙(academy_former_index)이 먼저 반환 → 새 규칙은 그 결정에서 검사 안 됨」, 둘 다 없으면 「루트에선 발동 없음」(롤아웃 안 발동은 이 재생으로 못 봄). 재생은 기록된 수를 따라가므로 agree는 참고. 효과 판정 없음(빈도 2건). 예상: 224 재생 좌석 1개 수 분 → 둘 ≈10분, 제한 1시간.

종료 코드 0

```
== 222 seat
switches on: ['burn_route_r1']
221 pair-001/game-0-A23 s1 BalTaks arm B {'root hit place_rules': 2, 'root former rule': 1, 'agree': 35, 'decisions': 35, 'recorded hits': 4, 'root hit burn_floor': 13, 'root hit ore_terraform': 2, 'root hit own3': 10, 'root hit prefilter': 29, 'root hit ts_cheap': 5, 'R1 burn chosen': 1, 'root hit baltaks_rules': 4, 'root hit pa_first': 1, 'root hit source_tracks': 2, 'root hit rs_queue_free': 4, 'hits': 4, 'unchanged': 3, 'root hit range_site': 4, 'root hit ship_qic': 2, 'root hit artifact_refill': 10, 'changed to mine': 1, 'root hit fed_by_r3': 5}
  R1 step 14 chose {'type': 'FreeAction', 'kind': 'GaiaformerToQic', 'count': 1} agree True root_hits ['burn_floor', 'ore_terraform', 'own3', 'prefilter', 'ts_cheap'] former False recorded 4
  R1 step 15 chose {'type': 'Upgrade', 'coord': '-2,4', 'to': 'TradingStation', 'tech_tile_choice': None} agree True root_hits ['burn_floor', 'prefilter'] former False recorded 42
  R1 step 21 chose {'type': 'Upgrade', 'coord': '-2,4', 'to': 'ResearchLab', 'tech_tile_choice': {'kind': 'Standard', 'tile': 5, 'advance_track': 'GaiaProject', 'bonus_build_coord': None}} agree True root_hits ['burn_floor', 'prefilter'] former False recorded 41
  R1 step 26 chose {'type': 'ResearchAdvance', 'track': 'GaiaProject'} agree True root_hits ['burn_floor', 'prefilter'] former False recorded 21
  R1 step 32 chose {'type': 'FreeAction', 'kind': 'QicToOre', 'count': 1} agree True root_hits ['burn_floor', 'prefilter'] former False recorded 14
  R1 step 33 chose {'type': 'FreeAction', 'kind': 'GaiaformerToQic', 'count': 1} agree True root_hits ['burn_floor', 'prefilter'] former True recorded 5
  R1 step 34 chose {'type': 'FreeAction', 'kind': 'BurnPower', 'count': 3} agree True root_hits ['burn_floor', 'own3', 'prefilter'] former False recorded 8
  R1 step 35 chose {'type': 'FreeAction', 'kind': 'PowerToOre', 'count': 1} agree True root_hits ['prefilter'] former False recorded 17
  R1 step 36 chose {'type': 'FreeAction', 'kind': 'QicToOre', 'count': 1} agree True root_hits ['prefilter'] former False recorded 16
  R1 step 37 chose {'type': 'Upgrade', 'coord': '-2,4', 'to': {'Academy': 'Science'}, 'tech_tile_choice': {'kind': 'Standard', 'tile': 6, 'advance_track': 'GaiaProject', 'bonus_build_coord': None}} agree True root_hits ['baltaks_rules', 'prefilter'] former False recorded 43
  R1 step 44 chose {'type': 'ExploreSpaceship', 'ship': 'Eclipse'} agree True root_hits ['prefilter'] former False recorded 0
  R1 step 51 chose {'type': 'Pass', 'booster_id': 4} agree True root_hits ['burn_floor', 'own3', 'prefilter'] former False recorded 4
  R2 step 76 unchanged: forced FreeAction -> chose FreeAction@None range_qic None qic_now 1 recorded_hit True
  R2 step 77 unchanged: forced FreeAction -> chose FreeAction@None range_qic None qic_now 2 recorded_hit True
  R2 step 78 unchanged: forced FreeAction -> chose FreeAction@None range_qic None qic_now 3 recorded_hit True
  R3 step 107 changed to mine: forced FreeAction -> chose Build@-4,6 range_qic 1 qic_now 5 recorded_hit True
  qic spent R1-R3: Bescods(B) 5 · BalTaks(B) 9 · Itars(A) 2 · Gleens(A) 0
== 223 seat
switches on: ['burn_route_r1']
221 pair-006/game-1-A13 s3 BalTaks arm A {'root hit place_rules': 2, 'root former rule': 0, 'agree': 9, 'decisions': 9, 'recorded hits': 0, 'root hit burn_floor': 1, 'root hit ore_terraform': 2, 'root hit own3': 2, 'root hit prefilter': 5, 'root hit ts_cheap': 2, 'R1 burn chosen': 0}
  R1 step 17 chose {'type': 'ResearchAdvance', 'track': 'GaiaProject'} agree True root_hits ['burn_floor', 'ore_terraform', 'own3', 'prefilter', 'ts_cheap'] former False recorded 31
  R1 step 23 chose {'type': 'FreeAction', 'kind': 'GaiaformerToQic', 'count': 1} agree True root_hits ['prefilter'] former False recorded 4
  R1 step 24 chose {'type': 'ExploreSpaceship', 'ship': 'Eclipse'} agree True root_hits ['prefilter'] former False recorded 8
  R1 step 29 chose {'type': 'Upgrade', 'coord': '5,-4', 'to': 'TradingStation', 'tech_tile_choice': None} agree True root_hits ['prefilter'] former False recorded 24
  R1 step 34 chose {'type': 'Upgrade', 'coord': '5,-4', 'to': 'ResearchLab', 'tech_tile_choice': {'kind': 'Standard', 'tile': 4, 'advance_track': None, 'bonus_build_coord': None}} agree True root_hits ['ore_terraform', 'own3', 'prefilter', 'ts_cheap'] former False recorded 36
  qic spent R1-R3: Bescods(B) 1 · Gleens(A) 0 · Itars(B) 1 · BalTaks(A) 1
```

<sub>agentmaco · 커밋 d1ccd5c1 · 2027-01-02T15:23:24+09:00 → 2027-01-02T15:24:22+09:00</sub>
