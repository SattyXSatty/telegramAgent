# Cortex-R Flow Diagrams

## 1. Complete System Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACES                            │
├────────────────────────────┬────────────────────────────────────────┤
│         CLI Mode           │          Telegram Mode                  │
│                            │                                         │
│  User types query          │  User sends message                     │
│         ↓                  │         ↓                               │
│  agent.py runs             │  telegram_bot.py receives               │
│         ↓                  │         ↓                               │
│  Creates AgentLoop         │  POST to sse_server.py                  │
│         ↓                  │         ↓                               │
│  Executes synchronously    │  Streams SSE events                     │
│         ↓                  │         ↓                               │
│  Prints final answer       │  Updates Telegram message               │
└────────────────────────────┴────────────────────────────────────────┘
                                        │
                                        ▼
                        ┌───────────────────────────┐
                        │    SSE Server (FastAPI)   │
                        │  - Initializes MCP        │
                        │  - Streams events         │
                        │  - Manages lifecycle      │
                        └───────────┬───────────────┘
                                    │
                                    ▼
                        ┌───────────────────────────┐
                        │      Agent Loop           │
                        │  ┌─────────────────────┐  │
                        │  │ 1. Perception       │  │
                        │  │ 2. Memory Retrieval │  │
                        │  │ 3. Planning         │  │
                        │  │ 4. Tool Execution   │  │
                        │  │ 5. Memory Storage   │  │
                        │  └─────────────────────┘  │
                        └───────────┬───────────────┘
                                    │
                                    ▼
                        ┌───────────────────────────┐
                        │   MultiMCP Dispatcher     │
                        │  - Tool discovery         │
                        │  - Tool routing           │
                        └───────────┬───────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
            ┌───────────┐   ┌───────────┐   ┌───────────┐
            │  MCP 1    │   │  MCP 2    │   │  MCP 3    │
            │  Math     │   │  Docs     │   │  Web      │
            │  (stdio)  │   │  (stdio)  │   │  (stdio)  │
            └───────────┘   └───────────┘   └───────────┘
```

## 2. Telegram Message Flow (Detailed)

```
┌──────────────┐
│ Telegram     │
│ User sends:  │
│ "What is     │
│  5 + 3?"     │
└──────┬───────┘
       │
       ▼
┌──────────────────────────────────────────────────────────┐
│ telegram_bot.py                                          │
│                                                          │
│ 1. Receive message                                       │
│ 2. Send "🤔 Processing..." to user                       │
│ 3. POST to http://localhost:8000/query                   │
│    Body: {"query": "What is 5 + 3?", "chat_id": "123"}  │
└──────┬───────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────────────────┐
│ sse_server.py                                            │
│                                                          │
│ 1. Receive POST request                                  │
│ 2. Create AgentLoop instance                             │
│ 3. Start streaming events:                               │
│                                                          │
│    Event 1: {"type": "step", "step": 1, ...}            │
│         ↓                                                │
│    Event 2: {"type": "perception", "intent": "add"}     │
│         ↓                                                │
│    Event 3: {"type": "tool_call", "tool": "add"}        │
│         ↓                                                │
│    Event 4: {"type": "tool_result", "result": "8"}      │
│         ↓                                                │
│    Event 5: {"type": "final_answer", "answer": "8"}     │
│         ↓                                                │
│    Event 6: [DONE]                                       │
└──────┬───────────────────────────────────────────────────┘
       │
       │ (Each event sent as SSE)
       │
       ▼
┌──────────────────────────────────────────────────────────┐
│ telegram_bot.py (receiving events)                       │
│                                                          │
│ Event 1 → Update message: "🔄 Step 1: perception"        │
│ Event 2 → Update message: "🧠 Intent: add two numbers"   │
│ Event 3 → Update message: "⚙️ Using tool: add"           │
│ Event 4 → Update message: "✅ Tool result: 8"            │
│ Event 5 → Delete thinking message                        │
│           Send new message: "💡 8"                        │
└──────┬───────────────────────────────────────────────────┘
       │
       ▼
┌──────────────┐
│ Telegram     │
│ User sees:   │
│ "💡 8"       │
└──────────────┘
```

## 3. Agent Loop Execution (Step by Step)

```
┌─────────────────────────────────────────────────────────────┐
│ Step 1: PERCEPTION                                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Input: "What is 5 + 3?"                                     │
│    ↓                                                        │
│ LLM (Gemini) analyzes query                                 │
│    ↓                                                        │
│ Output: {                                                   │
│   "intent": "add two numbers",                             │
│   "entities": ["5", "3"],                                  │
│   "tool_hint": "add"                                       │
│ }                                                           │
│    ↓                                                        │
│ Stream: {"type": "perception", ...}                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 2: MEMORY RETRIEVAL                                    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Query FAISS index with: "What is 5 + 3?"                    │
│    ↓                                                        │
│ Embedding via Ollama (nomic-embed-text)                     │
│    ↓                                                        │
│ Search top-k=3 similar memories                             │
│    ↓                                                        │
│ Retrieved: [previous tool calls, facts, etc.]              │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 3: PLANNING                                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Input:                                                      │
│   - Perception: {intent, entities, tool_hint}              │
│   - Memory: [retrieved items]                              │
│   - Available tools: [add, subtract, multiply, ...]        │
│    ↓                                                        │
│ LLM (Gemini) decides next action                            │
│    ↓                                                        │
│ Output: "FUNCTION_CALL: add|a=5|b=3"                       │
│    ↓                                                        │
│ Stream: {"type": "tool_call", "tool_name": "add", ...}    │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 4: TOOL EXECUTION                                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Parse: "FUNCTION_CALL: add|a=5|b=3"                        │
│    ↓                                                        │
│ Extract: tool_name="add", args={"a": 5, "b": 3}           │
│    ↓                                                        │
│ MultiMCP routes to mcp_server_1.py                         │
│    ↓                                                        │
│ Spawn subprocess: python mcp_server_1.py                    │
│    ↓                                                        │
│ Call tool via stdio: add(a=5, b=3)                         │
│    ↓                                                        │
│ Tool executes: return 5 + 3 = 8                            │
│    ↓                                                        │
│ Result: {"result": 8}                                      │
│    ↓                                                        │
│ Stream: {"type": "tool_result", "result": "8"}            │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 5: MEMORY STORAGE                                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Create MemoryItem:                                          │
│   text: "add(a=5, b=3) → 8"                                │
│   type: "tool_output"                                      │
│   tool_name: "add"                                         │
│   session_id: "session-123"                                │
│    ↓                                                        │
│ Generate embedding via Ollama                               │
│    ↓                                                        │
│ Add to FAISS index                                          │
│    ↓                                                        │
│ Available for future queries                                │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 6: FINAL ANSWER CHECK                                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Query LLM: "Does result '8' answer 'What is 5 + 3?'"      │
│    ↓                                                        │
│ LLM responds: "FINAL_ANSWER: 8"                            │
│    ↓                                                        │
│ Extract answer: "8"                                         │
│    ↓                                                        │
│ Stream: {"type": "final_answer", "answer": "8"}           │
│    ↓                                                        │
│ Stream: [DONE]                                              │
└─────────────────────────────────────────────────────────────┘
```

## 4. MCP Server Communication (stdio)

```
┌─────────────────────────────────────────────────────────────┐
│ MultiMCP.call_tool("add", {"a": 5, "b": 3})                │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 1. Create StdioServerParameters                             │
│    command: "python"                                        │
│    args: ["mcp_server_1.py"]                                │
│    cwd: "/path/to/project"                                  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Spawn subprocess                                         │
│    $ python mcp_server_1.py                                 │
│                                                             │
│    Process starts, listens on stdin/stdout                  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. Create ClientSession                                     │
│    - Connect to subprocess stdin/stdout                     │
│    - Initialize MCP protocol                                │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. Call tool                                                │
│    session.call_tool("add", {"a": 5, "b": 3})             │
│                                                             │
│    Sends JSON-RPC message:                                  │
│    {                                                        │
│      "jsonrpc": "2.0",                                     │
│      "method": "tools/call",                               │
│      "params": {                                           │
│        "name": "add",                                      │
│        "arguments": {"a": 5, "b": 3}                       │
│      }                                                      │
│    }                                                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. MCP Server processes                                     │
│    @mcp.tool()                                              │
│    def add(input: AddInput) -> AddOutput:                   │
│        return AddOutput(result=input.a + input.b)          │
│                                                             │
│    Executes: 5 + 3 = 8                                      │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 6. Return result                                            │
│    {                                                        │
│      "jsonrpc": "2.0",                                     │
│      "result": {                                           │
│        "content": [                                        │
│          {"type": "text", "text": '{"result": 8}'}        │
│        ]                                                    │
│      }                                                      │
│    }                                                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 7. Close session and subprocess                             │
│    - Session closed                                         │
│    - Subprocess terminated                                  │
│    - Resources cleaned up                                   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 8. Return to Agent Loop                                     │
│    result = {"result": 8}                                   │
└─────────────────────────────────────────────────────────────┘
```

## 5. SSE Event Stream Format

```
HTTP/1.1 200 OK
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive

data: {"type": "step", "step": 1, "stage": "perception"}

data: {"type": "perception", "intent": "add two numbers", "tool_hint": "add"}

data: {"type": "step", "step": 1, "stage": "planning"}

data: {"type": "tool_call", "tool_name": "add", "arguments": "{'a': 5, 'b': 3}"}

data: {"type": "tool_result", "result": "8"}

data: {"type": "final_answer", "answer": "8"}

data: [DONE]
```

## 6. Error Handling Flow

```
┌─────────────────────────────────────────────────────────────┐
│ Error occurs at any stage                                   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Catch exception                                             │
│   - Tool execution failed                                   │
│   - LLM timeout                                             │
│   - MCP server error                                        │
│   - Network error                                           │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Log error details                                           │
│   print(f"[error] {error_message}")                         │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Stream error event                                          │
│   {"type": "error", "message": "Tool execution failed"}     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ Telegram bot receives error                                 │
│   Updates message: "❌ Error: Tool execution failed"        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ User sees error message                                     │
│   Can retry with different query                            │
└─────────────────────────────────────────────────────────────┘
```

## 7. Startup Sequence

```
┌─────────────────────────────────────────────────────────────┐
│ 1. Start Ollama                                             │
│    $ ollama serve                                           │
│    ✓ Listening on :11434                                    │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Start SSE Server                                         │
│    $ python sse_server.py                                   │
│                                                             │
│    a. Load config/profiles.yaml                             │
│    b. Initialize MultiMCP                                   │
│    c. Discover tools from all MCP servers                   │
│    d. Start FastAPI server on :8000                         │
│    ✓ SSE Server ready                                       │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. Start Telegram Bot                                       │
│    $ python telegram_bot.py                                 │
│                                                             │
│    a. Load TELEGRAM_BOT_TOKEN from .env                     │
│    b. Initialize Telegram Application                       │
│    c. Register command handlers                             │
│    d. Start polling                                         │
│    ✓ Telegram Bot ready                                     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. System Ready                                             │
│    ✓ All services running                                   │
│    ✓ Ready to receive queries                               │
└─────────────────────────────────────────────────────────────┘
```

## 8. Scaling Architecture (Future)

```
┌─────────────────────────────────────────────────────────────┐
│                      Load Balancer                          │
│                    (Nginx / HAProxy)                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌───────────────┐   ┌───────────────┐   ┌───────────────┐
│ SSE Server 1  │   │ SSE Server 2  │   │ SSE Server 3  │
└───────┬───────┘   └───────┬───────┘   └───────┬───────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            ↓
                    ┌───────────────┐
                    │  Redis Cache  │
                    │  (Shared Mem) │
                    └───────────────┘
                            ↓
                    ┌───────────────┐
                    │  PostgreSQL   │
                    │  (Persistent) │
                    └───────────────┘
```

This architecture allows horizontal scaling while maintaining shared state.
