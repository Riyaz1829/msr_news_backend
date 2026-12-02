
from fastapi import HTTPException, status

from app.core.security import (
    hash_password,
    create_access_token,
    verify_password,
)

from app.services.reporter_otp_service import (
    check_reporter_registration_verifications,
)


async def prepare_reporter_registration(registration):
    """
    Validate reporter details and prepare data
    for database persistence.

    This function does not create a database record.
    """

    full_name = registration.full_name.strip()
    email = str(registration.email).strip().lower()
    mobile_number = registration.mobile_number.strip()

    if not full_name:
        raise ValueError("Full name cannot be empty.")

    verified = await check_reporter_registration_verifications(
        email,
        mobile_number,
    )

    if not verified:
        raise ValueError(
            "Please verify both email and mobile number before registration."
        )

    return {
        "full_name": full_name,
        "email": email,
        "mobile_number": mobile_number,
        "password_hash": hash_password(registration.password),
        "registration_status": "pending",
    }


async def get_reporter_registration_status(email: str):
    email = email.strip().lower()

    return {
        "registration_status": "pending_database_integration",
        "email_verified": False,
        "mobile_verified": False,
        "kyc_status": "not_submitted",
        "admin_approval_status": "pending",
        "reporter_id": None,
        "message": (
            "Registration status cannot be retrieved until "
            "reporter database integration is completed."
        ),
    }


def generate_reporter_access_token(reporter_id: str) -> str:
    return create_access_token(
        {
            "sub": str(reporter_id),
            "actor_type": "reporter",
        }
    )


def login_reporter(reporter, password: str):
    if reporter is None or not verify_password(
        password,
        reporter.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email/mobile number or password",
        )

    reporter_id = str(reporter.id)

    access_token = generate_reporter_access_token(
        reporter_id
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }
