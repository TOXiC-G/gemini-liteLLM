import json
import structlog
from typing import AsyncGenerator, Optional, Any, List
from gemini_webapi import ModelOutput
from app.utils.ids import gen_id, gen_timestamp
from app.utils.sessions import session_manager

logger = structlog.get_logger(__name__)

async def to_sse_lines(
    gen: AsyncGenerator[ModelOutput, None],
    model_name: str,
    chat_id: Optional[str] = None,
    chat_session: Any = None,
    chat_metadata: Optional[List[Optional[str]]] = None
) -> AsyncGenerator[str, None]:
    """
    Consumes a Gemini ModelOutput generator and yields OpenAI-compatible SSE data lines.
    """
    req_id = gen_id()
    created = gen_timestamp()

    try:
        async for chunk in gen:
            # chunk.text_delta contains the incremental text
            # chunk.thoughts contains incremental thoughts if available
            delta_content = chunk.text_delta
            thoughts_delta = getattr(chunk, "thoughts", None)
            
            if not delta_content and not thoughts_delta and not chunk.text:
                continue

            delta = {}
            if delta_content:
                delta["content"] = delta_content
            if thoughts_delta:
                delta["reasoning_content"] = thoughts_delta

            data = {
                "id": req_id,
                "object": "chat.completion.chunk",
                "created": created,
                "model": model_name,
                "chat_id": chat_id or (chunk.metadata[0] if getattr(chunk, "metadata", None) and len(chunk.metadata) > 0 else None),
                "chat_metadata": chat_metadata or getattr(chunk, "metadata", None),
                "choices": [{
                    "index": 0,
                    "delta": delta,
                    "finish_reason": None
                }]
            }
            yield f"data: {json.dumps(data)}\n\n"

        # Final sentinel chunk
        final_data = {
            "id": req_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": model_name,
            "chat_id": chat_id,
            "chat_metadata": chat_metadata,
            "choices": [{
                "index": 0,
                "delta": {},
                "finish_reason": "stop"
            }]
        }
        if chat_session and getattr(chat_session, "cid", None):
            session_manager.save_session(chat_session.cid, chat_session.metadata)

        yield "data: [DONE]\n\n"

    except Exception as e:
        logger.error("streaming_error", error=str(e))
        error_data = {
            "error": {
                "message": f"Stream error: {str(e)}",
                "type": "api_error"
            }
        }
        yield f"data: {json.dumps(error_data)}\n\n"
        yield "data: [DONE]\n\n"
