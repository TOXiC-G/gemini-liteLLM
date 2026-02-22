import json
import os
import structlog
from typing import List, Optional

logger = structlog.get_logger(__name__)

class SessionManager:
    def __init__(self, storage_dir: str = "sessions"):
        self.storage_dir = storage_dir
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)

    def _get_path(self, chat_id: str) -> str:
        # Sanitize chat_id to prevent path traversal
        safe_id = "".join(c for c in chat_id if c.isalnum() or c in ("-", "_"))
        return os.path.join(self.storage_dir, f"{safe_id}.json")

    def save_session(self, chat_id: str, metadata: List[Optional[str]]):
        if not chat_id:
            return
        path = self._get_path(chat_id)
        try:
            with open(path, "w") as f:
                json.dump(metadata, f)
            logger.debug("session_saved", chat_id=chat_id)
        except Exception as e:
            logger.warning("session_save_failed", chat_id=chat_id, error=str(e))

    def load_session(self, chat_id: str) -> Optional[List[Optional[str]]]:
        if not chat_id:
            return None
        path = self._get_path(chat_id)
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.warning("session_load_failed", chat_id=chat_id, error=str(e))
            return None

    def delete_session(self, chat_id: str):
        path = self._get_path(chat_id)
        if os.path.exists(path):
            try:
                os.remove(path)
                logger.debug("session_deleted", chat_id=chat_id)
            except Exception as e:
                logger.warning("session_delete_failed", chat_id=chat_id, error=str(e))

session_manager = SessionManager()
