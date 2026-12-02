import pytest

from app.services.cache import set_cache, get_cache, delete_cache


@pytest.mark.asyncio
async def test_cache_storage_and_deletion():
    sample_districts = [
        {"id": 1, "name": "Hyderabad"},
        {"id": 2, "name": "Rangareddy"}
    ]

    key = "test:districts"

    try:
        await set_cache(key, sample_districts)

        result = await get_cache(key)

        assert result == sample_districts

        await delete_cache(key)

        result = await get_cache(key)

        assert result is None

    finally:
        await delete_cache(key)