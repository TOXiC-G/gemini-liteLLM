from fastapi import APIRouter, Depends
from app.middleware.auth import verify_api_key

router = APIRouter(prefix="/v1", dependencies=[Depends(verify_api_key)])

@router.get("/models")
async def list_models():
    """
    Returns a static list of supported models in OpenAI format.
    """
    models = [
        {"id": "gemini-3.0-pro", "object": "model", "created": 0, "owned_by": "google"},
        {"id": "gemini-3.0-flash", "object": "model", "created": 0, "owned_by": "google"},
        {"id": "gemini-3.0-flash-thinking", "object": "model", "created": 0, "owned_by": "google"},
        {"id": "gemini-pro", "object": "model", "created": 0, "owned_by": "google"},
        {"id": "gemini-flash", "object": "model", "created": 0, "owned_by": "google"},
    ]
    return {"object": "list", "data": models}
