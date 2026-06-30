import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from .config import get_settings
from .email_service import test_smtp_connection
from .routes import router
from .security import limiter

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    settings = get_settings()
    logger.info("Starting Static Form Backend...")
    logger.info("Allowed origins: %s", settings.cors_origins)
    logger.info("Rate limit: %s", settings.RATE_LIMIT)

    # Test SMTP connection
    await test_smtp_connection(settings)

    yield

    logger.info("Shutting down Static Form Backend.")


# --- App ---
app = FastAPI(
    title="Static Form Backend",
    description="A lightweight backend to receive form submissions from static sites and forward them via email.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url=None,
)

# --- Middleware ---
settings = get_settings()

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["POST", "GET", "OPTIONS"],
    allow_headers=["*"],
)

# --- Routes ---
app.include_router(router)
