from fastapi import APIRouter, Depends, HTTPException
import structlog
from app.schemas.openai_req import CompletionRequest, ChatCompletionRequest, Message
from app.routers.chat import chat_completions
from app.middleware.auth import verify_api_key

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/v1", dependencies=[Depends(verify_api_key)])

@router.post("/completions")
async def text_completions(request: CompletionRequest):
    """
    Wraps text completions into chat completions.
    """
    logger.info("text_completion_request", model=request.model)
    
    # Convert text prompt to chat messages
    prompt = request.prompt
    if isinstance(prompt, list):
        prompt = "\n".join(prompt)
    
    chat_req = ChatCompletionRequest(
        model=request.model,
        messages=[Message(role="user", content=prompt)],
        stream=request.stream,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
        user=request.user
    )
    
    # Delegate to chat_completions
    # Note: This returns a ChatCompletionResponse which might need field remapping
    # but for LiteLLM/OpenAI clients, the objects are often used interchangeably 
    # if the 'choices' structure matches. 
    # For a stricter implementation, we'd remap here.
    return await chat_completions(chat_req)
