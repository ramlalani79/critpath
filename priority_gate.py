import asyncio
import heapq
import itertools


class PriorityGate:
    """Like a semaphore, but the waiting task with the SMALLEST priority
    number gets the next free slot (not the one that waited longest)."""

    def __init__(self, slots):
        self.free = slots
        self.waiting = []                 # heap of (priority, order, future)
        self.counter = itertools.count()  # breaks ties: earlier asker wins

    async def acquire(self, priority):
        if self.free > 0:
            self.free -= 1
            return
        future = asyncio.get_running_loop().create_future()
        heapq.heappush(self.waiting, (priority, next(self.counter), future))
        await future

    def release(self):
        while self.waiting:
            _, _, future = heapq.heappop(self.waiting)
            if not future.cancelled():
                future.set_result(None)   # hand the slot straight to the winner
                return
        self.free += 1