import uuid
import time

def gen_id(prefix: str = "chatcmpl") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"

def gen_timestamp() -> int:
    return int(time.time())
