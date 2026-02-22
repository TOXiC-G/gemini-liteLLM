from fastapi import Request, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.config import settings

security = HTTPBearer()

async def verify_api_key(auth: HTTPAuthorizationCredentials = Security(security)):
    token = auth.credentials.strip()
    if token not in settings.PROXY_API_KEYS:
        raise HTTPException(
            status_code=401,
            detail={"error": {"message": "Invalid API key", "type": "authentication_error"}}
        )
    return token
