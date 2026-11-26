from app.core.redis import get_redis
REPORTER_OTP_RATE_LIMIT = 5
REPORTER_OTP_RATE_WINDOW = 3600
async def check_reporter_otp_rate_limit(
    channel: str,
    identifier: str,
) -> bool:
    redis = await get_redis()
    normalized_identifier = identifier.strip().lower()
    key = f"reporter:otp:rate:{channel}:{normalized_identifier}"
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
