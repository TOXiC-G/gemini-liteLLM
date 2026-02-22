from typing import Optional, List
from gemini_webapi import ModelOutput
from app.schemas.openai_resp import ChatCompletionResponse, Choice, ChoiceMessage, Usage
from app.translation.token_counter import count_tokens
from app.utils.ids import gen_id, gen_timestamp

def translate_chat_response(
    output: ModelOutput, 
    model_name: str, 
    prompt_text: str,
    chat_id: Optional[str] = None,
    chat_metadata: Optional[List[Optional[str]]] = None
) -> ChatCompletionResponse:
    completion_text = output.text
    thoughts = getattr(output, "thoughts", None)
    
    prompt_tokens = count_tokens(prompt_text)
    completion_tokens = count_tokens(completion_text) + (count_tokens(thoughts) if thoughts else 0)
    
    return ChatCompletionResponse(
        id=gen_id(),
        created=gen_timestamp(),
        model=model_name,
        chat_id=chat_id or (output.metadata[0] if getattr(output, "metadata", None) and len(output.metadata) > 0 else None),
        chat_metadata=chat_metadata or getattr(output, "metadata", None),
        choices=[
            Choice(
                index=0,
                message=ChoiceMessage(
                    role="assistant", 
                    content=completion_text,
                    reasoning_content=thoughts
                ),
                finish_reason="stop" if completion_text or thoughts else "length"
            )
        ],
        usage=Usage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens
        )
    )
