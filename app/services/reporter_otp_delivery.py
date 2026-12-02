
import asyncio

from app.services.otp_service import generate_otp
from app.services.email_service import email_service
from app.services.msg91 import msg91_service
from app.services.reporter_otp_service import (
    store_reporter_otp,
    invalidate_reporter_otp,
)


async def send_reporter_registration_email_otp(
    email: str,
) -> dict:
    normalized_email = email.strip().lower()
    otp = generate_otp()

    await store_reporter_otp(
        "registration_email",
        normalized_email,
        otp,
    )

    try:
        result = await email_service.send_otp_email(
            normalized_email,
            otp,
        )

        if not isinstance(result, dict) or result.get("delivered") is not True:
            await invalidate_reporter_otp(
                "registration_email",
                normalized_email,
            )

            return {
                "delivered": False,
                "message": "Email OTP delivery was unsuccessful.",
            }

        return result

    except Exception:
        await invalidate_reporter_otp(
            "registration_email",
            normalized_email,
        )
        raise


async def send_reporter_registration_mobile_otp(
    mobile_number: str,
) -> dict:
    normalized_mobile = mobile_number.strip()
    otp = generate_otp()

    await store_reporter_otp(
        "registration_mobile",
        normalized_mobile,
        otp,
    )

    try:
        result = await msg91_service.send_otp(
            normalized_mobile,
            otp,
        )

        if not isinstance(result, dict) or result.get("delivered") is not True:
            await invalidate_reporter_otp(
                "registration_mobile",
                normalized_mobile,
            )

            return {
                "delivered": False,
                "message": "Mobile OTP delivery was unsuccessful.",
            }

        return result

    except Exception:
        await invalidate_reporter_otp(
            "registration_mobile",
            normalized_mobile,
        )
        raise


async def send_reporter_password_reset_otp(
    reporter_id: str,
    email: str,
    mobile_number: str,
) -> dict:
    subject = reporter_id.strip()
    otp = generate_otp()

    await store_reporter_otp(
        "password_reset",
        subject,
        otp,
    )

    results = await asyncio.gather(
        email_service.send_otp_email(
            email.strip().lower(),
            otp,
        ),
        msg91_service.send_otp(
            mobile_number.strip(),
            otp,
        ),
        return_exceptions=True,
    )

    email_result, sms_result = results

    email_delivered = (
        isinstance(email_result, dict)
        and email_result.get("delivered") is True
    )

    sms_delivered = (
        isinstance(sms_result, dict)
        and sms_result.get("delivered") is True
    )

    if not email_delivered and not sms_delivered:
        await invalidate_reporter_otp(
            "password_reset",
            subject,
        )

    return {
        "email": (
            email_result
            if isinstance(email_result, dict)
            else {
                "delivered": False,
                "error": "Email delivery failed",
            }
        ),
        "sms": (
            sms_result
            if isinstance(sms_result, dict)
            else {
                "delivered": False,
                "error": "SMS delivery failed",
            }
        ),
        "delivery_success": email_delivered or sms_delivered,
    }
