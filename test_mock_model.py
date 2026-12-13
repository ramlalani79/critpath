import asyncio

import pytest

from mock_model import MockModel, RateLimitError


def test_bigger_requests_are_slower():
    model = MockModel(capacity=10_000, refill_per_sec=0)
    assert model.latency_for(100) < model.latency_for(1000)


def test_same_seed_same_latency():
    a = MockModel(capacity=100, refill_per_sec=0, seed=7)
    b = MockModel(capacity=100, refill_per_sec=0, seed=7)
    assert a.latency_for(50) == b.latency_for(50)


def test_over_quota_raises():
    model = MockModel(capacity=100, refill_per_sec=0, base_latency=0, per_token=0)
    asyncio.run(model.call(60))
    with pytest.raises(RateLimitError):
        asyncio.run(model.call(60))


def test_quota_refills_over_time():
    model = MockModel(capacity=100, refill_per_sec=1000, base_latency=0, per_token=0)

    async def scenario():
        await model.call(100)
        with pytest.raises(RateLimitError):
            await model.call(100)
        await asyncio.sleep(0.12)
        await model.call(100)

    asyncio.run(scenario())