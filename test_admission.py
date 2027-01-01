from admission import can_meet_deadline
from mock_model import MockModel
from workflow import Workflow


def make_model():
    return MockModel(capacity=1_000_000, refill_per_sec=0)


def chain(deadline):
    return Workflow("chain", {"x": [], "y": ["x"], "z": ["y"]},
                    {"x": 100, "y": 100, "z": 100}, deadline=deadline)


def test_chain_with_room_is_admitted():
    assert can_meet_deadline(chain(1.0), make_model())


def test_chain_too_tight_is_rejected():
    assert not can_meet_deadline(chain(0.2), make_model())


def test_parallel_tasks_use_critical_path_not_the_sum():
    wf = Workflow("par", {"x": [], "y": []}, {"x": 100, "y": 100}, deadline=0.15)
    assert can_meet_deadline(wf, make_model())