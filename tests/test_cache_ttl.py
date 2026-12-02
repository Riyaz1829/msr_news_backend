import asyncio
import pytest
from app.services.cache import set_cache, get_cache
@pytest.mark.asyncio
async def test_cache_ttl_expiry():
    key = "msr:ttl:test"
    await set_cache(
        key,
        {"message": "Testing cache expiry"},
        ttl=5
    )
    result = await get_cache(key)
    assert result is not None
    await asyncio.sleep(6)
    expired_result = await get_cache(key)
    assert expired_result is None, "Cache key did not expire!"
