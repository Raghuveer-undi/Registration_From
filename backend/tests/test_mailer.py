import smtplib
from unittest.mock import MagicMock

from app import mailer


def test_sends_reset_email_over_tls(monkeypatch):
    smtp = MagicMock()
    monkeypatch.setattr(smtplib, "SMTP", smtp)
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    monkeypatch.setenv("SMTP_USER", "sender@example.com")
    monkeypatch.setenv("SMTP_PASSWORD", "test-only")
    monkeypatch.setenv("SMTP_FROM", "")
    mailer.send_reset_link("person@example.com", "http://localhost/reset-password#token=abc")

    smtp.assert_called_once_with("smtp.example.com", 587, timeout=20)
    server = smtp.return_value.__enter__.return_value
    assert [call[0] for call in server.method_calls] == ["starttls", "login", "send_message"]
    message = server.send_message.call_args.args[0]
    assert (message["To"], message["From"]) == ("person@example.com", "sender@example.com")
    assert "http://localhost/reset-password#token=abc" in message.get_content()


def test_mail_server_failure_is_not_raised(monkeypatch):
    monkeypatch.setattr(smtplib, "SMTP", MagicMock(side_effect=OSError("unreachable")))
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    mailer.send_reset_link("person@example.com", "link")
