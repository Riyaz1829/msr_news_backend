from typing import Self

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    model_validator,
)


class ReporterRegistration(BaseModel):
    full_name: str = Field(min_length=3, max_length=100)
    mobile_number: str = Field(
        min_length=10,
        max_length=15,
        pattern=r"^\+?[0-9]+$",
    )
    email: EmailStr
    password: str = Field(min_length=8)
    confirm_password: str

    @model_validator(mode="after")
    def validate_password(self) -> Self:
        if self.password != self.confirm_password:
            raise ValueError("Password and confirm password do not match")
        return self


class ReporterLogin(BaseModel):
    identifier: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8)


class ReporterResponse(BaseModel):
    message: str
    status: str


class ReporterEmailOTPSendRequest(BaseModel):
    email: EmailStr


class ReporterEmailOTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str = Field(
        min_length=6,
        max_length=6,
        pattern=r"^[0-9]{6}$",
    )


class ReporterMobileOTPSendRequest(BaseModel):
    mobile_number: str = Field(
        min_length=10,
        max_length=15,
        pattern=r"^\+?[0-9]+$",
    )


class ReporterMobileOTPVerifyRequest(BaseModel):
    mobile_number: str = Field(
        min_length=10,
        max_length=15,
        pattern=r"^\+?[0-9]+$",
    )
    otp: str = Field(
        min_length=6,
        max_length=6,
        pattern=r"^[0-9]{6}$",
    )


class ReporterKYCRequest(BaseModel):
    full_name: str = Field(min_length=3, max_length=100)
    document_type: str = Field(min_length=2, max_length=50)
    document_number: str = Field(min_length=3, max_length=100)


class ReporterKYCResponse(BaseModel):
    message: str
    kyc_status: str


class ReporterRegistrationStatusResponse(BaseModel):
    registration_status: str
    email_verified: bool
    mobile_verified: bool
    kyc_status: str
    admin_approval_status: str
    reporter_id: str | None = None


class ReporterForgotPasswordRequest(BaseModel):
    identifier: str = Field(min_length=3, max_length=255)


class ReporterVerifyResetOTPRequest(BaseModel):
    identifier: str = Field(min_length=3, max_length=255)
    otp: str = Field(
        min_length=6,
        max_length=6,
        pattern=r"^[0-9]{6}$",
    )


class ReporterResetTokenResponse(BaseModel):
    reset_token: str
    token_type: str = "bearer"
    expires_in: int = 600


class ReporterResetPasswordRequest(BaseModel):
    reset_token: str
    new_password: str = Field(min_length=8)
    confirm_new_password: str

    @model_validator(mode="after")
    def validate_passwords(self) -> Self:
        if self.new_password != self.confirm_new_password:
            raise ValueError("New password and confirm password do not match")
        return self


class ReporterTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"