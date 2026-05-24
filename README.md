# 🦙 Private API Hosting — OpenAI Compatible

Run your own **private, OpenAI-compatible AI API server** on your laptop using Meta LLaMA 3 8B. No subscriptions, no token limits, no data leaving your machine. Works with OpenClaw, ChatBox, Open WebUI, and any app that supports custom OpenAI APIs.

---

## ✨ Features

- 🔐 **API key authentication** — generate, manage, and disable keys
- 🤖 **OpenAI-compatible** — works with any app that supports custom OpenAI endpoints
- 💬 **Built-in Chat UI** — beautiful web interface, works from any browser
- 🌐 **Public access** — share with anyone via ngrok or Cloudflare Tunnel
- 📊 **Usage tracking** — see how many requests each key has made
- 💰 **Zero cost per message** — unlimited usage on your own hardware
- 🔒 **100% private** — your data never leaves your machine

---

## 📁 Files

| File | Description |
|---|---|
| `server.py` | FastAPI server — handles auth, model loading, all API endpoints |
| `chat.html` | Standalone chat UI — open in any browser, no install needed |

---

## 🖥️ Requirements

| Requirement | Details |
|---|---|
| OS | Windows / macOS / Linux |
| Python | 3.10 or higher |
| RAM | 8GB minimum (16GB recommended) |
| Disk Space | ~6GB free (for the model file) |
| CPU | Any modern CPU (GPU optional) |

---

## 🚀 Complete Setup Guide

### Step 1 — Install Python

Download and install Python 3.10+ from:
```
https://www.python.org/downloads/
```
> ✅ Make sure to check **"Add Python to PATH"** during installation on Windows.

Verify installation:
```bash
python --version
```

---

### Step 2 — Install Dependencies

Open terminal / command prompt and run:
```bash
pip install fastapi uvicorn gpt4all python-jose
```

---

### Step 3 — Download the AI Model

**Recommended Model: Meta LLaMA 3 8B Instruct Q4_K_M (~5GB)**

Click the link below — download starts automatically:
```
https://huggingface.co/MaziyarPanahi/Meta-Llama-3-8B-Instruct-GGUF/resolve/main/Meta-Llama-3-8B-Instruct.Q4_K_M.gguf
```

Alternative mirror if above is slow:
```
https://huggingface.co/QuantFactory/Meta-Llama-3-8B-Instruct-GGUF/resolve/main/Meta-Llama-3-8B-Instruct.Q4_K_M.gguf
```

**After downloading, move the file to:**

| OS | Path |
|---|---|
| Windows | `C:\Users\<YourUsername>\.cache\gpt4all\` |
| macOS | `~/.cache/gpt4all/` |
| Linux | `~/.cache/gpt4all/` |

> 💡 Create the folder if it doesn't exist.

---

### Step 4 — Clone the Repo

```bash
git clone https://github.com/YourUsername/private-api-hosting-openai-compatible.git
cd private-api-hosting-openai-compatible
```

---

### Step 5 — Configure server.py

Open `server.py` and update these lines at the top:

```python
# Line 13 — your model filename (must match exactly)
MODEL_FILENAME = "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf"

# Line 14 — folder where your model file is saved
MODEL_PATH = r"C:\Users\YourUsername\.cache\gpt4all"   # Windows
# MODEL_PATH = "/Users/YourUsername/.cache/gpt4all"    # macOS/Linux

# Line 15 — where api_keys.json will be saved
KEYS_FILE = r"C:\path\to\your\project\api_keys.json"

# Line 16 — change this to a strong password!
ADMIN_SECRET = "your-strong-password-here"
```

---

### Step 6 — Run the Server

```bash
python server.py
```

You should see:
```
Loading model: Meta-Llama-3-8B-Instruct.Q4_K_M.gguf ...
This may take 20-40 seconds for the 8B model...
Model loaded and ready!

INFO:     Uvicorn running on http://0.0.0.0:8000
```

> ⏳ First load takes 20-40 seconds — this is normal for the 8B model.

---

### Step 7 — Create Your First API Key

Open a new terminal and run:

```bash
curl -X POST http://localhost:8000/generate-key \
  -H "Content-Type: application/json" \
  -d '{"name": "mykey", "admin_secret": "your-strong-password-here"}'
```

**Windows Command Prompt:**
```cmd
curl -X POST http://localhost:8000/generate-key -H "Content-Type: application/json" -d "{\"name\": \"mykey\", \"admin_secret\": \"your-strong-password-here\"}"
```

Response:
```json
{"api_key": "llama-abc123...", "name": "mykey"}
```

> 🔑 Save this key — you'll need it for all API requests.

---

### Step 8 — Test the API

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -H "x-api-key: llama-abc123..." \
  -d '{"message": "Hello! Who are you?"}'
```

Expected response:
```json
{
  "response": "Hello! I'm an AI assistant...",
  "model": "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf",
  "user": "mykey",
  "tokens_generated": 42
}
```

---

### Step 9 — Open the Chat UI

Open `chat.html` in your browser. Click **Config** and enter:
- **API URL:** `http://localhost:8000`
- **API Key:** your generated key

Click **Save & connect** — the dot turns green when connected. Start chatting!

> 💡 Visit `http://localhost:8000/docs` for the interactive API explorer.

---

## 🌐 Make It Public with ngrok

To share your API with others over the internet:

### Option A — ngrok (requires free account)

**1. Download ngrok:**
```
https://ngrok.com/download
```

**2. Sign up for a free account:**
```
https://dashboard.ngrok.com/signup
```

**3. Add your authtoken (run once):**
```bash
ngrok config add-authtoken YOUR_TOKEN_HERE
```
Get your token from: `https://dashboard.ngrok.com/get-started/your-authtoken`

**4. Start the tunnel:**
```bash
ngrok http 8000
```

You'll get a public URL like:
```
https://abc123.ngrok-free.app
```

---

### Option B — Cloudflare Tunnel (free, no account needed)

**1. Download cloudflared:**
```
https://github.com/cloudflare/cloudflared/releases/latest
```

**2. Start the tunnel:**
```bash
cloudflared tunnel --url http://localhost:8000
```

You'll instantly get a URL like:
```
https://something-random.trycloudflare.com
```

> ✅ No signup, no token, completely free.

---

### Using the Public URL

Once you have a public URL, update the chat UI:
1. Open `chat.html` → click **Config**
2. Change API URL to your public URL (e.g. `https://abc123.ngrok-free.app`)
3. Click **Save & connect**

Share this URL + an API key with anyone — they can now chat with your model from anywhere!

---

## 🔌 Connect to OpenClaw (or any OpenAI-compatible app)

Your server exposes a fully OpenAI-compatible endpoint at `/v1/chat/completions`.

### Settings to use in any app:

| Field | Value |
|---|---|
| API Base URL | `https://your-ngrok-url.ngrok-free.app/v1` |
| API Key | `llama-abc123...` (your generated key) |
| Model ID | `local` |

### For OpenClaw specifically:

Find your config file at:
- **Windows:** `C:\Users\<YourUsername>\.openclaw\openclaw.json`
- **macOS/Linux:** `~/.openclaw/openclaw.json`

Add this to the config:
```json
{
  "models": {
    "mode": "merge",
    "providers": {
      "local-llama": {
        "baseUrl": "https://your-ngrok-url.ngrok-free.app/v1",
        "apiKey": "llama-abc123...",
        "api": "openai-completions",
        "models": [
          {
            "id": "local",
            "name": "Local LLaMA 8B",
            "reasoning": false,
            "input": ["text"],
            "cost": { "input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0 },
            "contextWindow": 8192,
            "maxTokens": 512
          }
        ]
      }
    }
  },
  "agents": {
    "defaults": {
      "models": {
        "local-llama/local": {
          "alias": "local"
        }
      }
    }
  }
}
```

Apply the config:
```bash
openclaw gateway config.apply --file ~/.openclaw/openclaw.json
```

Switch to your model:
```
/model local
```

---

## 📖 API Reference

All endpoints except `/`, `/health`, and `/v1/models` require an API key.

### Authentication
Pass your key in the request header:
```
x-api-key: llama-abc123...
```
Or as a Bearer token (for OpenAI-compatible clients):
```
Authorization: Bearer llama-abc123...
```

---

### `GET /`
Check server status.
```json
{"status": "running", "model": "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf"}
```

---

### `GET /health`
Simple health check.
```json
{"status": "ok", "model_loaded": true}
```

---

### `POST /chat`
Send a message, get a response.

**Headers:** `x-api-key: llama-...`

**Body:**
```json
{
  "message": "Explain black holes simply",
  "max_tokens": 512,
  "temperature": 0.7,
  "stream": false
}
```

**Response:**
```json
{
  "response": "Black holes are regions of space...",
  "model": "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf",
  "user": "mykey",
  "tokens_generated": 87
}
```

---

### `POST /v1/chat/completions`
OpenAI-compatible endpoint. Works with any OpenAI client library.

```python
import openai

client = openai.OpenAI(
    base_url="https://your-ngrok-url.ngrok-free.app/v1",
    api_key="llama-abc123..."
)

response = client.chat.completions.create(
    model="local",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(response.choices[0].message.content)
```

---

### `GET /v1/models`
Lists available models (required by OpenAI-compatible apps for verification).

---

### `POST /generate-key`
Create a new API key.
```json
{"name": "friend_john", "admin_secret": "your-password"}
```

---

### `GET /keys?admin_secret=...`
List all keys and usage stats.

---

### `DELETE /keys/{key}?admin_secret=...`
Disable a key.

---

### `DELETE /keys/{key}/delete?admin_secret=...`
Permanently delete a key.

---

## 🧩 Tech Stack

| Component | Technology |
|---|---|
| AI Model | Meta LLaMA 3 8B (GGUF Q4_K_M quantized) |
| AI Runtime | GPT4All |
| API Server | FastAPI + Uvicorn |
| Tunneling | ngrok / Cloudflare Tunnel |
| Chat UI | Vanilla HTML / CSS / JS |

---

## 🛡️ Security Tips

- **Change `ADMIN_SECRET`** before running — never use the default
- **Don't share your admin secret** — only share API keys with others
- **Disable keys** you no longer need via the `/keys/{key}` endpoint
- **ngrok/Cloudflare URLs are public** — only give keys to people you trust
- **All conversations stay on your machine** — nothing is sent to any cloud

---

## ❓ Troubleshooting

| Problem | Fix |
|---|---|
| `Model file does not exist` | Check `MODEL_FILENAME` and `MODEL_PATH` in `server.py` match exactly |
| `Failed to load .dll` errors | Harmless — just means no NVIDIA GPU, runs on CPU fine |
| `422 Unprocessable Content` | Update to latest `server.py` — older versions don't handle all OpenAI fields |
| Server starts then immediately stops | Run `python server.py` directly to see the full error |
| ngrok `authentication failed` | Run `ngrok config add-authtoken YOUR_TOKEN` first |
| Chat UI shows "server offline" | Open `http://localhost:8000` in browser — use `localhost` not `0.0.0.0` |
| Slow responses | Normal on CPU — 8B model takes 15-60 seconds per response |

---

## 📄 License

MIT — free to use, modify, and share.

---

## 🙌 Credits

Built with [GPT4All](https://github.com/nomic-ai/gpt4all) and [Meta LLaMA 3](https://llama.meta.com/). Inspired by the idea that powerful AI shouldn't require expensive API subscriptions.

---

⭐ **If this helped you, drop a star on the repo!**
