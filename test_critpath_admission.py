import asyncio

from critpath import run_critpath
from mock_model import MockModel
from workflow import Workflow


def make_model():
    return MockModel(capacity=10_000, refill_per_sec=0, seed=1)


def hopeless():
    # needs about 0.3 seconds even on an empty system, but only gets 0.05
    return Workflow("hopeless", {"x": [], "y": ["x"], "z": ["y"]},
                    {"x": 100, "y": 100, "z": 100}, deadline=0.05)


def fine():
    return Workflow("fine", {"a": []}, {"a": 100}, deadline=2.0)


def test_hopeless_workflow_is_rejected_and_uses_no_quota():
    model = make_model()
    results = asyncio.run(run_critpath([hopeless()], model, slots=1, admission=True))
    assert results["hopeless"]["rejected"]
    assert model.bucket == 10_000          # no tokens were spent


def test_feasible_workflow_still_runs():
    results = asyncio.run(
        run_critpath([hopeless(), fine()], make_model(), slots=1, admission=True)
    )
    assert not results["fine"]["rejected"]
    assert results["fine"]["met_deadline"]


def test_without_admission_the_hopeless_workflow_wastes_quota():
    model = make_model()
    results = asyncio.run(run_critpath([hopeless()], model, slots=1))
    assert not results["hopeless"]["rejected"]
    assert not results["hopeless"]["met_deadline"]
    assert model.bucket == 10_000 - 300     # it spent tokens and still failed