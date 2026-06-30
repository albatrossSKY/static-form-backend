from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env file."""

    # --- API Security ---
    API_KEY: str = Field(..., description="Secret API key to authenticate form submissions")

    # --- CORS ---
    ALLOWED_ORIGINS: str = Field(
        "*",
        description="Comma-separated list of allowed CORS origins (e.g. https://mysite.github.io,https://example.com)",
    )

    # --- SMTP ---
    SMTP_HOST: str = Field(..., description="SMTP server hostname")
    SMTP_PORT: int = Field(587, description="SMTP server port")
    SMTP_USER: str = Field(..., description="SMTP username")
    SMTP_PASSWORD: str = Field(..., description="SMTP password")
    SMTP_USE_TLS: bool = Field(True, description="Use STARTTLS for SMTP connection")

    # --- Email ---
    EMAIL_FROM: str = Field(..., description="Sender email address")
    EMAIL_TO: str = Field(..., description="Recipient email address (site owner)")
    EMAIL_SUBJECT_PREFIX: str = Field(
        "[Contact Form]", description="Prefix for email subject lines"
    )

    # --- Rate Limiting ---
    RATE_LIMIT: str = Field(
        "5/minute", description="Rate limit per IP (e.g. 5/minute, 10/hour)"
    )

    # --- Spam Protection ---
    HONEYPOT_FIELD: str = Field(
        "_gotcha", description="Name of the hidden honeypot field"
    )

    # --- Redirect ---
    SUCCESS_REDIRECT: str | None = Field(
        None, description="Optional URL to redirect to after successful submission"
    )

    @property
    def cors_origins(self) -> list[str]:
        """Parse comma-separated origins into a list."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()
