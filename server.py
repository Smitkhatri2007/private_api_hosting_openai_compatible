import os
import secrets
import json
import time
from typing import Optional
from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from gpt4all import GPT4All

# ================================================
#                 CONFIGURATION
# ================================================
# Model filename — must match exactly what's in your model folder
MODEL_FILENAME = "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf"

# Path to the folder containing your model file
# Windows example: r"C:\Users\YourUsername\.cache\gpt4all"
# macOS/Linux example: "/Users/YourUsername/.cache/gpt4all"
MODEL_PATH = r"C:\Users\YourUsername\.cache\gpt4all"

# Path where api_keys.json will be saved
# Windows example: r"C:\path\to\your\project\api_keys.json"
# macOS/Linux example: "./api_keys.json"
KEYS_FILE = "./api_keys.json"

# Change this to a strong password — used to create/manage API keys
ADMIN_SECRET = "change-this-to-a-strong-password"

SYSTEM_PROMPT = """You are a helpful, knowledgeable, and concise AI assistant.
- Answer clearly and directly.
- If you don't know something, say so honestly.
- Use bullet points or numbered lists when explaining steps or multiple points.
- Keep responses focused and avoid unnecessary filler phrases."""

# LLaMA 3 special tokens — stop generation when these appear
LLAMA3_STOP_TOKENS = [
    "<|eot_id|>",
    "<|start_header_id|>",
    "<|end_header_id|>",
    "<|begin_of_text|>",
]

# ================================================
#                 APP INIT
# ================================================
app = FastAPI(
    title="Local LLaMA API",
    version="1.0",
    description="Private AI API server powered by Meta LLaMA running locally."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================================================
#              LOAD MODEL AT STARTUP
# ================================================
print(f"Loading model: {MODEL_FILENAME} ...")
print("This may take 20-40 seconds for the 8B model...")
try:
    model = GPT4All(
        MODEL_FILENAME,
        model_path=MODEL_PATH,
        allow_download=False,
        device='cpu'
    )
    print("Model loaded and ready!\n")
except Exception as e:
    print(f"Failed to load model: {e}")
    exit(1)

# ================================================
#              API KEY HELPERS
# ================================================
def load_keys() -> dict:
    if os.path.exists(KEYS_FILE):
        with open(KEYS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_keys(keys: dict):
    with open(KEYS_FILE, "w") as f:
        json.dump(keys, f, indent=2)

def validate_key(api_key: str) -> dict:
    if not api_key:
        raise HTTPException(status_code=401, detail="API key required")
    keys = load_keys()
    if api_key not in keys:
        raise HTTPException(status_code=401, detail="Invalid API key")
    if not keys[api_key].get("active", True):
        raise HTTPException(status_code=403, detail="API key is disabled")
    return keys[api_key]

def track_usage(api_key: str):
    keys = load_keys()
    if api_key in keys:
        keys[api_key]["request_count"] = keys[api_key].get("request_count", 0) + 1
        keys[api_key]["last_used"] = time.strftime("%Y-%m-%d %H:%M:%S")
        save_keys(keys)

def extract_text_from_content(content) -> str:
    """Handle content that is either a plain string or a list of content blocks."""
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        # OpenAI format: [{"type": "text", "text": "..."}, ...]
        return " ".join(
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("type") == "text"
        )
    return ""

def generate_response(message: str, max_tokens: int = 512, temperature: float = 0.7) -> str:
    """Core generation function shared by all endpoints."""
    # Safety clamp — prevent huge requests from freezing the server
    max_tokens = min(max(max_tokens, 64), 1024)
    temperature = min(max(temperature, 0.1), 1.5)

    full_response = []
    buffer = ""
    with model.chat_session(system_prompt=SYSTEM_PROMPT):
        for token in model.generate(
            message,
            max_tokens=max_tokens,
            temp=temperature,
            top_k=40,
            top_p=0.9,
            repeat_penalty=1.18,
            streaming=True,
        ):
            buffer += token
            if any(stop in buffer for stop in LLAMA3_STOP_TOKENS):
                break
            full_response.append(token)
    return "".join(full_response).strip()

# ================================================
#              REQUEST MODELS
# ================================================
class ChatRequest(BaseModel):
    message: str
    stream: Optional[bool] = False
    max_tokens: Optional[int] = 512
    temperature: Optional[float] = 0.7

class GenerateKeyRequest(BaseModel):
    name: str
    admin_secret: str

# ================================================
#                   ROUTES
# ================================================

@app.get("/")
def root():
    return {
        "status": "running",
        "model": MODEL_FILENAME,
        "docs": "Visit /docs for full API documentation"
    }

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": True}

# ------------------------------------------------
#              API Key Management
# ------------------------------------------------

@app.post("/generate-key")
def generate_key(req: GenerateKeyRequest):
    """Create a new API key. Requires admin secret."""
    if req.admin_secret != ADMIN_SECRET:
        raise HTTPException(status_code=403, detail="Wrong admin secret")
    new_key = "llama-" + secrets.token_hex(24)
    keys = load_keys()
    keys[new_key] = {
        "name": req.name,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "active": True,
        "request_count": 0,
        "last_used": None
    }
    save_keys(keys)
    return {"api_key": new_key, "name": req.name}

@app.get("/keys")
def list_keys(admin_secret: str):
    """List all API keys and usage stats."""
    if admin_secret != ADMIN_SECRET:
        raise HTTPException(status_code=403, detail="Wrong admin secret")
    return load_keys()

@app.delete("/keys/{key}")
def disable_key(key: str, admin_secret: str):
    """Disable an API key."""
    if admin_secret != ADMIN_SECRET:
        raise HTTPException(status_code=403, detail="Wrong admin secret")
    keys = load_keys()
    if key not in keys:
        raise HTTPException(status_code=404, detail="Key not found")
    keys[key]["active"] = False
    save_keys(keys)
    return {"status": "disabled", "key": key}

@app.delete("/keys/{key}/delete")
def delete_key(key: str, admin_secret: str):
    """Permanently delete an API key."""
    if admin_secret != ADMIN_SECRET:
        raise HTTPException(status_code=403, detail="Wrong admin secret")
    keys = load_keys()
    if key not in keys:
        raise HTTPException(status_code=404, detail="Key not found")
    del keys[key]
    save_keys(keys)
    return {"status": "deleted", "key": key}

# ------------------------------------------------
#              Custom Chat Endpoint
# ------------------------------------------------

@app.post("/chat")
def chat(req: ChatRequest, x_api_key: str = Header(...)):
    """Send a message, get a response. Pass your API key in x-api-key header."""
    key_data = validate_key(x_api_key)
    track_usage(x_api_key)

    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    if req.stream:
        def stream_generate():
            buffer = ""
            with model.chat_session(system_prompt=SYSTEM_PROMPT):
                for token in model.generate(
                    req.message,
                    max_tokens=min(req.max_tokens, 1024),
                    temp=req.temperature,
                    top_k=40, top_p=0.9, repeat_penalty=1.18,
                    streaming=True,
                ):
                    buffer += token
                    if any(stop in buffer for stop in LLAMA3_STOP_TOKENS):
                        break
                    yield token
        return StreamingResponse(stream_generate(), media_type="text/plain")

    response = generate_response(req.message, req.max_tokens, req.temperature)
    return {
        "response": response,
        "model": MODEL_FILENAME,
        "user": key_data["name"],
        "tokens_generated": len(response.split())
    }

# ------------------------------------------------
#         OpenAI-Compatible Endpoints
# ------------------------------------------------

@app.get("/v1/models")
def list_models(authorization: str = Header(None), x_api_key: str = Header(None)):
    """OpenAI-compatible models list — required by apps like OpenClaw for verification."""
    return {
        "object": "list",
        "data": [
            {
                "id": "local",
                "object": "model",
                "created": 1700000000,
                "owned_by": "local"
            }
        ]
    }

@app.post("/v1/chat/completions")
async def openai_chat(
    request: Request,
    x_api_key: str = Header(None),
    authorization: str = Header(None)
):
    """
    OpenAI-compatible chat endpoint.
    Works with OpenClaw, ChatBox, Open WebUI, and any app supporting custom OpenAI APIs.
    Handles plain string content AND list-format content blocks.
    Ignores unsupported fields like tools, tool_choice, functions, etc.
    """
    # Auth
    key = x_api_key or (authorization.replace("Bearer ", "") if authorization else None)
    if not key:
        raise HTTPException(status_code=401, detail="API key required")
    validate_key(key)
    track_usage(key)

    # Parse raw body — accepts any JSON regardless of extra fields
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    messages    = body.get("messages", [])
    max_tokens  = int(body.get("max_tokens") or 512)
    temperature = float(body.get("temperature") or 0.7)

    # Extract the last user message
    # Handles both string content and list content blocks (OpenClaw sends lists)
    user_message = ""
    for m in reversed(messages):
        if m.get("role") == "user":
            user_message = extract_text_from_content(m.get("content", ""))
            break

    if not user_message.strip():
        raise HTTPException(status_code=400, detail="No user message found")

    response_text = generate_response(user_message, max_tokens, temperature)

    return {
        "id": f"chatcmpl-{secrets.token_hex(8)}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": MODEL_FILENAME,
        "choices": [{
            "index": 0,
            "message": {
                "role": "assistant",
                "content": response_text
            },
            "finish_reason": "stop"
        }],
        "usage": {
            "prompt_tokens": len(user_message.split()),
            "completion_tokens": len(response_text.split()),
            "total_tokens": len(user_message.split()) + len(response_text.split())
        }
    }

# ================================================
#                  ENTRY POINT
# ================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
