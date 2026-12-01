
import hashlib
import time

import jwt

from app.core.config import SECRET_KEY, ALGORITHM
from app.core.redis import get_redis


def get_reporter_token_blacklist_key(token: str) -> str:
    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    return f"reporter:auth:blacklist:{token_hash}"


async def revoke_reporter_access_token(token: str) -> bool:
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )
    except jwt.InvalidTokenError as exc:
        raise ValueError("Invalid or expired access token.") from exc

    if payload.get("actor_type") != "reporter":
        raise ValueError("This is not a Reporter access token.")

    expiration = payload.get("exp")

    if expiration is None:
        raise ValueError("Token expiration is missing.")

    ttl = int(expiration - time.time())

    if ttl <= 0:
        raise ValueError("Access token has expired.")

    redis = await get_redis()

    key = get_reporter_token_blacklist_key(token)

    await redis.set(key, "1", ex=ttl)

    return True


async def is_reporter_access_token_revoked(token: str) -> bool:
    redis = await get_redis()

    key = get_reporter_token_blacklist_key(token)

    return bool(await redis.exists(key))
