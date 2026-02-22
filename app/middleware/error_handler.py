import structlog
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = structlog.get_logger(__name__)

class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except HTTPException as e:
            # Re-format HTTPException to OpenAI format
            return JSONResponse(
                status_code=e.status_code,
                content={
                    "error": {
                        "message": str(e.detail),
                        "type": "invalid_request_error",
                        "param": None,
                        "code": None
                    }
                }
            )
        except Exception as e:
            logger.error("unhandled_exception", error=str(e), path=request.url.path)
            return JSONResponse(
                status_code=500,
                content={
                    "error": {
                        "message": f"Internal Server Error: {str(e)}",
                        "type": "internal_server_error",
                        "param": None,
                        "code": None
                    }
                }
            )
