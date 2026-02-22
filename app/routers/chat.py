import os
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
import structlog
from app.schemas.openai_req import ChatCompletionRequest
from app.schemas.openai_resp import ChatCompletionResponse
from app.providers.gemini_provider import gemini_provider
from app.translation.request_translator import translate_chat_request
from app.translation.response_translator import translate_chat_response
from app.translation.stream_translator import to_sse_lines
from app.middleware.auth import verify_api_key

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/v1", dependencies=[Depends(verify_api_key)])

def cleanup_files(file_paths: list[str]):
    """Deletes temporary files after request completion."""
    for path in file_paths:
        try:
            if os.path.exists(path):
                os.remove(path)
                logger.debug("cleanup_file_success", path=path)
        except Exception as e:
            logger.warning("cleanup_file_failed", path=path, error=str(e))

@router.post("/chat/completions")
async def chat_completions(request: ChatCompletionRequest, background_tasks: BackgroundTasks):
    logger.info("chat_completion_request", model=request.model, stream=request.stream)
    
    # Translate OpenAI request to Gemini params (async due to image processing)
    full_history, last_message, model, file_paths = await translate_chat_request(request)
    
    # Add cleanup to background tasks
    if file_paths:
        background_tasks.add_task(cleanup_files, file_paths)
    
    try:
        if request.stream:
            # Streaming path
            if request.chat_id:
                # Use ChatSession for stateful continuation - only send the LATEST message
                chat = gemini_provider.client.start_chat(chat_id=request.chat_id)
                gen = chat.send_message_stream(
                    last_message, 
                    files=file_paths if file_paths else None
                )
            else:
                # Stateless single-turn (or first turn) - send full history
                gen = gemini_provider.client.generate_content_stream(
                    full_history, 
                    model=model, 
                    files=file_paths if file_paths else None
                )
                
            return StreamingResponse(
                to_sse_lines(gen, request.model, chat_id=request.chat_id),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Accel-Buffering": "no"
                }
            )

        # Non-streaming path
        if request.chat_id:
            chat = gemini_provider.client.start_chat(chat_id=request.chat_id)
            output = await chat.send_message(
                last_message, 
                files=file_paths if file_paths else None
            )
        else:
            output = await gemini_provider.client.generate_content(
                full_history, 
                model=model, 
                files=file_paths if file_paths else None
            )
            
        return translate_chat_response(
            output, 
            request.model, 
            full_history if not request.chat_id else last_message,
            chat_id=request.chat_id
        )
        
    except Exception as e:
        logger.error("gemini_call_failed", error=str(e))
        # Ensure cleanup happens even on failure
        if file_paths:
            cleanup_files(file_paths)
            
        raise HTTPException(
            status_code=500,
            detail={"error": {"message": f"Gemini API error: {str(e)}", "type": "api_error"}}
        )
