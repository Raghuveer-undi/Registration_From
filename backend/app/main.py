from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from .accounts import find_by_email
from .admin import router as admin_router
from .announcements import router as announcements_router
from .auth import router as auth_router
from .database import AdminDb, UsersDb
from .models import Registration, create_tables
from .responses import email_taken, failure
from .schemas import RegistrationCreate, RegistrationRead
from .security import hash_password
from .support import router as support_router

FIELD_MESSAGES = {
    "full_name": "Enter the full name (2-150 characters).",
    "email": "Enter a valid email address.",
    "phone": "Enter a valid phone number (10-15 digits).",
    "department": "Select a department.",
    "password": "Password must be 6-128 characters.",
    "subject": "Enter a subject (up to 150 characters).",
    "message": "Enter a message (up to 2000 characters).",
    "reply": "The reply can have up to 2000 characters.",
    "title": "Enter a title (up to 150 characters).",
    "body": "Enter the announcement (up to 2000 characters).",
}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_tables()
    yield


app = FastAPI(title="Registration API", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(announcements_router)
app.include_router(support_router)


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, error: RequestValidationError):
    # FastAPI's default response repeats the submitted values, password included.
    fields = {str(item["loc"][-1]) for item in error.errors()}
    return JSONResponse(
        status_code=422,
        content={
            "message": "Please correct the highlighted fields.",
            "errors": {name: text for name, text in FIELD_MESSAGES.items() if name in fields},
        },
    )


@app.exception_handler(HTTPException)
async def http_error(_request: Request, error: HTTPException):
    return failure(error.status_code, error.detail)


@app.post("/api/registrations", response_model=RegistrationRead, status_code=201)
def create_registration(data: RegistrationCreate, admins: AdminDb, users: UsersDb):
    registration = Registration(
        **data.model_dump(exclude={"password"}),
        password_hash=hash_password(data.password),
    )
    users.add(registration)
    try:
        users.flush()
        # Checked after adding, so an account being made a super admin right now is seen too.
        taken = find_by_email(data.email, admins)
    except IntegrityError:
        # The unique email constraint also covers two submissions at once.
        taken = True
    if taken:
        users.rollback()
        return email_taken()
    users.commit()
    return registration
