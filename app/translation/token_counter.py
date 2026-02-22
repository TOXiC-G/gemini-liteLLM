# Using a simple character-based heuristic to avoid dependency on tiktoken
# especially in environments where native C extensions fail to build.

def count_tokens(text: str) -> int:
    """
    Approximate token count using a standard heuristic: 
    ~4 characters per token for English text.
    """
    if not text:
        return 0
    return max(1, len(text) // 4)
