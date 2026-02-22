import structlog
import os
from gemini_webapi import GeminiClient
from app.config import settings

logger = structlog.get_logger(__name__)

class GeminiProvider:
    def __init__(self):
        self._client: GeminiClient | None = None

    def _load_cookies_from_file(self) -> dict[str, str]:
        """Parses the custom cookies.txt format provided by the user."""
        cookies = {}
        path = settings.COOKIES_FILE_PATH
        if not path or not os.path.exists(path):
            return cookies
            
        try:
            with open(path, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f.readlines() if line.strip()]
                
            # Expecting pairs: Header line followed by Value line
            for i in range(0, len(lines) - 1, 2):
                key = lines[i]
                value = lines[i+1]
                if key == "GEMINI_SECURE_1PSID":
                    cookies["1PSID"] = value
                elif key == "GEMINI_SECURE_1PSIDTS":
                    cookies["1PSIDTS"] = value
            
            if cookies:
                logger.info("loaded_cookies_from_file", path=path, count=len(cookies))
        except Exception as e:
            logger.error("failed_to_load_cookies_from_file", path=path, error=str(e))
            
        return cookies

    def update_cookie_file(self, sid: str, sidts: str):
        """Overwrites the cookies.txt file with new values."""
        path = settings.COOKIES_FILE_PATH
        if not path:
            raise ValueError("COOKIES_FILE_PATH not configured")
            
        content = f"GEMINI_SECURE_1PSID\n{sid}\n\nGEMINI_SECURE_1PSIDTS\n{sidts}\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info("cookie_file_updated", path=path)

    async def reload(self):
        """Restarts the client with fresh cookies."""
        logger.info("reloading_gemini_client")
        await self.stop()
        await self.start()

    async def start(self):
        """
        Initialize the GeminiClient. 
        If GEMINI_SECURE_1PSID is provided in settings, it uses that.
        Otherwise, it relies on browser-cookie3 (handled internally by GeminiClient() if no args passed).
        """
        sid = settings.GEMINI_SECURE_1PSID
        sidts = settings.GEMINI_SECURE_1PSIDTS
        proxy = settings.GEMINI_PROXY

        # Priority: 1. Manual file, 2. Env vars, 3. Browser-cookie3 (automatic)
        file_cookies = self._load_cookies_from_file()
        
        # Override sid/sidts if found in file
        sid = file_cookies.get("1PSID") or sid
        sidts = file_cookies.get("1PSIDTS") or sidts
        
        logger.info("initializing_gemini_client", 
                 use_file_cookies=bool(file_cookies),
                 use_env_cookies=bool(sid and not file_cookies),
                 proxy=proxy)

        try:
            if sid:
                # Manual cookies (from file or env)
                self._client = GeminiClient(sid, sidts, proxy=proxy)
            else:
                # browser-cookie3 automatic import
                # Note: GeminiClient() without args attempts to import browser-cookie3
                self._client = GeminiClient(proxy=proxy)

            await self._client.init(
                timeout=settings.CLIENT_TIMEOUT, 
                auto_close=False, 
                close_delay=300, 
                auto_refresh=True
            )
            logger.info("gemini_client_initialized_successfully")
        except Exception as e:
            logger.error("gemini_client_initialization_failed", error=str(e))
            raise

    async def stop(self):
        if self._client:
            await self._client.close()
            logger.info("gemini_client_stopped")

    @property
    def client(self) -> GeminiClient:
        if not self._client:
            raise RuntimeError("GeminiProvider not started")
        return self._client

# Singleton instance
gemini_provider = GeminiProvider()
