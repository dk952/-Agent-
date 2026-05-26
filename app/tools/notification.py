"""Notification tools — email, DingTalk, WeCom integration stubs."""

from typing import Optional
import smtplib
from email.message import EmailMessage
import os


def send_email(
    subject: str,
    body: str,
    to: str,
    from_addr: Optional[str] = None,
    smtp_server: Optional[str] = None,
    smtp_port: Optional[int] = None,
    smtp_user: Optional[str] = None,
    smtp_pass: Optional[str] = None,
) -> dict:
    """Send an email notification.

    Returns dict with 'success' bool and 'message' string.
    """
    from_addr = from_addr or os.getenv("SMTP_FROM", "")
    smtp_server = smtp_server or os.getenv("SMTP_SERVER", "")
    smtp_port = smtp_port or int(os.getenv("SMTP_PORT", "587"))
    smtp_user = smtp_user or os.getenv("SMTP_USER", "")
    smtp_pass = smtp_pass or os.getenv("SMTP_PASS", "")

    if not all([from_addr, smtp_server, smtp_user, smtp_pass]):
        return {"success": False, "message": "SMTP not configured. Set SMTP_* env vars."}

    try:
        msg = EmailMessage()
        msg.set_content(body)
        msg["Subject"] = subject
        msg["From"] = from_addr
        msg["To"] = to

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)

        return {"success": True, "message": f"Email sent to {to}"}
    except Exception as e:
        return {"success": False, "message": f"Failed to send email: {e}"}


def format_dingtalk_message(title: str, content: str) -> str:
    """Format a message for DingTalk robot webhook."""
    return f"""# {title}

{content}

---
*由多Agent运营系统自动发送*
"""


def format_wecom_message(title: str, content: str) -> str:
    """Format a message for WeCom (企业微信) robot webhook."""
    return f"""## {title}

{content}

---
*由多Agent运营系统自动发送*
"""
