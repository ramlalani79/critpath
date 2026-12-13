import asyncio
import random
import time


class RateLimitError(Exception):
    """Like an HTTP 429: too many tokens, slow down."""


class MockModel:
    def __init__(self, capacity, refill_per_sec, base_latency=0.05,
                 per_token=0.0005, seed=0):
        self.capacity = capacity              # biggest quota the bucket can hold
        self.refill_per_sec = refill_per_sec  # quota that comes back every second
        self.base_latency = base_latency
        self.per_token = per_token
        self.random = random.Random(seed)     # same seed = same results
        self.bucket = capacity
        self.last_refill = time.monotonic()

    def _refill(self):
        now = time.monotonic()
        gained = (now - self.last_refill) * self.refill_per_sec
        self.bucket = min(self.capacity, self.bucket + gained)
        self.last_refill = now

    def latency_for(self, tokens):
        noise = self.random.uniform(0.9, 1.1)
        return (self.base_latency + tokens * self.per_token) * noise

    async def call(self, tokens):
        self._refill()
        if tokens > self.bucket:
            raise RateLimitError("Not enough token quota")
        self.bucket -= tokens
        delay = self.latency_for(tokens)
        await asyncio.sleep(delay)  # pretend the model is thinking
        return delay
        