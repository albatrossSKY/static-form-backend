from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader, APIKeyQuery
from slowapi import Limiter
from slowapi.util import get_remote_address

from .config import Settings, get_settings

# --- Rate Limiter ---
limiter = Limiter(key_func=get_remote_address)

# --- API Key Schemes ---
api_key_query = APIKeyQuery(name="key", auto_error=False)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def validate_api_key(
    api_key_from_query: str | None = Security(api_key_query),
    api_key_from_header: str | None = Security(api_key_header),
    settings: Settings = Depends(get_settings),
) -> str:
    """Validate the API key from either query parameter or header."""
    api_key = api_key_from_query or api_key_from_header

    if not api_key:
        raise HTTPException(
            status_code=403,
            detail="Missing API key. Provide it via '?key=' query param or 'X-API-Key' header.",
        )

    if api_key != settings.API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key.")

    return api_key


def check_honeypot(form_data: dict, honeypot_field: str) -> bool:
    """Check if the honeypot field was filled (indicates a bot).

    Returns True if the submission looks like spam.
    """
    value = form_data.get(honeypot_field, "")
    return bool(value)
