from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, Any

def _enforce_password_policy(value: str) -> str:
    if len(value) < 12 or not any(c.islower() for c in value) or not any(c.isupper() for c in value) or not any(c.isdigit() for c in value):
        raise ValueError("Password must be at least 12 characters and include uppercase, lowercase and numeric characters")
    return value

class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=256)
    full_name: str = Field(min_length=2, max_length=160)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return _enforce_password_policy(value)

class LoginIn(BaseModel):
    email: EmailStr
    password: str
    otp: str | None = Field(default=None, max_length=6)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ProgrammeOut(BaseModel):
    id: int; code: str; school: str; department: str; name: str; degree: str
    duration_years: float; fee_yearly: int; fee_breakdown: dict[str, int] = {}; intake: int; min_percentage: float
    required_subjects: list[str]; entrance: str; specialisations: list[str]; outcomes: list[str]; description: str


class EligibilityIn(BaseModel):
    programme_id: int
    percentage: float = Field(ge=0, le=100)
    subjects: list[str] = Field(default_factory=list)
    profile_data: dict[str, Any] = Field(default_factory=dict)
    category: str = "GEN"
    family_income: Optional[int] = None

    qualification: Optional[str] = Field(
        default=None,
        max_length=120
    )

    entrance_exam: Optional[str] = Field(
        default=None,
        max_length=255
    )


class EligibilityOut(BaseModel):
    eligible: bool
    policy_version: int = 1
    programme: str
    checks: list[dict]
    scholarship_percent: int
    annual_payable_tuition: int
    explanation: str

    assessment_status: str = "PRELIMINARY"
    qualification_status: str = "NOT_PROVIDED"
    entrance_status: str = "UNVERIFIED"

    warnings: list[str] = Field(default_factory=list)


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    language: str = "en"

class ChatOut(BaseModel):
    reply: str
    language: str
    sources: list[str] = []

class EnquiryIn(BaseModel):
    name: str; email: EmailStr; phone: str; message: str = Field(min_length=5)

class ApplicationIn(BaseModel):
    programme_id: int
    status: str = "Submitted"
    academic_percentage: Optional[float] = Field(default=None, ge=0, le=100)
    subjects: list[str] = []
    category: str = "GEN"
    family_income: Optional[int] = None
    profile_data: dict[str, Any] = {}

class StaffCreateIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=256)
    full_name: str = Field(min_length=2, max_length=160)
    role: str = "officer"

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return _enforce_password_policy(value)

class ApplicationOut(BaseModel):
    id: int; application_no: str; programme: str; status: str; payment_status: str; scholarship_percent: int

class PaymentOut(BaseModel):
    order_id: str; amount: int; currency: str; status: str; gateway: str; demo_mode: bool
