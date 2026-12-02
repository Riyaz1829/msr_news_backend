
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)

from app.modules.reporters.dependencies import get_current_reporter

from app.modules.reporters.schemas import (
    ReporterRegistration,
    ReporterLogin,
    ReporterKYCRequest,
    ReporterKYCResponse,
    ReporterEmailOTPSendRequest,
    ReporterEmailOTPVerifyRequest,
    ReporterMobileOTPSendRequest,
    ReporterMobileOTPVerifyRequest,
    ReporterForgotPasswordRequest,
    ReporterVerifyResetOTPRequest,
    ReporterResetPasswordRequest,
    ReporterResetTokenResponse,
)

from app.modules.reporters.service import (
    prepare_reporter_registration,
    get_reporter_registration_status,
)

from app.modules.reporters.token_service import (
    revoke_reporter_access_token,
)

from app.services.reporter_rate_limit import (
    check_reporter_otp_rate_limit,
)

from app.services.reporter_otp_delivery import (
    send_reporter_registration_email_otp,
    send_reporter_registration_mobile_otp,
    send_reporter_password_reset_otp,
)

from app.services.reporter_otp_verification import (
    verify_reporter_registration_email_otp,
    verify_reporter_registration_mobile_otp,
    verify_reporter_password_reset_otp,
    consume_reporter_reset_token,
)

from app.services.reporter_otp_service import (
    invalidate_reporter_otp,
)

from app.core.security import hash_password


router = APIRouter(
    prefix="/api/v1/reporters",
    tags=["Reporter Authentication"],
)

reporter_bearer = HTTPBearer(auto_error=False)


# --------------------------------------------------
# Reporter Registration
# POST /api/v1/reporters/register
# --------------------------------------------------

@router.post(
    "/register",
    status_code=status.HTTP_202_ACCEPTED,
)
async def register_reporter(request: ReporterRegistration):
    try:
        prepared_data = await prepare_reporter_registration(
            request
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    # Registration data is prepared, but database
    # persistence is pending the approved Reporter schema.
    # Do not consume OTP verification markers yet.

    return {
        "success": True,
        "data": {
            "registration_status": "pending_database_integration",
            "message": (
                "Reporter details and OTP verification "
                "validated successfully. Database persistence "
                "is pending."
            ),
            "prepared": True,
        },
        "meta": None,
        "error": None,
    }


# --------------------------------------------------
# Reporter Login
# POST /api/v1/reporters/login
# --------------------------------------------------

@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
)
async def reporter_login(request: ReporterLogin):
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=(
            "Reporter login is awaiting database integration. "
            "Credential lookup is not configured yet."
        ),
    )


# --------------------------------------------------
# Reporter KYC Submission
# POST /api/v1/reporters/kyc
# --------------------------------------------------

@router.post(
    "/kyc",
    response_model=ReporterKYCResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def submit_reporter_kyc(request: ReporterKYCRequest):
    return ReporterKYCResponse(
        message=(
            "KYC request validated. Secure document storage "
            "and database persistence are pending."
        ),
        kyc_status="pending_database_integration",
    )


# --------------------------------------------------
# Reporter Registration Status
# GET /api/v1/reporters/registration/status
# --------------------------------------------------

@router.get(
    "/registration/status",
    status_code=status.HTTP_200_OK,
)
async def reporter_registration_status(email: str):
    result = await get_reporter_registration_status(email)

    return {
        "success": True,
        "data": result,
        "meta": None,
        "error": None,
    }


# --------------------------------------------------
# Send Email OTP
# POST /api/v1/reporters/otp/email/send
# --------------------------------------------------

@router.post(
    "/otp/email/send",
    status_code=status.HTTP_202_ACCEPTED,
)
async def send_reporter_email_otp(
    request: ReporterEmailOTPSendRequest,
):
    email = str(request.email).strip().lower()

    allowed = await check_reporter_otp_rate_limit(
        "email",
        email,
    )

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Maximum 5 email OTP requests per hour exceeded.",
        )

    try:
        result = await send_reporter_registration_email_otp(email)

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to process email OTP request.",
        ) from exc

    return {
        "success": True,
        "data": {
            "email": email,
            **result,
        },
        "meta": None,
        "error": None,
    }


# --------------------------------------------------
# Verify Email OTP
# POST /api/v1/reporters/otp/email/verify
# --------------------------------------------------

@router.post(
    "/otp/email/verify",
    status_code=status.HTTP_200_OK,
)
async def verify_reporter_email_otp(
    request: ReporterEmailOTPVerifyRequest,
):
    email = str(request.email).strip().lower()

    verified = await verify_reporter_registration_email_otp(
        email,
        request.otp,
    )

    if not verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired email OTP.",
        )

    return {
        "success": True,
        "data": {
            "email": email,
            "verified": True,
            "message": "Reporter email verified successfully.",
        },
        "meta": None,
        "error": None,
    }


# --------------------------------------------------
# Send Mobile OTP
# POST /api/v1/reporters/otp/mobile/send
# --------------------------------------------------

@router.post(
    "/otp/mobile/send",
    status_code=status.HTTP_202_ACCEPTED,
)
async def send_reporter_mobile_otp(
    request: ReporterMobileOTPSendRequest,
):
    mobile_number = request.mobile_number.strip()

    allowed = await check_reporter_otp_rate_limit(
        "mobile",
        mobile_number,
    )

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Maximum 5 mobile OTP requests per hour exceeded.",
        )

    try:
        result = await send_reporter_registration_mobile_otp(
            mobile_number
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to process mobile OTP request.",
        ) from exc

    return {
        "success": True,
        "data": {
            "mobile_number": mobile_number,
            **result,
        },
        "meta": None,
        "error": None,
    }


# --------------------------------------------------
# Verify Mobile OTP
# POST /api/v1/reporters/otp/mobile/verify
# --------------------------------------------------

@router.post(
    "/otp/mobile/verify",
    status_code=status.HTTP_200_OK,
)
async def verify_reporter_mobile_otp(
    request: ReporterMobileOTPVerifyRequest,
):
    mobile_number = request.mobile_number.strip()

    verified = await verify_reporter_registration_mobile_otp(
        mobile_number,
        request.otp,
    )

    if not verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired mobile OTP.",
        )

    return {
        "success": True,
        "data": {
            "mobile_number": mobile_number,
            "verified": True,
            "message": "Reporter mobile number verified successfully.",
        },
        "meta": None,
        "error": None,
    }


# --------------------------------------------------
# Reporter Logout
# POST /api/v1/reporters/logout
# --------------------------------------------------

@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
)
async def reporter_logout(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        reporter_bearer
    ),
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization token is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        await revoke_reporter_access_token(
            credentials.credentials
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to process logout.",
        ) from exc

    return {
        "success": True,
        "data": {
            "message": "Reporter logged out successfully.",
        },
        "meta": None,
        "error": None,
    }


# --------------------------------------------------
# Get Current Reporter Profile
# GET /api/v1/reporters/me
# --------------------------------------------------

@router.get(
    "/me",
    status_code=status.HTTP_200_OK,
)
async def get_current_reporter_profile(
    reporter: dict = Depends(get_current_reporter),
):
    return {
        "success": True,
        "data": {
            "reporter_id": reporter["sub"],
            "actor_type": reporter["actor_type"],
            "message": (
                "Reporter authenticated successfully. "
                "Full profile retrieval is pending database integration."
            ),
        },
        "meta": None,
        "error": None,
    }


# --------------------------------------------------
# Verify Password Reset OTP
# POST /api/v1/reporters/password/verify-otp
# --------------------------------------------------

@router.post(
    "/password/verify-otp",
    response_model=ReporterResetTokenResponse,
    status_code=status.HTTP_200_OK,
)
async def verify_password_reset_otp(
    request: ReporterVerifyResetOTPRequest,
):
    identifier = request.identifier.strip().lower()

    try:
        reset_token = await verify_reporter_password_reset_otp(
            reporter_id=identifier,
            otp=request.otp,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Password reset verification is temporarily unavailable.",
        ) from exc

    if reset_token is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The OTP is invalid or has expired.",
        )

    return ReporterResetTokenResponse(
        reset_token=reset_token,
        token_type="bearer",
        expires_in=600,
    )


# --------------------------------------------------
# Forgot Reporter Password
# POST /api/v1/reporters/password/forgot
# --------------------------------------------------

@router.post(
    "/password/forgot",
    status_code=status.HTTP_200_OK,
)
async def forgot_reporter_password(
    request: ReporterForgotPasswordRequest,
):
    identifier = request.identifier.strip().lower()

    allowed = await check_reporter_otp_rate_limit(
        "password_reset",
        identifier,
    )

    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many password reset requests. Try again later.",
        )

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=(
            "Reporter account lookup is pending database integration. "
            "Password reset OTP cannot be sent yet."
        ),
    )


# --------------------------------------------------
# Reset Reporter Password
# POST /api/v1/reporters/password/reset
# --------------------------------------------------

@router.post(
    "/password/reset",
    status_code=status.HTTP_200_OK,
)
async def reset_reporter_password(
    request: ReporterResetPasswordRequest,
):
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=(
            "Reporter password update is pending database integration. "
            "The reset token has not been consumed."
        ),
    )
