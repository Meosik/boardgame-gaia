# 219-mine-blocks-decision-classes — 완료

사용자 12-31 「해」(E905 토론 1/1 · 2/2): 고친 lab/scratch_218_mine_blocks.py로 11좌석 R1–R3 재실행 — 적게 지은 8좌석(206 s2 네블라 · s3 란티다, 207 s2 아이타, 208 s1 제노스, 209 s0 팅커로이드 · s3 타클론, 210 s0 테란 · s1 다카니안) + 대조 3(208 s0 하드쉬 할라, 207 s0 매드 안드로이드, 210 s2 스페이스 자이언트). 읽을 것: 결정 분류 dec_no_mine · dec_all_blocked · dec_open · dec_missing_only(표에는 「열림 없음 · 누락 있음」), len_mismatch · mine_missing, 전부 막힌 결정의 사유별 결정 수와 광산 후보 수 구간, 재선택 일치(agree/decisions). 판정은 리뷰 턴에서. 새 판 없음, 좌석당 1–3분, 예상 ≈30분, 제한 1.5시간.

종료 코드 0

```
  pass R2 step 105 ore 0 credits 2: mine cands 0 open 0 missing 0 blocked {}
  pass R3 step 145 ore 0 credits 0: mine cands 0 open 0 missing 0 blocked {}
== lab-207-gate-quartet-b-one-game 0
207 s0 Bescods {'len_mismatch': 0, 'mine_missing': 0, 'dec_open': 10, 'decisions': 25, 'agree': 25, 'mine_cands': 217, 'mine_open': 13, 'mine_chosen': 6, 'decisions_with_open_mine': 10, 'decisions_with_any_mine': 21, 'dec_all_blocked': 11, 'dec_no_mine': 4}
  blocked mine reasons R1-R3 (all decisions):
      98  round_queue: the moves of this round are fixed (E537)
      43  owner 2026-12-21: QIC range jumps only onto a federation-plan site (ra
      36  prune: pruning tables (E362)
      13  fed_site: no second federation from there (E494)
       8  owner 2026-12-14: first federation by round 3, building moves only on 
       6  B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1): a
  all-blocked decisions by reason (each reason once per decision):
       8  round_queue: the moves of this round are fixed (E537)
       4  fed_site: no second federation from there (E494)
       3  prune: pruning tables (E362)
       2  owner 2026-12-14: first federation by round 3, building moves only on 
       2  B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1): a
       2  owner 2026-12-21: QIC range jumps only onto a federation-plan site (ra
  all-blocked decisions by mine-candidate count: {'6+': 6, '2-5': 5}
  pass R1 step 64 ore 0 credits 5: mine cands 0 open 0 missing 0 blocked {}
  pass R2 step 91 ore 0 credits 0: mine cands 0 open 0 missing 0 blocked {}
  pass R3 step 118 ore 6 credits 3: mine cands 4 open 0 missing 0 blocked {'fed_site: no second federation from there (E494)': 2, 'owner 2026-12-21: QIC range jumps only onto a federation-plan site (ra': 1, 'B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1): a': 1}
== lab-210-gate-quartet-e-one-game 2
210 s2 SpaceGiants {'len_mismatch': 0, 'mine_missing': 0, 'dec_open': 5, 'decisions': 21, 'agree': 21, 'mine_cands': 252, 'mine_open': 72, 'mine_chosen': 4, 'decisions_with_open_mine': 5, 'decisions_with_any_mine': 18, 'dec_all_blocked': 13, 'dec_no_mine': 3}
  blocked mine reasons R1-R3 (all decisions):
      93  round_queue: the moves of this round are fixed (E537)
      40  prune: pruning tables (E362)
      33  owner 2026-12-21: QIC range jumps only onto a federation-plan site (ra
      12  B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1): a
       2  preserve resource/verified-follow-up constraint
  all-blocked decisions by reason (each reason once per decision):
       8  round_queue: the moves of this round are fixed (E537)
       4  owner 2026-12-21: QIC range jumps only onto a federation-plan site (ra
       3  B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1): a
       1  prune: pruning tables (E362)
       1  preserve resource/verified-follow-up constraint
  all-blocked decisions by mine-candidate count: {'6+': 11, '2-5': 2}
  pass R1 step 54 ore 3 credits 13: mine cands 0 open 0 missing 0 blocked {}
  pass R2 step 71 ore 7 credits 18: mine cands 7 open 0 missing 0 blocked {'owner 2026-12-21: QIC range jumps only onto a federation-plan site (ra': 4, 'B01-S47 · SH03-S05, SHDK-S18, B1-8 (conflicts/general-and-lf.md C1): a': 3}
  pass R3 step 134 ore 0 credits 4: mine cands 2 open 0 missing 0 blocked {'owner 2026-12-21: QIC range jumps only onto a federation-plan site (ra': 2}
```

<sub>agentmaco · 커밋 d573ad46 · 2026-12-31T21:50:44+09:00 → 2026-12-31T21:57:43+09:00</sub>
