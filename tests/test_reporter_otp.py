
import uuid

import pytest

from app.core.redis import get_redis
from app.services.reporter_otp_service import (
    get_otp_keys,
    store_reporter_otp,
    verify_reporter_otp,
    invalidate_reporter_otp,
)
from app.services.reporter_rate_limit import (
    check_reporter_otp_rate_limit,
    REPORTER_OTP_RATE_LIMIT,
)


@pytest.mark.asyncio
async def test_reporter_email_otp_verification():
    email = f"test-{uuid.uuid4().hex}@example.com"
    otp = "123456"

    try:
        await store_reporter_otp(
            "registration_email",
            email,
            otp,
        )

        verified = await verify_reporter_otp(
            "registration_email",
            email,
            otp,
        )

        assert verified is True

        redis = await get_redis()
        _, _, verified_key = get_otp_keys(
            "registration_email",
            email,
        )

        marker_exists = await redis.get(verified_key)

        assert marker_exists == "1"

    finally:
        await invalidate_reporter_otp(
            "registration_email",
            email,
        )


@pytest.mark.asyncio
async def test_reporter_invalid_otp():
    mobile = f"9{uuid.uuid4().int % 10**9:09d}"

    try:
        await store_reporter_otp(
            "registration_mobile",
            mobile,
            "123456",
        )

        verified = await verify_reporter_otp(
            "registration_mobile",
            mobile,
            "654321",
        )

        assert verified is False

        redis = await get_redis()
        _, _, verified_key = get_otp_keys(
            "registration_mobile",
            mobile,
        )

        marker_exists = await redis.get(verified_key)

        assert marker_exists is None

    finally:
        await invalidate_reporter_otp(
            "registration_mobile",
            mobile,
        )


@pytest.mark.asyncio
async def test_reporter_otp_rate_limit():
    identifier = f"test-{uuid.uuid4().hex}"
    redis = await get_redis()

    rate_limit_key = (
        f"reporter:otp:rate:email:{identifier}"
    )

    try:
        results = []

        for _ in range(REPORTER_OTP_RATE_LIMIT + 1):
            allowed = await check_reporter_otp_rate_limit(
                "email",
                identifier,
            )
            results.append(allowed)

        assert results == (
            [True] * REPORTER_OTP_RATE_LIMIT + [False]
        )

    finally:
        await redis.delete(rate_limit_key)
