# 168r-fedwide-narrow-slot-decide — 완료

168 재실행(사용자 2026-12-05 「그대로 해」): 168 · 169는 교사 seed = 판 seed(문자열) + k에서 TypeError로 0판 실패 → 444b631에서 teacher_seed(seed, k) 수정(k 0 = 판 seed 그대로, k>0 = '<seed>+k<k>'). 설계 · 읽는 법은 168 그대로: E587 (ㄱ') — 165에서 좁은 큐가 이겼던 두 네블라 장면(162 70행 · 163 66행, 장면 결정 = 165에서 좁은 큐가 이긴 그 차례)에서 같은 상태 · 같은 교사 난수 · 같은 계산량으로 narrow(fed_queue_wide 꺼짐) 대 wide(켬)의 교사 선택 비교. scratch_fedwide_play.py --decide: 교사 …_qicore, 비교 4, 시계 없음, 직렬, k 0–4(팔마다 5번), fed_round_keep 꺼짐. 읽는 법: 장면마다 narrow에서 큐가 이긴 k 수와 wide에서 이긴 k 수, k별 두 팔이 같은 수를 골랐는지. narrow 큐가 ≥4/5 이기고 wide에서 그 수(교역소/연구소 → 연방 선언)가 대부분 안 나오면 「좁은 큐를 넓은 큐로 바꾼 것이 165의 차이를 만듦」; narrow도 ≤3/5면 「시계 없는 조건에서 좁은 큐의 승리가 안정적으로 재현되지 않음」까지만(165와 계산 조건이 달라 잡음 판정은 167과 함께 읽음). k를 바꿔도 모두 같으면 난수가 이 결정에 안 닿음. 함께: plans 값, narrow_steps, 결정 시간. 관찰, 채택 판정 아님. 예상 30분 안쪽, 제한 2시간.

종료 코드 0

```
finished 162 70 wide 2 
finished 162 70 wide 3 
finished 162 70 wide 4 
finished 163 66 narrow 1 
finished 163 66 narrow 0 
finished 163 66 narrow 2 
finished 163 66 narrow 3 
finished 163 66 wide 0 
finished 163 66 narrow 4 
finished 163 66 wide 1 
finished 163 66 wide 2 
finished 163 66 wide 3 
finished 163 66 wide 4 
game row faction arm k | chosen move | queue compared/won | queue steps | seconds
162 70 Nevlas narrow 0 | Upgrade TradingStation -7,0 | compared True won True | ['station@-7,0', 'declare'] | 17.0
162 70 Nevlas narrow 1 | Upgrade TradingStation -7,0 | compared True won True | ['station@-7,0', 'declare'] | 17.4
162 70 Nevlas narrow 2 | Upgrade TradingStation -7,0 | compared True won True | ['station@-7,0', 'declare'] | 17.5
162 70 Nevlas narrow 3 | Upgrade TradingStation -7,0 | compared True won True | ['station@-7,0', 'declare'] | 17.5
162 70 Nevlas narrow 4 | Upgrade TradingStation -7,0 | compared True won True | ['station@-7,0', 'declare'] | 17.6
162 70 Nevlas wide 0 | Upgrade TradingStation -7,0 | compared True won False | ['station@-11,3', 'station@-7,0', 'declare'] | 24.9
162 70 Nevlas wide 1 | Upgrade TradingStation -7,0 | compared True won False | ['station@-11,3', 'station@-7,0', 'declare'] | 24.9
162 70 Nevlas wide 2 | Upgrade TradingStation -7,0 | compared True won False | ['station@-11,3', 'station@-7,0', 'declare'] | 25.1
162 70 Nevlas wide 3 | Upgrade TradingStation -7,0 | compared True won False | ['station@-11,3', 'station@-7,0', 'declare'] | 25.4
162 70 Nevlas wide 4 | Upgrade TradingStation -7,0 | compared True won False | ['station@-11,3', 'station@-7,0', 'declare'] | 25.2
163 66 Nevlas narrow 0 | RebellionFreeTradingStation -12,4 | compared False won False | None | 62.5
163 66 Nevlas narrow 1 | RebellionFreeTradingStation -12,4 | compared False won False | None | 62.0
163 66 Nevlas narrow 2 | RebellionFreeTradingStation -12,4 | compared False won False | None | 62.7
163 66 Nevlas narrow 3 | RebellionFreeTradingStation -12,4 | compared False won False | None | 62.8
163 66 Nevlas narrow 4 | RebellionFreeTradingStation -12,4 | compared False won False | None | 62.9
163 66 Nevlas wide 0 | RebellionFreeTradingStation -12,4 | compared True won False | ['power@3', 'station@-11,3', 'station@-12,4', 'declare'] | 59.4
163 66 Nevlas wide 1 | RebellionFreeTradingStation -12,4 | compared True won False | ['power@3', 'station@-11,3', 'station@-12,4', 'declare'] | 59.9
163 66 Nevlas wide 2 | RebellionFreeTradingStation -12,4 | compared True won False | ['power@3', 'station@-11,3', 'station@-12,4', 'declare'] | 59.5
163 66 Nevlas wide 3 | RebellionFreeTradingStation -12,4 | compared True won False | ['power@3', 'station@-11,3', 'station@-12,4', 'declare'] | 57.6
163 66 Nevlas wide 4 | RebellionFreeTradingStation -12,4 | compared True won False | ['power@3', 'station@-11,3', 'station@-12,4', 'declare'] | 56.7
162 70 narrow queue won in 5 of 5 seeds
162 70 wide queue won in 0 of 5 seeds
162 70 narrow and wide chose the same move, by k: {0: True, 1: True, 2: True, 3: True, 4: True}
163 66 narrow queue won in 0 of 5 seeds
163 66 wide queue won in 0 of 5 seeds
163 66 narrow and wide chose the same move, by k: {0: True, 1: True, 2: True, 3: True, 4: True}
```

지표

```json
{
 "errors": 0,
 "rows": [
  {
   "game": "162",
   "row": 70,
   "faction": "Nevlas",
   "arm": "narrow",
   "k": 0,
   "seconds": 17.0,
   "move": "Upgrade TradingStation -7,0",
   "queue_compared": true,
   "queue_won": true,
   "audit_fresh": true,
   "queue_steps": [
    "station@-7,0",
    "declare"
   ],
   "plans": [
    {
     "goal": "current-choice",
     "family": "current",
     "first": 20,
     "complete": true,
     "value": 261.8047619047619,
     "fixed_opening_utility_loss": 0.0,
     "goal_acquired": false,
     "end_round": 4,
     "decisions": 71,
     "first_move": "Upgrade TradingStation -7,0"
    },
    {
     "goal": "fed-queue",
     "family": "root",
     "first": 20,
     "complete": true,
     "value": 261.8047619047619,
     "fixed_opening_utility_loss": 0.0,
     "goal_acquired": false,
     "end_round": 4,
     "decisions": 71,
     "first_move": "Upgrade TradingStation -7,0"
    },
    {
     "goal": "root-14",
     "family": "root",
     "first": 14,
     "complete": true,
     "value": 261.8047619047619,
     "fixed_opening_utility_loss": 0.0,
     "goal_acquired": false,
     "end_round": 4,
     "decisions": 71,
     "first_move": "PowerToGaiaKnowledge"
    },
    {
     "goal": "three-federations-separate-cores",
     "family": "federations",
     "first": 20,
     "complete": true,
     "value": 250.66190476190474,
     "fixed_opening_utility_loss": 0.0,
     "goal_acquired": false,
     "end_round": 4,
     "decisions": 68,
     "first_move": "Upgrade TradingStation -7,0"
    }
   ]
  },
  {
   "game": "162",
   "row": 70,
   "faction": "Nevlas",
   "arm": "narrow",
   "k": 1,
   "seconds": 17.4,
   "move": "Upgrade TradingStation -7,0",
   "queue_compared": true,
   "queue_won": true,
   "audit_fresh": true,
   "queue_steps": [
    "station@-7,0",
    "declare"
   ],
   "plans": [
    {
     "goal": "current-choice",
     "family": "current",
     "first": 20,
     "complete": true,
     "value": 261.8047619047619,
     "fixed_opening_utility_loss": 0.0,
     "goal_acquired": false,
     "end_round": 4,
     "decisions": 71,
     "first_move": "Upgrade TradingStation -7,0"
    },
    {
     "goal": "fed-queue",
     "family": "root",
     "first": 20,
     "complete": true,
     "value": 261.8047619047619,
     "fixed_opening_utility_loss": 0.0,
     "goal_acquired": false,
     "end_round": 4,
     "decisions": 71,
     "first_move": "Upgrade TradingStation -7,0"
    },
    {
     "goal": "root-14",
     "family": "root",
     "first": 14,
     "complete": true,
     "value": 261.8047619047619,
     "fixed_opening_utility_loss": 0.0,
     "goal_acquired": false,
     "end_round": 4,
     "decisions": 71,
     "first_move": "PowerToGaiaKnowledge"
    },
    {
     "goal": "three-federations-separate-cores",
     "family": "federations",
     "first": 20,
     "complete": true,
     "value": 250.66190476190474,
     "fixed_opening_utility_loss": 0.0,
     "goal_acquired": false,
     "end_round": 4,
     "
```

<sub>agentmaco · 커밋 c18f05f3 · 2026-12-05T19:41:22+09:00 → 2026-12-05T19:46:12+09:00</sub>
