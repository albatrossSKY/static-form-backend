import logging
from datetime import datetime, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

import aiosmtplib
from jinja2 import Environment, FileSystemLoader

from .config import Settings

logger = logging.getLogger(__name__)

# --- Template Engine ---
TEMPLATE_DIR = Path(__file__).parent / "templates"
jinja_env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)), autoescape=True)


async def send_form_email(
    form_data: dict,
    settings: Settings,
    client_ip: str = "unknown",
) -> None:
    """Render and send the form submission email via SMTP."""
    # Build template context
    context = {
        "fields": form_data,
        "submitted_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "client_ip": client_ip,
    }

    # Render HTML body
    template = jinja_env.get_template("form_submission.html")
    html_body = template.render(**context)

    # Build plain-text fallback
    plain_lines = ["New form submission", "=" * 40, ""]
    for key, value in form_data.items():
        plain_lines.append(f"{key}: {value}")
    plain_lines.extend(["", "-" * 40, f"Submitted at: {context['submitted_at']}", f"IP: {client_ip}"])
    plain_body = "\n".join(plain_lines)

    # Determine subject
    subject_detail = form_data.get("subject") or form_data.get("_subject") or "New Submission"
    subject = f"{settings.EMAIL_SUBJECT_PREFIX} {subject_detail}"

    # Construct MIME message
    msg = MIMEMultipart("alternative")
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = settings.EMAIL_TO
    msg["Subject"] = subject
    msg.attach(MIMEText(plain_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    # Send
    await aiosmtplib.send(
        msg,
        hostname=settings.SMTP_HOST,
        port=settings.SMTP_PORT,
        username=settings.SMTP_USER,
        password=settings.SMTP_PASSWORD,
        start_tls=settings.SMTP_USE_TLS,
    )

    logger.info("Form email sent to %s", settings.EMAIL_TO)


async def test_smtp_connection(settings: Settings) -> bool:
    """Test SMTP connection on startup. Returns True if successful."""
    try:
        smtp = aiosmtplib.SMTP(
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            start_tls=settings.SMTP_USE_TLS,
        )
        await smtp.connect()
        await smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        await smtp.quit()
        logger.info("SMTP connection test successful.")
        return True
    except Exception as e:
        logger.warning("SMTP connection test failed: %s. Emails may not send.", e)
        return False
