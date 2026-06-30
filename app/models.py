from pydantic import BaseModel


class SubmissionResponse(BaseModel):
    """Response returned after a successful form submission."""

    success: bool = True
    message: str = "Form submitted successfully."
    redirect: str | None = None


class HealthResponse(BaseModel):
    """Response for the health check endpoint."""

    status: str = "ok"
    service: str = "static-form-backend"
