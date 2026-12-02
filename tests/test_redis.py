import pytest
from app.core.redis import get_redis
@pytest.mark.asyncio
async def test_redis_connection_and_storage():
    redis = await get_redis()
    key = "msr_test"
    try:
        response = await redis.ping()
        assert response is True
        await redis.set(key, "Hello MSR News")
        value = await redis.get(key)
        assert value in ("Hello MSR News", b"Hello MSR News")
    finally:
        await redis.delete(key)
