import asyncio
import time

from admission import can_meet_deadline
from dag import topological_order
from mock_model import RateLimitError
from priority_gate import PriorityGate
from slack import remaining_work


async def run_critpath(workflows, model, slots, admission=False):
    """CritPath: the task that must START soonest gets the next model slot.

    latest start = arrival + deadline - (time still needed from that task on)

    admission=True: workflows that can never meet their deadline, even on an
    empty system, are rejected at the start and use no model quota.
    """
    for wf in workflows:
        topological_order(wf.tasks)  # raises ValueError for bad workflows

    gate = PriorityGate(slots)
    begin = time.monotonic()
    results = {}
    errors = 0

    async def call_model(tokens, priority):
        nonlocal errors
        while True:
            await gate.acquire(priority)
            try:
                await model.call(tokens)
                return
            except RateLimitError:
                errors += 1
            finally:
                gate.release()
            await asyncio.sleep(0.05)

    async def run_workflow(wf, remaining):
        await asyncio.sleep(wf.arrival)
        arrived = time.monotonic() - begin
        done = {task: asyncio.Event() for task in wf.tasks}

        async def run_task(task):
            for dependency in wf.tasks[task]:
                await done[dependency].wait()
            priority = wf.arrival + wf.deadline - remaining[task]
            await call_model(wf.tokens[task], priority)
            done[task].set()

        await asyncio.gather(*(run_task(task) for task in wf.tasks))
        latency = time.monotonic() - begin - arrived
        results[wf.name] = {
            "latency": latency,
            "met_deadline": latency <= wf.deadline,
            "rejected": False,
        }

    jobs = []
    for wf in workflows:
        if admission and not can_meet_deadline(wf, model):
            results[wf.name] = {
                "latency": 0.0,
                "met_deadline": False,
                "rejected": True,
            }
            continue
        expected = {
            task: model.base_latency + wf.tokens[task] * model.per_token
            for task in wf.tasks
        }
        jobs.append(run_workflow(wf, remaining_work(wf.tasks, expected)))

    await asyncio.gather(*jobs)
    results["_errors"] = errors
    return results