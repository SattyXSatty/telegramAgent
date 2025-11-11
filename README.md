# Cortex-R Agent

A reasoning-driven AI agent with tool-use capabilities, memory, and multi-interface support (CLI and Telegram).

## Features

- 🧠 **Reasoning Loop** - Multi-step planning with perception, memory, and action
- 🔧 **Tool Integration** - Math, document search, web search via MCP servers
- 💾 **Semantic Memory** - FAISS-based memory with embeddings
- 📱 **Telegram Bot** - Real-time streaming responses
- 🌐 **SSE Server** - Event streaming for live updates
- 🎯 **LLM Function Calling** - Structured tool selection and execution

## 🚀 Quick Start

**New to the project?** → See [START_HERE.md](START_HERE.md) for step-by-step testing guide!

## Setup

### 1. Install Dependencies

**Option A: Using UV (Recommended - 10x faster)**
```bash
# Install UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv pip install -e .
```

**Option B: Using pip**
```bash
pip install -e .
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your API keys:
```
GEMINI_API_KEY=your_gemini_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

### 3. Start Ollama (for embeddings)

```bash
ollama serve
ollama pull nomic-embed-text
ollama pull phi4
ollama pull gemma3:12b
```

### 4. Run the Agent

#### CLI Mode
```bash
# With UV
uv run cortex-agent

# Or with Python
python agent.py
```

#### Telegram Mode
```bash
# Option 1: Use convenience script (auto-detects UV)
./start_all.sh

# Option 2: Manual with UV
# Terminal 1: Start SSE Server
uv run cortex-sse

# Terminal 2: Start Telegram Bot
uv run cortex-telegram

# Option 3: Manual with Python
# Terminal 1: Start SSE Server
python sse_server.py

# Terminal 2: Start Telegram Bot
python telegram_bot.py
```

## Usage Examples

### CLI
```bash
$ python agent.py
🧠 Cortex-R Agent Ready
🧑 What do you want to solve today? → What is 25 + 17?

[agent] Starting session: session-1234567890-abc123
[loop] Step 1 of 3
[perception] Intent: add two numbers, Hint: add
[plan] FUNCTION_CALL: add|a=25|b=17
[action] add → 42

💡 Final Answer: 42
```

### Telegram
1. Open your bot in Telegram
2. Send: "What is 25 + 17?"
3. Watch real-time updates:
   - 🤔 Processing your query...
   - 🧠 Intent: add two numbers
   - ⚙️ Using tool: add
   - ✅ Tool result: 42
   - 💡 42

## Architecture

```
User → [CLI / Telegram Bot] → SSE Server → Agent Loop → MCP Servers
                                              ↓
                                        Memory (FAISS)
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed system design.

## Available Tools

### Math Operations (mcp_server_1.py)
- Basic: add, subtract, multiply, divide
- Advanced: sqrt, power, factorial, cbrt
- Trigonometry: sin, cos, tan
- Python sandbox execution
- Shell commands (restricted)

### Document Processing (mcp_server_2.py)
- PDF extraction with image captioning
- Web page extraction
- FAISS document search
- Semantic chunking

### Web Search (mcp_server_3.py)
- DuckDuckGo search
- Web content fetching
- Rate limiting

## Configuration

### config/profiles.yaml
```yaml
agent:
  name: Cortex-R
  id: cortex_r_001

strategy:
  type: conservative
  max_steps: 3

memory:
  top_k: 3
  type_filter: tool_output
  embedding_model: nomic-embed-text

mcp_servers:
  - id: math
    script: mcp_server_1.py
  - id: documents
    script: mcp_server_2.py
  - id: websearch
    script: mcp_server_3.py
```

### config/models.json
```json
{
  "defaults": {
    "text_generation": "gemini",
    "embedding": "nomic"
  },
  "models": {
    "gemini": {
      "type": "gemini",
      "model": "gemini-2.0-flash"
    }
  }
}
```

## Testing

### Test SSE Server
```bash
python test_sse.py
```

### Test with curl
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 5 + 3?", "chat_id": "test"}'
```

### Health Check
```bash
curl http://localhost:8000/health
```

## Project Structure

```
.
├── agent.py                 # CLI entry point
├── telegram_bot.py          # Telegram bot
├── sse_server.py           # SSE streaming server
├── core/
│   ├── loop.py             # Agent reasoning loop
│   ├── session.py          # MCP session management
│   ├── strategy.py         # Planning strategy
│   └── context.py          # Agent context & state
├── modules/
│   ├── perception.py       # Intent extraction
│   ├── decision.py         # Planning logic
│   ├── action.py           # Tool execution
│   ├── memory.py           # FAISS memory
│   ├── tools.py            # Tool utilities
│   └── model_manager.py    # LLM interface
├── mcp_server_1.py         # Math tools
├── mcp_server_2.py         # Document tools
├── mcp_server_3.py         # Web search tools
├── config/
│   ├── profiles.yaml       # Agent configuration
│   └── models.json         # LLM configuration
└── models.py               # Pydantic models
```

## Documentation

- [README_TELEGRAM.md](README_TELEGRAM.md) - Telegram integration guide
- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture details

## Troubleshooting

### Quick Diagnostic

Run the diagnostic script to check your setup:

```bash
./diagnostic.sh
```

This will check:
- .env file and API keys
- Ollama status and models
- Python packages
- Config files
- Current directory

### Common Issues

**Environment variables not loading:**
```bash
# Make sure .env exists in project root
ls -la .env

# If not, create it
cp .env.example .env
nano .env  # Add your API keys
```

**MCP servers not initializing:**
```bash
# Check paths in config/profiles.yaml
cat config/profiles.yaml | grep cwd

# Update to absolute paths if needed
```

**Telegram bot not responding:**
```bash
# Check SSE server is running
curl http://localhost:8000/health

# Start if not running
uv run cortex-sse
```

**Ollama connection errors:**
```bash
# Start Ollama
ollama serve

# Pull required models
ollama pull nomic-embed-text
ollama pull phi4
ollama pull gemma3:12b
```

For detailed troubleshooting, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

## Development

### Adding New Tools

1. Add tool to MCP server:
```python
@mcp.tool()
def my_tool(input: MyInput) -> MyOutput:
    """Tool description"""
    return MyOutput(result=...)
```

2. Add Pydantic models to `models.py`:
```python
class MyInput(BaseModel):
    param: str

class MyOutput(BaseModel):
    result: str
```

3. Tool is automatically discovered by MultiMCP

### Adding New MCP Server

1. Create `mcp_server_N.py`
2. Add to `config/profiles.yaml`:
```yaml
mcp_servers:
  - id: my_server
    script: mcp_server_N.py
    cwd: /path/to/project
```

3. Restart SSE server

## License

MIT

## Contributing

Contributions welcome! Please open an issue or PR.
