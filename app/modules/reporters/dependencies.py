
import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from app.core.config import SECRET_KEY, ALGORITHM
from app.modules.reporters.token_service import (
    is_reporter_access_token_revoked,
)

reporter_bearer = HTTPBearer(auto_error=False)


async def get_current_reporter(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        reporter_bearer
    ),
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate Reporter credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_exception

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        if payload.get("actor_type") != "reporter":
            raise credentials_exception

        reporter_id = payload.get("sub")

        if not reporter_id:
            raise credentials_exception

        if await is_reporter_access_token_revoked(token):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Reporter session has been revoked. Please log in again.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return payload

    except jwt.InvalidTokenError:
        raise credentials_exception
