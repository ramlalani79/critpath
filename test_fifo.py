import asyncio

import pytest

from fifo import run_fifo
from mock_model import MockModel
from workflow import Workflow


def make_model(capacity=1_000_000):
    return MockModel(capacity=capacity, refill_per_sec=0, seed=1)


def test_single_workflow_meets_deadline():
    wf = Workflow("solo", {"a": [], "b": ["a"]}, {"a": 100, "b": 100}, deadline=1.0)
    results = asyncio.run(run_fifo([wf], make_model(), slots=2))
    assert results["solo"]["met_deadline"]
    assert results["_errors"] == 0


def test_urgent_workflow_waits_behind_batch():
    batch = Workflow(
        "batch",
        {name: [] for name in ["t1", "t2", "t3", "t4", "t5"]},
        {name: 100 for name in ["t1", "t2", "t3", "t4", "t5"]},
        deadline=5.0,
    )
    refund = Workflow("refund", {"r": []}, {"r": 100}, deadline=0.3, arrival=0.01)
    results = asyncio.run(run_fifo([batch, refund], make_model(), slots=1))
    assert results["batch"]["met_deadline"]
    assert not results["refund"]["met_deadline"]   # FIFO makes the urgent task wait


def test_rate_limit_errors_are_counted():
    wf = Workflow("big", {"a": []}, {"a": 100}, deadline=5.0)
    model = MockModel(capacity=100, refill_per_sec=2000, seed=1)
    other = Workflow("big2", {"a": []}, {"a": 100}, deadline=5.0)
    results = asyncio.run(run_fifo([wf, other], model, slots=2))
    assert results["_errors"] >= 1


def test_cycle_raises():
    wf = Workflow("bad", {"a": ["b"], "b": ["a"]}, {"a": 1, "b": 1}, deadline=1.0)
    with pytest.raises(ValueError):
        asyncio.run(run_fifo([wf], make_model(), slots=1))