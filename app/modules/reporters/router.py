from fastapi import APIRouter, HTTPException, status
from app.modules.reporters.schemas import (
    ReporterEmailOTPSendRequest,
    ReporterEmailOTPVerifyRequest,
    ReporterMobileOTPSendRequest,
    ReporterMobileOTPVerifyRequest,
)
from app.services.reporter_rate_limit import (
    check_reporter_otp_rate_limit,
)
from app.services.reporter_otp_delivery import (
    send_reporter_registration_email_otp,
    send_reporter_registration_mobile_otp,
)
from app.services.reporter_otp_verification import (
    verify_reporter_registration_email_otp,
    verify_reporter_registration_mobile_otp,
)
router = APIRouter(
    prefix="/api/v1/reporters",
    tags=["Reporter Authentication"],
)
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
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to process email OTP request.",
        )
    return {
        "success": True,
        "data": {
            "email": email,
            **result,
        },
        "meta": None,
        "error": None,
    }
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
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to process mobile OTP request.",
        )
    return {
        "success": True,
        "data": {
            "mobile_number": mobile_number,
            **result,
        },
        "meta": None,
        "error": None,
    }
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
