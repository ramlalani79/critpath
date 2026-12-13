import asyncio

from critpath import run_critpath
from fifo import run_fifo
from mock_model import MockModel
from priority_gate import PriorityGate
from slack import remaining_work
from workflow import Workflow


def make_model():
    return MockModel(capacity=1_000_000, refill_per_sec=0, seed=1)


def urgent_and_batch():
    names = ["t1", "t2", "t3", "t4", "t5"]
    batch = Workflow("batch", {n: [] for n in names}, {n: 100 for n in names},
                     deadline=5.0)
    refund = Workflow("refund", {"r": []}, {"r": 100}, deadline=0.3, arrival=0.01)
    return [batch, refund]


def test_remaining_work_follows_longest_chain():
    wf = {"a": [], "b": ["a"], "c": ["a"], "d": ["b", "c"]}
    durations = {"a": 2, "b": 3, "c": 1, "d": 2}
    assert remaining_work(wf, durations) == {"a": 7, "b": 5, "c": 3, "d": 2}


def test_gate_serves_smallest_priority_first():
    async def scenario():
        gate = PriorityGate(1)
        await gate.acquire(0)          # take the only slot
        order = []

        async def waiter(priority):
            await gate.acquire(priority)
            order.append(priority)
            gate.release()

        tasks = [asyncio.create_task(waiter(p)) for p in (3, 1, 2)]
        await asyncio.sleep(0.01)      # let all three start waiting
        gate.release()                 # free the slot
        await asyncio.gather(*tasks)
        return order

    assert asyncio.run(scenario()) == [1, 2, 3]


def test_critpath_saves_the_urgent_workflow():
    results = asyncio.run(run_critpath(urgent_and_batch(), make_model(), slots=1))
    assert results["refund"]["met_deadline"]
    assert results["batch"]["met_deadline"]


def test_critpath_beats_fifo_on_same_workflows():
    fifo = asyncio.run(run_fifo(urgent_and_batch(), make_model(), slots=1))
    crit = asyncio.run(run_critpath(urgent_and_batch(), make_model(), slots=1))
    assert not fifo["refund"]["met_deadline"]
    assert crit["refund"]["met_deadline"]