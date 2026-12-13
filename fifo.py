import asyncio
import time

from dag import topological_order
from mock_model import RateLimitError


async def run_fifo(workflows, model, slots):
    """First come, first served: the plain baseline CritPath must beat.

    `slots` = how many model calls may run at the same time.
    Returns {workflow name: {"latency", "met_deadline"}, "_errors": count}.
    """
    for wf in workflows:
        topological_order(wf.tasks)  # raises ValueError for bad workflows

    gate = asyncio.Semaphore(slots)  # waiting tasks get a slot in arrival order
    begin = time.monotonic()
    results = {}
    errors = 0

    async def call_model(tokens):
        nonlocal errors
        while True:
            async with gate:
                try:
                    await model.call(tokens)
                    return
                except RateLimitError:
                    errors += 1
            await asyncio.sleep(0.05)  # naive retry: wait a bit and try again

    async def run_workflow(wf):
        await asyncio.sleep(wf.arrival)
        arrived = time.monotonic() - begin
        done = {task: asyncio.Event() for task in wf.tasks}

        async def run_task(task):
            for dependency in wf.tasks[task]:
                await done[dependency].wait()
            await call_model(wf.tokens[task])
            done[task].set()

        await asyncio.gather(*(run_task(task) for task in wf.tasks))
        latency = time.monotonic() - begin - arrived
        results[wf.name] = {
            "latency": latency,
            "met_deadline": latency <= wf.deadline,
        }

    await asyncio.gather(*(run_workflow(wf) for wf in workflows))
    results["_errors"] = errors
    return results