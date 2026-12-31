"""federation_chances.classify_ordinals: per-ordinal status of a seat's federations (210 debate 1/1)."""
import os
import sys
from pathlib import Path

os.environ.setdefault('GAIA_ENGINE_FIXES_2', '1')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from federation_chances import classify_ordinals, replay_mismatch


def statuses(events):
    return [o['status'] for o in classify_ordinals(events)]


def test_formed_twice_third_legal_never_taken():
    events = [(1, False, False), (2, True, False), (3, True, True), (4, False, False), (5, True, True),
              (5, True, False), (6, True, False)]
    out = classify_ordinals(events)
    assert [o['status'] for o in out] == ['formed', 'formed', 'legal_not_taken']
    assert out[0]['formed_round'] == 3 and out[0]['first_legal_round'] == 2
    assert out[0]['legal_decisions'] == 2 and out[0]['decisions'] == 3
    assert out[0]['rounds'] == [1, 2, 3]
    assert out[1]['formed_round'] == 5 and out[1]['decisions'] == 2 and out[1]['legal_decisions'] == 1
    assert out[2]['first_legal_round'] == 5 and out[2]['legal_decisions'] == 2 and out[2]['decisions'] == 2
    assert out[2]['formed_round'] is None and out[2]['rounds'] == [5, 6]


def test_never_legal():
    out = classify_ordinals([(1, False, False), (2, False, False), (4, False, False)])
    assert [o['status'] for o in out] == ['no_candidate', 'unreached', 'unreached']
    assert out[0]['first_legal_round'] is None and out[0]['rounds'] == [1, 2, 4]
    assert out[1]['decisions'] == 0


def test_formed_once_then_no_candidate():
    out = classify_ordinals([(2, True, True), (3, False, False), (4, False, False)])
    assert [o['status'] for o in out] == ['formed', 'no_candidate', 'unreached']
    assert out[1]['decisions'] == 2 and out[1]['legal_decisions'] == 0 and out[1]['rounds'] == [3, 4]


def test_empty_events():
    out = classify_ordinals([])
    assert [o['status'] for o in out] == ['no_candidate', 'unreached', 'unreached']
    assert all(o['rounds'] == [] and o['formed_round'] is None for o in out)


def test_fourth_formation_ignored():
    events = [(1, True, True), (2, True, True), (3, True, True), (4, True, True)]
    assert statuses(events) == ['formed', 'formed', 'formed']


def _snap():
    return {"player": 1, "candidates": [{"action": {"type": "Pass"}}, {"action": {"type": "FormFederation"}}]}


def _row():
    return {"seat": 1, "candidates": 2, "index": 1, "chosen": {"action": {"type": "FormFederation"}}}


def test_replay_match():
    assert replay_mismatch(_snap(), _row()) is None


def test_replay_seat_differs():
    row = _row()
    row["seat"] = 0
    msg = replay_mismatch(_snap(), row)
    assert msg and "seat" in msg and "1" in msg and "0" in msg


def test_replay_candidate_count_differs():
    row = _row()
    row["candidates"] = 3
    msg = replay_mismatch(_snap(), row)
    assert msg and "candidate count" in msg and "2" in msg and "3" in msg


def test_replay_chosen_differs():
    row = _row()
    row["chosen"] = {"action": {"type": "Pass"}}
    msg = replay_mismatch(_snap(), row)
    assert msg and "chosen" in msg


def test_replay_index_out_of_range():
    row = _row()
    row["index"] = 5
    msg = replay_mismatch(_snap(), row)
    assert msg and "out of range" in msg


def test_replay_row_without_keys():
    assert replay_mismatch(_snap(), {"index": 7, "decision_id": 3}) is None
