from contextlib import asynccontextmanager
from fastapi import FastAPI
import structlog
from app.config import settings
from app.providers.gemini_provider import gemini_provider
from app.routers.chat import router as chat_router
from app.routers.completions import router as completions_router
from app.routers.models import router as models_router
from app.routers.sessions import router as sessions_router
from app.middleware.error_handler import ErrorHandlerMiddleware

# Configure logging
structlog.configure(
    processors=[
        structlog.processors.JSONRenderer()
    ]
)
logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("starting_up", app_name=settings.APP_NAME)
    await gemini_provider.start()
    yield
    # Shutdown
    logger.info("shutting_down")
    await gemini_provider.stop()

app = FastAPI(
    title="Gemini OpenAI Proxy",
    description="OpenAI-compatible proxy for Google Gemini. Use your local browser session via browser-cookie3.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(ErrorHandlerMiddleware)

app.include_router(chat_router)
app.include_router(completions_router)
app.include_router(models_router)
app.include_router(sessions_router)

@app.get("/health")
async def health_check():
    return {"status": "ok", "provider": "gemini"}

@app.get("/")
async def root():
    return {"message": "OpenAI-to-Gemini Proxy is running. Use /v1/chat/completions"}
