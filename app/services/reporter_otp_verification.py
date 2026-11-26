import hashlib
import hmac
import secrets
from app.core.config import SECRET_KEY
from app.core.redis import get_redis
from app.services.reporter_otp_service import (
    verify_reporter_otp,
    get_otp_keys,
)
RESET_TOKEN_EXPIRY = 600
def hash_reset_token(token: str) -> str:
    return hmac.new(
        SECRET_KEY.encode("utf-8"),
        token.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
async def verify_reporter_registration_email_otp(
    email: str,
    otp: str,
) -> bool:
    subject = email.strip().lower()
    # Keep the verification marker for the registration process.
    return await verify_reporter_otp(
        "registration_email",
        subject,
        otp,
    )
async def verify_reporter_registration_mobile_otp(
    mobile_number: str,
    otp: str,
) -> bool:
    subject = mobile_number.strip()
    # Keep the verification marker for the registration process.
    return await verify_reporter_otp(
        "registration_mobile",
        subject,
        otp,
    )
ISSUE_RESET_TOKEN_SCRIPT = """
if redis.call('GET', KEYS[1]) ~= '1' then
    return 0
end
local result = redis.call(
    'SET',
    KEYS[2],
    ARGV[1],
    'EX',
    ARGV[2],
    'NX'
)
if not result then
    return 0
end
redis.call('DEL', KEYS[1])
return 1
"""
async def verify_reporter_password_reset_otp(
    reporter_id: str,
    otp: str,
) -> str | None:
    subject = reporter_id.strip()
    verified = await verify_reporter_otp(
        "password_reset",
        subject,
        otp,
    )
    if not verified:
        return None
    reset_token = secrets.token_urlsafe(32)
    token_hash = hash_reset_token(reset_token)
    redis = await get_redis()
    _, _, verified_key = get_otp_keys(
        "password_reset",
        subject,
    )
    token_key = f"reporter:password_reset:token:{token_hash}"
    result = await redis.eval(
        ISSUE_RESET_TOKEN_SCRIPT,
        2,
        verified_key,
        token_key,
        subject,
        RESET_TOKEN_EXPIRY,
    )
    if result != 1:
        return None
    return reset_token
async def consume_reporter_reset_token(
    reset_token: str,
) -> str | None:
    token_hash = hash_reset_token(reset_token)
    token_key = f"reporter:password_reset:token:{token_hash}"
    redis = await get_redis()
    reporter_id = await redis.getdel(token_key)
    return reporter_id
