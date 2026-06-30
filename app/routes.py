import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse

from .config import Settings, get_settings
from .email_service import send_form_email
from .models import HealthResponse, SubmissionResponse
from .security import check_honeypot, limiter, validate_api_key

logger = logging.getLogger(__name__)

router = APIRouter()

# Internal fields that should be stripped before emailing
INTERNAL_FIELDS = {"key", "_gotcha", "_subject", "_honeypot", "_redirect"}


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse()


@router.post("/submit")
@limiter.limit(lambda: get_settings().RATE_LIMIT)
async def submit_form(
    request: Request,
    _api_key: str = Depends(validate_api_key),
    settings: Settings = Depends(get_settings),
):
    """Receive a form submission, validate it, and forward it via email."""
    # Parse form data
    try:
        form = await request.form()
        form_data = dict(form)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid form data.")

    if not form_data:
        raise HTTPException(status_code=400, detail="Empty form submission.")

    # Honeypot check
    if check_honeypot(form_data, settings.HONEYPOT_FIELD):
        logger.info("Honeypot triggered from %s — rejecting.", request.client.host)
        # Return 200 to not tip off bots, but don't send email
        return SubmissionResponse(message="Form submitted successfully.")

    # Strip internal fields
    clean_data = {
        k: v for k, v in form_data.items()
        if k not in INTERNAL_FIELDS and not k.startswith("_")
    }

    if not clean_data:
        raise HTTPException(status_code=400, detail="No valid form fields submitted.")

    # Send email
    client_ip = request.client.host if request.client else "unknown"
    try:
        await send_form_email(
            form_data=clean_data,
            settings=settings,
            client_ip=client_ip,
        )
    except Exception as e:
        logger.error("Failed to send email: %s", e)
        raise HTTPException(status_code=500, detail="Failed to send form submission.")

    # Redirect or return JSON
    redirect_url = settings.SUCCESS_REDIRECT
    if redirect_url:
        return RedirectResponse(url=redirect_url, status_code=303)

    return SubmissionResponse(redirect=redirect_url)
