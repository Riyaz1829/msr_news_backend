
import hashlib
import hmac

from app.core.config import SECRET_KEY
from app.core.redis import get_redis


REPORTER_OTP_RATE_LIMIT = 5
REPORTER_OTP_RATE_WINDOW = 3600

ALLOWED_CHANNELS = {
    "email",
    "mobile",
    "password_reset",
}


def get_reporter_rate_limit_key(
    channel: str,
    identifier: str,
) -> str:
    normalized_channel = channel.strip().lower()

    if normalized_channel not in ALLOWED_CHANNELS:
        raise ValueError("Unsupported OTP rate-limit channel.")

    normalized_identifier = identifier.strip()

    if normalized_channel == "email":
        normalized_identifier = normalized_identifier.lower()

    identifier_hash = hmac.new(
        SECRET_KEY.encode("utf-8"),
        normalized_identifier.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    return (
        f"reporter:otp:rate:"
        f"{normalized_channel}:{identifier_hash}"
    )


async def check_reporter_otp_rate_limit(
    channel: str,
    identifier: str,
) -> bool:
    redis = await get_redis()

    key = get_reporter_rate_limit_key(
        channel,
        identifier,
    )

    lua_script = """
    local count = redis.call('INCR', KEYS[1])

    if count == 1 then
        redis.call('EXPIRE', KEYS[1], ARGV[1])
    end

    return count
    """

    count = await redis.eval(
        lua_script,
        1,
        key,
        REPORTER_OTP_RATE_WINDOW,
    )

    return count <= REPORTER_OTP_RATE_LIMIT
