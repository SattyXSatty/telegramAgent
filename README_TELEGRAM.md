# Telegram Integration with SSE Server

This integration allows the Cortex-R agent to receive queries from Telegram and stream responses back in real-time using Server-Sent Events (SSE).

## Architecture

```
Telegram User → Telegram Bot → SSE Server → Agent Loop → MCP Servers (stdio)
                                    ↓
                              Stream Events Back
```

### Components

1. **telegram_bot.py** - Telegram bot that receives user messages and forwards to SSE server
2. **sse_server.py** - FastAPI server that runs the agent loop and streams events via SSE
3. **MCP Servers** - Existing stdio-based MCP servers (math, documents, websearch)

### Event Flow

1. User sends message to Telegram bot
2. Bot sends POST request to SSE server `/query` endpoint
3. SSE server creates AgentLoop instance
4. Agent executes reasoning loop, streaming events:
   - `step` - Current step and stage
   - `perception` - Intent and tool hints
   - `tool_call` - Tool being executed
   - `tool_result` - Tool execution result
   - `final_answer` - Final response
   - `error` - Any errors
5. Bot receives SSE events and updates Telegram message in real-time
6. Final answer is sent to user

## Setup

### 1. Install Dependencies

```bash
pip install -e .
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and fill in:

```bash
cp .env.example .env
```

Edit `.env`:
```
GEMINI_API_KEY=your_gemini_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

To get a Telegram bot token:
1. Open Telegram and search for @BotFather
2. Send `/newbot` command
3. Follow instructions to create your bot
4. Copy the token provided

### 3. Start Ollama (if using local embeddings)

```bash
ollama serve
ollama pull nomic-embed-text
ollama pull phi4
ollama pull gemma3:12b
```

### 4. Start SSE Server

```bash
python sse_server.py
```

The server will:
- Initialize all MCP servers on startup
- Listen on `http://localhost:8000`
- Keep MCP connections ready for queries

### 5. Start Telegram Bot

In a new terminal:

```bash
python telegram_bot.py
```

## Usage

1. Open Telegram and find your bot
2. Send `/start` to see welcome message
3. Ask any question:
   - "What's 25 + 17?"
   - "Find ASCII values of INDIA and sum their exponentials"
   - "What is the relationship between Cricket and Sachin Tendulkar?"
   - "Search for information about AI"

The bot will show real-time updates as the agent:
- Analyzes your query
- Selects appropriate tools
- Executes tools
- Returns final answer

## API Endpoints

### POST /query
Stream agent execution events

**Request:**
```json
{
  "query": "What's 5 + 3?",
  "chat_id": "123456789"
}
```

**Response:** SSE stream with events:
```
data: {"type": "step", "step": 1, "stage": "perception"}

data: {"type": "perception", "intent": "add two numbers", "tool_hint": "add"}

data: {"type": "tool_call", "tool_name": "add", "arguments": "{'a': 5, 'b': 3}"}

data: {"type": "tool_result", "result": "8"}

data: {"type": "final_answer", "answer": "8"}

data: [DONE]
```

### GET /health
Health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "mcp_initialized": true
}
```

## Event Types

- **step** - Agent moved to new step/stage
- **perception** - Intent and tool hints extracted
- **tool_call** - Tool being called with arguments
- **tool_result** - Result from tool execution
- **final_answer** - Final response to user
- **error** - Error occurred during processing

## Troubleshooting

### Bot not responding
- Check SSE server is running: `curl http://localhost:8000/health`
- Verify TELEGRAM_BOT_TOKEN in .env
- Check bot logs for errors

### MCP servers not initializing
- Verify paths in `config/profiles.yaml` are correct
- Check MCP server scripts are executable
- Review SSE server startup logs

### Timeout errors
- Increase timeout in telegram_bot.py (default 120s)
- Check if Ollama is running for embeddings
- Verify Gemini API key is valid

### Tool execution fails
- Check MCP server logs
- Verify tool arguments format
- Review agent.py for tool input expectations

## Development

### Testing SSE Server Directly

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 5 + 3?", "chat_id": "test"}'
```

### Adding New Event Types

1. Add event emission in `sse_server.py`:
```python
yield f"data: {json.dumps({'type': 'custom_event', 'data': 'value'})}\n\n"
```

2. Handle in `telegram_bot.py`:
```python
elif event_type == "custom_event":
    # Handle custom event
    pass
```

## Notes

- SSE server maintains MCP connections throughout its lifetime
- Each query creates a new AgentLoop instance
- Memory is session-scoped (per query)
- Max 3 reasoning steps per query (configurable in profiles.yaml)
