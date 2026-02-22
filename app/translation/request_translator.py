import os
import base64
import httpx
import tempfile
import uuid
from typing import Dict, Any, List, Tuple, Optional
from app.schemas.openai_req import ChatCompletionRequest, Message
from gemini_webapi.constants import Model

# Mapping OpenAI-style model names to gemini-webapi constants
MODEL_MAP = {
    "gemini-3.0-pro": Model.G_3_0_PRO,
    "gemini-3.0-flash": Model.G_3_0_FLASH,
    "gemini-3.0-flash-thinking": Model.G_3_0_FLASH_THINKING,
    "gemini-pro": Model.G_3_0_PRO,
    "gemini-flash": Model.G_3_0_FLASH,
}

async def translate_chat_request(request: ChatCompletionRequest) -> Tuple[str, str, Any, List[str]]:
    """
    Translates ChatCompletionRequest to (full_history, last_message, model, file_paths).
    Processes images and other files into temporary file paths.
    """
    model = MODEL_MAP.get(request.model, request.model)
    file_paths = []
    
    # Process messages to build prompt and collect files
    full_prompt_parts = []
    last_user_message = ""
    
    for msg in request.messages:
        role_label = "System" if msg.role == "system" else "User" if msg.role == "user" else "Assistant"
        
        msg_text = ""
        if isinstance(msg.content, str):
            msg_text = msg.content
        elif isinstance(msg.content, list):
            part_texts = []
            for part in msg.content:
                part_type = part.get("type")
                if part_type == "text":
                    part_texts.append(part.get("text", ""))
                elif part_type == "image_url":
                    image_data = part.get("image_url", {})
                    url = image_data.get("url", "")
                    if url:
                        path = await _process_image(url)
                        if path:
                            file_paths.append(path)
            msg_text = " ".join(part_texts)
        
        full_prompt_parts.append(f"{role_label}: {msg_text}")
        if msg.role == "user":
            last_user_message = msg_text
    
    # Final prompt for stateless/new sessions
    full_history = "\n\n".join(full_prompt_parts)
    
    return full_history, last_user_message, model, file_paths

async def _process_image(url: str) -> Optional[str]:
    """Downloads or decodes an image and saves to a temp file."""
    try:
        if url.startswith("data:image"):
            # Base64 data
            header, encoded = url.split(",", 1)
            ext = header.split(";")[0].split("/")[1]
            data = base64.b64decode(encoded)
        else:
            # External URL
            async with httpx.AsyncClient() as client:
                resp = await client.get(url, timeout=10.0)
                resp.raise_for_status()
                data = resp.content
                # Try to guess extension from content-type
                content_type = resp.headers.get("Content-Type", "")
                ext = content_type.split("/")[-1] if "/" in content_type else "png"

        # Save to temp file
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, f"gemini_proxy_{uuid.uuid4()}.{ext}")
        with open(temp_path, "wb") as f:
            f.write(data)
        return temp_path
    except Exception:
        # Log error in real implementation
        return None

def humanize_list(items: List[str]) -> str:
    return "\n".join(items)
