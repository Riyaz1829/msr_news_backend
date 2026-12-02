import uuid
import pytest
from app.services.rate_limit import check_otp_rate_limit
@pytest.mark.asyncio
async def test_otp_rate_limit():
    mobile = f"test-{uuid.uuid4().hex[:10]}"
    results = []
    for _ in range(6):
        allowed = await check_otp_rate_limit(mobile)
        results.append(allowed)
    assert results == [True, True, True, True, True, False]
