# How to Test - Complete Guide

## TL;DR - Fastest Path to Testing

```bash
# 1. Check setup
./diagnostic.sh

# 2. Fix any issues it reports

# 3. Start services (3 terminals)
ollama serve                 # Terminal 1
uv run cortex-sse           # Terminal 2  
uv run cortex-telegram      # Terminal 3

# 4. Test in Telegram
# - Open Telegram
# - Search for your bot
# - Send: /start
# - Send: What is 5 + 3?
```

---

## Detailed Testing Steps

### Before You Start

Make sure you have:
- [ ] Python 3.11+ installed
- [ ] UV installed (or use pip)
- [ ] Ollama installed
- [ ] .env file with API keys
- [ ] Telegram bot token from @BotFather

### Step 1: Verify Setup

```bash
# Run diagnostic
./diagnostic.sh
```

**What it checks:**
- ✅ .env file exists and has API keys
- ✅ Ollama is running
- ✅ Python packages installed
- ✅ Config files present
- ✅ MCP servers exist
- ✅ Running from correct directory

**Fix issues before continuing!**

### Step 2: Install Dependencies (if needed)

```bash
# With UV (recommended)
uv pip install -e .

# Or with pip
pip install -e .
```

### Step 3: Start Ollama

```bash
# Terminal 1
ollama serve
```

**Expected output:**
```
Ollama is running
```

**Verify it's working:**
```bash
# In another terminal
curl http://localhost:11434/api/tags
```

Should return JSON with models list.

**Pull required models (if not already done):**
```bash
ollama pull nomic-embed-text
ollama pull phi4
ollama pull gemma3:12b
```

### Step 4: Start SSE Server

```bash
# Terminal 2
uv run cortex-sse
```

**Expected output:**
```
[HH:MM:SS] [startup] Initializing MCP servers...
in MultiMCP initialize
→ Scanning tools from: mcp_server_1.py
Connection established, creating session...
[agent] Session created, initializing...
[agent] MCP session initialized
→ Tools received: ['add', 'subtract', 'multiply', ...]
→ Scanning tools from: mcp_server_2.py
...
→ Scanning tools from: mcp_server_3.py
...
[startup] MCP servers initialized successfully
[startup] Starting SSE server on http://localhost:8000
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**If you see errors:**

| Error | Solution |
|-------|----------|
| "GEMINI_API_KEY not found" | Add to .env file |
| "Connection refused" (Ollama) | Start Ollama first |
| "File not found" | Run from project root |
| "Address already in use" | Kill process on port 8000 |

**Verify it's working:**
```bash
# In another terminal
curl http://localhost:8000/health
```

Should return:
```json
{"status":"healthy","mcp_initialized":true}
```

### Step 5: Test with curl

```bash
# Run the quick test
./quick_test.sh
```

**Or manually:**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 5 + 3?", "chat_id": "test"}'
```

**Expected output:**
```
data: {"type": "step", "step": 1, "stage": "perception"}

data: {"type": "perception", "intent": "add two numbers", "tool_hint": "add"}

data: {"type": "tool_call", "tool_name": "add", "arguments": "{'a': 5, 'b': 3}"}

data: {"type": "tool_result", "result": "8"}

data: {"type": "final_answer", "answer": "8"}

data: [DONE]
```

✅ If you see this, the agent is working correctly!

### Step 6: Start Telegram Bot

```bash
# Terminal 3
uv run cortex-telegram
```

**Expected output:**
```
🤖 Telegram bot starting...
```

**If you see errors:**

| Error | Solution |
|-------|----------|
| "TELEGRAM_BOT_TOKEN not found" | Add to .env file |
| "Invalid token" | Get new token from @BotFather |
| Connection error | Check SSE server is running |

### Step 7: Test in Telegram

#### 7.1 Find Your Bot

1. Open Telegram (phone or desktop)
2. Click search
3. Type your bot username (from @BotFather)
4. Click on your bot

#### 7.2 Start Conversation

Send: `/start`

**Expected response:**
```
🧠 Cortex-R Agent Ready!

Send me any question and I'll use my tools to find the answer.

Examples:
- What's 25 + 17?
- Find ASCII values of INDIA and sum their exponentials
- Search for information about AI
- What is the relationship between Cricket and Sachin?
```

#### 7.3 Test Simple Query

Send: `What is 5 + 3?`

**Expected flow:**
1. 🤔 Processing your query...
2. 🔄 Step 1: perception
3. 🧠 Intent: add two numbers
4. ⚙️ Using tool: add
5. ✅ Tool result: 8
6. 💡 8

✅ **Success!** Your bot is working!

### Step 8: Test Different Queries

#### Math Operations
```
What is 144 divided by 12?
Calculate the square root of 256
What's 5 factorial?
What is 2 to the power of 10?
```

#### String Processing
```
Find ASCII values of INDIA
Convert HELLO to ASCII
```

#### Complex Math
```
Find ASCII values of INDIA and sum their exponentials
```

#### Web Search (if configured)
```
Search for information about Python programming
What is the relationship between Cricket and Sachin Tendulkar?
```

---

## Troubleshooting During Testing

### Issue: SSE Server Won't Start

**Check .env file:**
```bash
cat .env
```

Make sure it has real values, not placeholders:
```
GEMINI_API_KEY=AIzaSy...  # Real key
TELEGRAM_BOT_TOKEN=123456789:ABC...  # Real token
```

**Check Ollama:**
```bash
curl http://localhost:11434/api/tags
```

If this fails, Ollama isn't running.

**Check you're in project root:**
```bash
ls -la agent.py sse_server.py telegram_bot.py
```

All three should exist.

### Issue: Bot Not Responding

**Check SSE server:**
```bash
curl http://localhost:8000/health
```

If this fails, SSE server isn't running or crashed.

**Check bot is running:**
Look at Terminal 3 - should show "Telegram bot starting..."

**Check bot token:**
```bash
# Test token with Telegram API
curl "https://api.telegram.org/bot<YOUR_TOKEN>/getMe"
```

Should return bot info.

### Issue: Wrong Answers

This is usually not a setup issue. The system is working, but:
- Prompt engineering may need adjustment
- Tool selection logic may need tuning
- LLM may need different instructions

### Issue: Slow Responses

First query is always slower because:
- Ollama loads models into memory
- FAISS index is being built
- Gemini API has some latency

Subsequent queries should be faster (1-3 seconds).

---

## Testing Checklist

Use this to verify everything works:

- [ ] `./diagnostic.sh` passes all checks
- [ ] Ollama is running (`curl http://localhost:11434/api/tags`)
- [ ] SSE server starts without errors
- [ ] Health check returns healthy (`curl http://localhost:8000/health`)
- [ ] `./quick_test.sh` passes
- [ ] Telegram bot starts without errors
- [ ] Bot responds to `/start`
- [ ] Bot correctly answers "What is 5 + 3?"
- [ ] Bot shows progress updates
- [ ] Bot handles multiple queries
- [ ] Bot handles errors gracefully

---

## Automated Testing

For automated testing:

```bash
# Run integration tests
uv run cortex-test

# Or
python test_integration.py
```

This tests:
- Configuration files
- Module imports
- Ollama connection
- SSE server health
- End-to-end query

---

## Performance Testing

### Response Time Test

```bash
# Time a simple query
time curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 5 + 3?", "chat_id": "test"}' \
  > /dev/null
```

Expected: 1-3 seconds

### Concurrent Requests Test

```bash
# Send 5 concurrent requests
for i in {1..5}; do
  curl -X POST http://localhost:8000/query \
    -H "Content-Type: application/json" \
    -d "{\"query\": \"What is $i + 3?\", \"chat_id\": \"test$i\"}" \
    > /dev/null &
done
wait
```

All should complete successfully.

---

## Next Steps After Testing

Once everything works:

1. **Try more complex queries** - Test all capabilities
2. **Monitor logs** - Watch for errors or warnings
3. **Test error handling** - Try invalid queries
4. **Check resource usage** - Monitor CPU/RAM
5. **Deploy to production** - See [DEPLOYMENT.md](DEPLOYMENT.md)

---

## Quick Reference

### Essential Commands

```bash
# Check setup
./diagnostic.sh

# Quick test
./quick_test.sh

# Start services
ollama serve                 # Terminal 1
uv run cortex-sse           # Terminal 2
uv run cortex-telegram      # Terminal 3

# Or use convenience script
./start_all.sh              # Starts SSE + Bot

# Test health
curl http://localhost:8000/health

# Test query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 5 + 3?", "chat_id": "test"}'
```

### Useful Files

- [START_HERE.md](START_HERE.md) - Quick visual guide
- [TESTING_GUIDE.md](TESTING_GUIDE.md) - Detailed testing
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Solutions
- [QUICKSTART_TELEGRAM.md](QUICKSTART_TELEGRAM.md) - Setup guide

---

## Getting Help

If you're stuck:

1. Run `./diagnostic.sh`
2. Check terminal output for errors
3. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
4. Review logs in terminals
5. Make sure all services are running

---

**Ready to test?** Start with `./diagnostic.sh`! 🚀
