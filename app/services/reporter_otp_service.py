
import hashlib
import hmac

from app.core.config import SECRET_KEY
from app.core.redis import get_redis
from app.services.otp_service import generate_otp


OTP_EXPIRY = 300
OTP_MAX_ATTEMPTS = 5
VERIFICATION_EXPIRY = 600


def hash_otp(otp: str) -> str:
    return hmac.new(
        SECRET_KEY.encode("utf-8"),
        otp.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def get_otp_keys(purpose: str, subject: str):
    base = f"reporter:otp:{purpose}:{subject}"
    return (
        base,
        f"{base}:attempts",
        f"{base}:verified",
    )


STORE_OTP_SCRIPT = """
redis.call('DEL', KEYS[2], KEYS[3])
redis.call('SET', KEYS[1], ARGV[1], 'EX', ARGV[2])
return 1
"""


async def store_reporter_otp(
    purpose: str,
    subject: str,
    otp: str,
):
    redis = await get_redis()
    otp_key, attempts_key, verified_key = get_otp_keys(
        purpose, subject
    )

    await redis.eval(
        STORE_OTP_SCRIPT,
        3,
        otp_key,
        attempts_key,
        verified_key,
        hash_otp(otp),
        OTP_EXPIRY,
    )


VERIFY_OTP_SCRIPT = """
local stored_hash = redis.call('GET', KEYS[1])

if not stored_hash then
    return 0
end

local attempts = redis.call('INCR', KEYS[2])

if attempts == 1 then
    redis.call('EXPIRE', KEYS[2], ARGV[3])
end

if stored_hash == ARGV[1] then
    redis.call('DEL', KEYS[1], KEYS[2])
    redis.call('SET', KEYS[3], '1', 'EX', ARGV[4])
    return 1
end

if attempts >= tonumber(ARGV[2]) then
    redis.call('DEL', KEYS[1], KEYS[2])
end

return 0
"""


async def verify_reporter_otp(
    purpose: str,
    subject: str,
    otp: str,
) -> bool:
    redis = await get_redis()
    otp_key, attempts_key, verified_key = get_otp_keys(
        purpose, subject
    )

    result = await redis.eval(
        VERIFY_OTP_SCRIPT,
        3,
        otp_key,
        attempts_key,
        verified_key,
        hash_otp(otp),
        OTP_MAX_ATTEMPTS,
        OTP_EXPIRY,
        VERIFICATION_EXPIRY,
    )

    return result == 1


async def consume_reporter_verification(
    purpose: str,
    subject: str,
) -> bool:
    redis = await get_redis()
    _, _, verified_key = get_otp_keys(purpose, subject)
    result = await redis.getdel(verified_key)
    return result == "1"


async def invalidate_reporter_otp(
    purpose: str,
    subject: str,
):
    redis = await get_redis()
    keys = get_otp_keys(purpose, subject)
    await redis.delete(*keys)


async def check_reporter_registration_verifications(
    email: str,
    mobile_number: str,
) -> bool:
    redis = await get_redis()

    _, _, email_verified_key = get_otp_keys(
        "registration_email",
        email.strip().lower(),
    )

    _, _, mobile_verified_key = get_otp_keys(
        "registration_mobile",
        mobile_number.strip(),
    )

    email_verified, mobile_verified = await redis.mget(
        email_verified_key,
        mobile_verified_key,
    )

    return email_verified == "1" and mobile_verified == "1"


CONSUME_REGISTRATION_VERIFICATION_SCRIPT = """
if redis.call('GET', KEYS[1]) ~= '1' then
    return 0
end

if redis.call('GET', KEYS[2]) ~= '1' then
    return 0
end

redis.call('DEL', KEYS[1], KEYS[2])
return 1
"""


async def consume_reporter_registration_verifications(
    email: str,
    mobile_number: str,
) -> bool:
    redis = await get_redis()

    _, _, email_verified_key = get_otp_keys(
        "registration_email",
        email.strip().lower(),
    )

    _, _, mobile_verified_key = get_otp_keys(
        "registration_mobile",
        mobile_number.strip(),
    )

    result = await redis.eval(
        CONSUME_REGISTRATION_VERIFICATION_SCRIPT,
        2,
        email_verified_key,
        mobile_verified_key,
    )

    return result == 1
