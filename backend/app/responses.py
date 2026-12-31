from fastapi.responses import JSONResponse


def failure(status: int, message: str, errors: dict[str, str] | None = None) -> JSONResponse:
    content = {"message": message}
    if errors:
        content["errors"] = errors
    return JSONResponse(status_code=status, content=content)


def email_taken() -> JSONResponse:
    message = "This email is already registered."
    return failure(409, message, {"email": message})
