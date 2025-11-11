# Cortex-R Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interfaces                          │
├─────────────────────┬───────────────────────────────────────────┤
│   CLI (agent.py)    │    Telegram Bot (telegram_bot.py)         │
│   - Direct input    │    - Receives messages                     │
│   - Synchronous     │    - Streams updates                       │
└──────────┬──────────┴──────────────┬──────────────────────────────┘
           │                         │
           │                         ▼
           │              ┌─────────────────────┐
           │              │   SSE Server        │
           │              │   (sse_server.py)   │
           │              │   - FastAPI         │
           │              │   - Event streaming │
           │              └──────────┬──────────┘
           │                         │
           ▼                         ▼
    ┌──────────────────────────────────────────┐
    │         Agent Loop (core/loop.py)        │
    │  ┌────────────────────────────────────┐  │
    │  │  1. Perception (extract intent)    │  │
    │  │  2. Memory Retrieval (FAISS)       │  │
    │  │  3. Planning (LLM decision)        │  │
    │  │  4. Action (tool execution)        │  │
    │  │  5. Memory Storage                 │  │
    │  └────────────────────────────────────┘  │
    └──────────────────┬───────────────────────┘
                       │
                       ▼
         ┌─────────────────────────────┐
         │   MultiMCP (core/session.py)│
         │   - Tool discovery           │
         │   - Tool routing             │
         │   - Session management       │
         └──────────┬──────────────────┘
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
    ┌───────┐  ┌───────┐  ┌───────┐
    │ MCP 1 │  │ MCP 2 │  │ MCP 3 │
    │ Math  │  │ Docs  │  │ Web   │
    │stdio  │  │stdio  │  │stdio  │
    └───────┘  └───────┘  └───────┘
```

## Component Details

### 1. User Interfaces

#### CLI Mode (agent.py)
- Direct command-line interaction
- Synchronous execution
- Single query per run
- Prints final answer to console

#### Telegram Mode (telegram_bot.py)
- Asynchronous message handling
- Real-time status updates
- Persistent bot connection
- Streams events via SSE

### 2. SSE Server (sse_server.py)

**Purpose:** Bridge between Telegram and Agent Loop with streaming

**Features:**
- FastAPI-based HTTP server
- Server-Sent Events (SSE) for streaming
- Initializes MCP servers on startup
- Maintains persistent MCP connections
- Streams agent execution events

**Endpoints:**
- `POST /query` - Execute agent query with SSE streaming
- `GET /health` - Health check and MCP status

**Event Types:**
- `step` - Current reasoning step
- `perception` - Intent and tool hints
- `tool_call` - Tool being executed
- `tool_result` - Tool execution result
- `final_answer` - Final response
- `error` - Error messages

### 3. Agent Loop (core/loop.py)

**Purpose:** Main reasoning engine

**Process:**
1. **Perception** - Extract intent, entities, tool hints from query
2. **Memory Retrieval** - Semantic search in FAISS for relevant context
3. **Planning** - LLM decides next action (FUNCTION_CALL or FINAL_ANSWER)
4. **Action** - Execute tool via MCP
5. **Memory Storage** - Store results for future retrieval

**Configuration:**
- Max steps: 3 (configurable in profiles.yaml)
- Strategy: conservative, retry_once, explore_all
- Memory: FAISS-based semantic search

### 4. MultiMCP (core/session.py)

**Purpose:** Manage multiple MCP servers

**Features:**
- Discovers tools from all MCP servers
- Routes tool calls to correct server
- Stateless per-call connections (stdio)
- Tool-to-server mapping

**MCP Servers:**
1. **mcp_server_1.py** - Math operations
   - add, subtract, multiply, divide
   - sqrt, power, factorial
   - trigonometric functions
   - Python sandbox execution

2. **mcp_server_2.py** - Document processing
   - PDF extraction (pymupdf4llm)
   - Web page extraction (trafilatura)
   - Image captioning (Ollama vision)
   - FAISS document search
   - Semantic chunking

3. **mcp_server_3.py** - Web search
   - DuckDuckGo search
   - Web content fetching
   - Rate limiting

### 5. Supporting Modules

#### Perception (modules/perception.py)
- Extracts structured info from user input
- Returns: intent, entities, tool_hint
- Uses LLM for understanding

#### Decision (modules/decision.py)
- Generates next step plan
- Returns: FUNCTION_CALL or FINAL_ANSWER
- Context-aware reasoning

#### Memory (modules/memory.py)
- FAISS-based semantic memory
- Embedding via Ollama (nomic-embed-text)
- Session-scoped storage
- Type filtering (tool_output, fact, query)

#### Model Manager (modules/model_manager.py)
- Unified LLM interface
- Supports: Gemini, Ollama
- Configurable via models.json

## Data Flow

### CLI Mode
```
User Input → Agent Loop → MultiMCP → MCP Servers → Tools
                ↓
         Memory (FAISS)
                ↓
         Final Answer → Console
```

### Telegram Mode
```
Telegram Message → Bot → SSE Server → Agent Loop → MultiMCP → MCP Servers
                                          ↓
                                    Memory (FAISS)
                                          ↓
                                    Stream Events
                                          ↓
                                    SSE Server → Bot → Telegram
```

## Configuration Files

### config/profiles.yaml
- Agent identity and behavior
- Strategy settings
- Memory configuration
- MCP server definitions

### config/models.json
- LLM model configurations
- API endpoints
- Model selection

### .env
- API keys (Gemini, Telegram)
- Service URLs

## Key Design Decisions

### 1. Stdio Transport for MCP
- Each tool call creates new subprocess
- Clean isolation between calls
- No persistent connections to manage
- Simple debugging

### 2. SSE for Streaming
- Standard HTTP-based streaming
- No WebSocket complexity
- Easy to debug with curl
- Browser-compatible

### 3. Stateless Agent Loop
- New instance per query
- Session-scoped memory
- No state leakage between queries
- Easy to scale

### 4. FAISS for Memory
- Fast semantic search
- Local embeddings (Ollama)
- No external dependencies
- Privacy-preserving

### 5. LLM Function Calling
- Structured tool selection
- Parse-friendly format
- Retry logic built-in
- Clear error handling

## Scaling Considerations

### Current Limitations
- Single SSE server instance
- Stdio subprocess overhead
- Sequential tool execution
- In-memory FAISS index

### Future Improvements
- Multiple SSE server instances
- Persistent MCP connections
- Parallel tool execution
- Distributed FAISS index
- Redis for shared memory
- Queue-based job processing

## Security

### Current Measures
- Sandboxed Python execution
- Allowed shell commands whitelist
- SQL SELECT-only queries
- Rate limiting on web requests

### Recommendations
- Add authentication to SSE server
- Implement user quotas
- Validate all tool inputs
- Audit tool execution logs
- Encrypt sensitive data in memory
