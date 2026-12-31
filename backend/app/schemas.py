import re
from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field

# The same departments as the maintenance portal's database.sql.
Department = Literal[
    "Emergency",
    "Cardiology",
    "Pharmacy",
    "Laboratory",
    "Radiology",
    "IT",
    "HR",
    "Facilities",
]

# Registrations store the email in lower case.
Email = Annotated[EmailStr, AfterValidator(str.lower)]
NewPassword = Annotated[str, Field(min_length=6, max_length=128)]


def clean_name(value: str) -> str:
    value = value.strip()
    if not 2 <= len(value) <= 150 or not value.isprintable():
        raise ValueError("invalid name")
    return value


def clean_phone(value: str) -> str:
    value = re.sub(r"[\s()-]", "", value)
    if not re.fullmatch(r"\+?[0-9]{10,15}", value):
        raise ValueError("invalid phone")
    return value


def clean_text(limit: int):
    def clean(value: str) -> str:
        # PostgreSQL text cannot contain a null character.
        value = value.replace("\0", "").strip()
        if not 1 <= len(value) <= limit:
            raise ValueError("invalid length")
        return value

    return AfterValidator(clean)


FullName = Annotated[str, AfterValidator(clean_name)]
Phone = Annotated[str, AfterValidator(clean_phone)]
ShortText = Annotated[str, clean_text(150)]
LongText = Annotated[str, clean_text(2000)]


class Profile(BaseModel):
    full_name: FullName
    phone: Phone


class RegistrationDetails(Profile):
    email: Email
    department: Department


class RegistrationCreate(RegistrationDetails):
    password: NewPassword


class RegistrationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone: str
    department: str
    created_at: datetime
    is_admin: bool
    is_active: bool


class Page[Item](BaseModel):
    items: list[Item]
    total: int
    page: int
    page_size: int


class Access(BaseModel):
    is_admin: bool
    is_active: bool


class LoginRequest(BaseModel):
    email: Email
    password: str = Field(max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: Email


class ResetPasswordRequest(BaseModel):
    token: str = Field(max_length=100)
    password: NewPassword


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(max_length=128)
    password: NewPassword


RequestStatus = Literal["Open", "In progress", "Resolved"]


class SupportRequestCreate(BaseModel):
    subject: ShortText
    message: LongText


class SupportRequestUpdate(BaseModel):
    status: RequestStatus
    # Empty means no reply yet.
    reply: str = Field(default="", max_length=2000)


class SupportRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject: str
    message: str
    status: str
    reply: str | None
    created_at: datetime
    updated_at: datetime


class Person(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone: str
    department: str


class SupportRequestAdminRead(SupportRequestRead):
    person: Person


class AnnouncementCreate(BaseModel):
    title: ShortText
    body: LongText


class AnnouncementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    body: str
    created_at: datetime


class ActivityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor_email: str
    action: str
    created_at: datetime


class DepartmentCount(BaseModel):
    department: str
    people: int


class Summary(BaseModel):
    end_users: int
    super_admins: int
    blocked: int
    new_this_week: int
    open_requests: int
    requests_in_progress: int
    departments: list[DepartmentCount]
