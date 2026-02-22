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

### 🤖 Available Models
The following models are supported (as of November 20, 2025):
- `unspecified`: Default Gemini model.
- `gemini-3.0-pro`: Latest pro model.
- `gemini-3.0-flash`: Latest performance-optimized model.
- `gemini-3.0-flash-thinking`: High-reasoning model (includes `reasoning_content`).

---

## 🛠️ Advanced Usage

### Vision (Multi-modal)
Send images just like you would with GPT-4o:
```json
 {
  "model": "gemini-3.0-flash",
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

### 🔄 Multi-turn Conversations
The proxy supports two ways to maintain conversation state. **Both provide genuine multi-turn continuity** by initializing a `ChatSession` inside Gemini.

#### Option A: Server-Side Persistence (`chat_id`)
*   **Best for**: Simple integration, single-server setups.
*   The proxy saves the internal Gemini state to a local JSON file linked to your ID.
```json
{
  "model": "gemini-3.0-flash",
  "chat_id": "my-shared-session-123",
  "messages": [{"role": "user", "content": "What did I just ask you?"}]
}
```

#### Option B: Stateless Client-Managed (`chat_metadata`)
*   **Best for**: Production, load-balanced environments, privacy.
*   The client captures the `chat_metadata` list from the response and sends it back. The proxy remains stateless; no data is saved on the server.
```json
{
  "model": "gemini-3.0-flash",
  "chat_metadata": ["c_d805234dd91c23e8", "r_27f97534d4d7edca", ...],
  "messages": [{"role": "user", "content": "What's my name again?"}]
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
