import asyncio

import pytest

from runner import run_workflow


def test_independent_tasks_overlap():
    wf = {"a": [], "b": ["a"], "c": ["a"], "d": ["b", "c"]}
    durations = {"a": 0.2, "b": 0.3, "c": 0.1, "d": 0.2}
    total, starts, finishes = asyncio.run(run_workflow(wf, durations))
    # One after another would take 0.8 seconds.
    # In parallel it takes the critical path: 0.2 + 0.3 + 0.2 = 0.7 seconds.
    assert 0.68 <= total < 0.78
    assert abs(starts["b"] - starts["c"]) < 0.05


def test_order_is_respected():
    wf = {"a": [], "b": ["a"]}
    total, starts, finishes = asyncio.run(
        run_workflow(wf, {"a": 0.1, "b": 0.1})
    )
    assert starts["b"] >= finishes["a"] - 0.01


def test_cycle_raises():
    wf = {"a": ["b"], "b": ["a"]}
    with pytest.raises(ValueError):
        asyncio.run(run_workflow(wf, {"a": 0.1, "b": 0.1}))