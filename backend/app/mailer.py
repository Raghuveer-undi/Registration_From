import logging
import os
import smtplib
from email.message import EmailMessage

logger = logging.getLogger("uvicorn.error")


def send_reset_link(email: str, link: str) -> None:
    host = os.getenv("SMTP_HOST")
    if not host:
        logger.warning("Email is not set up. Password reset link for %s: %s", email, link)
        return

    message = EmailMessage()
    message["Subject"] = "Reset your password"
    message["From"] = os.getenv("SMTP_FROM") or os.getenv("SMTP_USER")
    message["To"] = email
    message.set_content(
        "Someone asked to reset the password for your account.\n\n"
        f"To choose a new password, open this link within 30 minutes:\n{link}\n\n"
        "If this was not you, ignore this email. Your password has not changed.\n"
    )
    port = int(os.getenv("SMTP_PORT") or "587")
    try:
        connection = smtplib.SMTP_SSL if port == 465 else smtplib.SMTP
        with connection(host, port, timeout=20) as server:
            if port != 465:
                server.starttls()
            if os.getenv("SMTP_USER"):
                server.login(os.environ["SMTP_USER"], os.getenv("SMTP_PASSWORD", ""))
            server.send_message(message)
    except (OSError, smtplib.SMTPException) as error:
        logger.error("Could not send the password reset email: %s", error)
