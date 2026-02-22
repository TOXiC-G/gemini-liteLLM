from fastapi import APIRouter, Depends, HTTPException
import structlog
from app.providers.gemini_provider import gemini_provider
from app.utils.sessions import session_manager
from app.middleware.auth import verify_api_key

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/v1", dependencies=[Depends(verify_api_key)])

@router.delete("/chat/{chat_id}")
async def delete_chat(chat_id: str):
    """Deletes a specific chat history on the Gemini server."""
    logger.info("delete_chat_request", chat_id=chat_id)
    try:
        await gemini_provider.client.delete_chat(chat_id)
        session_manager.delete_session(chat_id)
        return {"status": "success", "message": f"Chat {chat_id} deleted."}
    except Exception as e:
        logger.error("delete_chat_failed", chat_id=chat_id, error=str(e))
        raise HTTPException(
            status_code=500,
            detail={"error": {"message": f"Failed to delete chat: {str(e)}", "type": "api_error"}}
        )

from pydantic import BaseModel

class CookieRefreshRequest(BaseModel):
    sid: str
    sidts: str

@router.post("/auth/refresh")
async def refresh_cookies(data: CookieRefreshRequest):
    """Updates the cookies.txt file and reloads the Gemini client."""
    logger.info("cookie_refresh_request")
    try:
        gemini_provider.update_cookie_file(data.sid, data.sidts)
        await gemini_provider.reload()
        return {"status": "success", "message": "Cookies updated and client reloaded."}
    except Exception as e:
        logger.error("cookie_refresh_failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail={"error": {"message": f"Failed to refresh cookies: {str(e)}", "type": "api_error"}}
        )
