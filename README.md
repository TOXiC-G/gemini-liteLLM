# Gemini-liteLLM 🚀

A production-ready **OpenAI-compatible proxy** for Google Gemini. Bridge the gap between existing OpenAI/LiteLLM software and Gemini with **zero code changes** required.

## 🌟 Key Features

- **OpenAI Compatible**: Supports `/v1/chat/completions`, `/v1/completions`, and `/v1/models`.
- **Vision Support**: OpenAI-style image requests (Base64 or URL).
- **Thinking Process**: Extracts and streams Gemini's internal "thoughts" into the `reasoning_content` field.
- **Stateful Sessions**: Automatically persists and resumes conversations via `chat_id`.
- **SSE Streaming**: Full support for real-time streaming responses.
- **Live Auth Refresh**: Update cookies dynamically via the `/v1/auth/refresh` endpoint without restarting.
- **Windows Friendly**: Specialized `cookies.txt` handling to bypass browser permission issues.

---

## 🚀 Quick Start

### 1. Installation
Clone the repository and install dependencies:
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configuration
Copy `.env.example` to `.env` and set your proxy API key:
```env
PROXY_API_KEYS=your-secret-key
```

### 3. Authentication (Gemini Cookies)
Create a `cookies.txt` file in the project root with your Gemini session tokens:
```text
GEMINI_SECURE_1PSID
<your_1psid_value>

GEMINI_SECURE_1PSIDTS
<your_1psidts_value>
```
> [!TIP]
> You can find these values in your browser cookies at [gemini.google.com](https://gemini.google.com).

### 4. Run the Server
```bash
uvicorn app.main:app --reload
```
The server will start at `http://localhost:8000`.

---

## 🛠️ Advanced Usage

### Vision (Multi-modal)
Send images just like you would with GPT-4o:
```json
 {
  "model": "gemini-flash",
  "messages": [
    {
      "role": "user",
      "content": [
        {"type": "text", "text": "What is in this image?"},
        {"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}}
      ]
    }
  ]
}
```

### Thinking Models
Use `gemini-3.0-flash-thinking` to get deep reasoning:
```json
{
  "model": "gemini-3.0-flash-thinking",
  "messages": [{"role": "user", "content": "Solve this complex puzzle..."}]
}
```
The response will include a `reasoning_content` field with the model's inner monologue.

### Stateful Multi-turn
The proxy returns a `chat_id` in every response. To continue a thread, pass it back:
```json
{
  "model": "gemini-flash",
  "chat_id": "previous_conversation_id",
  "messages": [{"role": "user", "content": "What did I just ask you?"}]
}
```

---

## 📡 Management Endpoints

- **`GET /docs`**: Built-in Swagger UI for testing all endpoints.
- **`POST /v1/auth/refresh`**: Update `sid` and `sidts` tokens live.
- **`DELETE /v1/chat/{chat_id}`**: Delete a conversation from your Gemini history.
- **`GET / health`**: Check server and provider status.

---

## 🏗️ Architecture

```mermaid
graph LR
    A[Client App] -->|OpenAI Wire Format| B[FastAPI Proxy]
    B -->|Translation Layer| C[Gemini Provider]
    C -->|Reverse Engineered API| D[Google Gemini]
    B -->|Cleanup Tasks| E[Temp Files]
```

## 📜 License
MIT License - feel free to use and modify! Proudly built for the open AI community.
