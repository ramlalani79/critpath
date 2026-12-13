import asyncio
import time

from dag import topological_order


async def run_workflow(workflow, durations):
    """Run every task as soon as its dependencies are done.

    Returns (total_time, start_times, finish_times) in seconds.
    """
    topological_order(workflow)  # raises ValueError for cycles or unknown tasks

    done = {task: asyncio.Event() for task in workflow}
    start_times = {}
    finish_times = {}
    begin = time.monotonic()

    async def run_task(task):
        for dependency in workflow[task]:
            await done[dependency].wait()
        start_times[task] = time.monotonic() - begin
        await asyncio.sleep(durations[task])  # pretend this is a model call
        finish_times[task] = time.monotonic() - begin
        done[task].set()

    await asyncio.gather(*(run_task(task) for task in workflow))

    total = time.monotonic() - begin
    return total, start_times, finish_times