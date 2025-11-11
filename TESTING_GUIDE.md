# Testing Guide - Start Here!

Step-by-step guide to test your Cortex-R Telegram integration.

## Pre-Flight Check (2 minutes)

### 1. Run the Diagnostic Script

```bash
./diagnostic.sh
```

This will tell you exactly what's missing. Fix any issues it reports before continuing.

### 2. Verify Your .env File

```bash
# Check it exists
cat .env

# Should show:
# GEMINI_API_KEY=your_actual_key
# TELEGRAM_BOT_TOKEN=your_actual_token
```

If you see `your_gemini_api_key_here` or similar placeholders, you need to replace them with real values!

## Step 1: Test Ollama (1 minute)

```bash
# Terminal 1: Start Ollama
ollama serve
```

Keep this terminal open. In a new terminal:

```bash
# Test Ollama is working
curl http://localhost:11434/api/tags

# Should return JSON with models list
```

If you get "connection refused", Ollama isn't running. Go back to Terminal 1.

## Step 2: Test SSE Server (2 minutes)

```bash
# Terminal 2: Start SSE Server
uv run cortex-sse

# Or if you don't have UV:
python sse_server.py
```

**Expected output:**
```
[HH:MM:SS] [startup] Initializing MCP servers...
in MultiMCP initialize
→ Scanning tools from: mcp_server_1.py in ...
Connection established, creating session...
[agent] Session created, initializing...
[agent] MCP session initialized
→ Tools received: ['add', 'subtract', 'multiply', ...]
...
[startup] MCP servers initialized successfully
[startup] Starting SSE server on http://localhost:8000
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**If you see errors:**
- "GEMINI_API_KEY not found" → Check your .env file
- "Connection refused" (Ollama) → Start Ollama first
- "File not found" → Make sure you're in the project root

### Test the Health Endpoint

In a new terminal:

```bash
# Test health check
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","mcp_initialized":true}
```

✅ If you see this, SSE server is working!

## Step 3: Test with a Simple Query (1 minute)

```bash
# Test a simple math query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 5 + 3?", "chat_id": "test"}'
```

**Expected output (streaming):**
```
data: {"type": "step", "step": 1, "stage": "perception"}

data: {"type": "perception", "intent": "add two numbers", "tool_hint": "add"}

data: {"type": "step", "step": 1, "stage": "planning"}

data: {"type": "tool_call", "tool_name": "add", "arguments": "{'a': 5, 'b': 3}"}

data: {"type": "tool_result", "result": "8"}

data: {"type": "final_answer", "answer": "8"}

data: [DONE]
```

✅ If you see this, the agent is working!

**If you see errors:**
- Check the SSE server terminal for error messages
- Make sure Ollama is running
- Verify your GEMINI_API_KEY is correct

## Step 4: Test Telegram Bot (2 minutes)

### Start the Bot

```bash
# Terminal 3: Start Telegram Bot
uv run cortex-telegram

# Or if you don't have UV:
python telegram_bot.py
```

**Expected output:**
```
🤖 Telegram bot starting...
```

**If you see errors:**
- "TELEGRAM_BOT_TOKEN not found" → Check your .env file
- "Invalid token" → Get a new token from @BotFather

### Test in Telegram

1. **Open Telegram** on your phone or desktop

2. **Search for your bot** (the username you created with @BotFather)

3. **Send `/start`**
   
   Expected response:
   ```
   🧠 Cortex-R Agent Ready!
   
   Send me any question and I'll use my tools to find the answer.
   
   Examples:
   - What's 25 + 17?
   - Find ASCII values of INDIA and sum their exponentials
   - Search for information about AI
   - What is the relationship between Cricket and Sachin?
   ```

4. **Send a test query:** `What is 5 + 3?`
   
   You should see:
   - 🤔 Processing your query...
   - 🔄 Step 1: perception
   - 🧠 Intent: add two numbers
   - ⚙️ Using tool: add
   - ✅ Tool result: 8
   - 💡 8

✅ If you see this, everything is working!

## Step 5: Test Different Query Types (5 minutes)

Try these queries in Telegram:

### Math Queries
```
What is 144 divided by 12?
Calculate the square root of 256
What's 5 factorial?
```

### String Processing
```
Find ASCII values of INDIA
Convert HELLO to ASCII
```

### Web Search (if mcp_server_3 is working)
```
Search for information about Python programming
```

## Troubleshooting During Testing

### SSE Server Won't Start

**Error: "GEMINI_API_KEY not found"**
```bash
# Check .env file
cat .env | grep GEMINI_API_KEY

# Should show your actual key, not a placeholder
# If it's a placeholder, edit .env:
nano .env
# Replace with your real API key from https://makersuite.google.com/app/apikey
```

**Error: "Address already in use"**
```bash
# Find and kill the process using port 8000
lsof -i :8000
kill -9 <PID>

# Then start again
uv run cortex-sse
```

**Error: "Connection refused" (Ollama)**
```bash
# Make sure Ollama is running
# Terminal 1:
ollama serve

# Then restart SSE server
```

### Telegram Bot Won't Start

**Error: "TELEGRAM_BOT_TOKEN not found"**
```bash
# Check .env file
cat .env | grep TELEGRAM_BOT_TOKEN

# If missing or placeholder, add your real token:
nano .env
# Add: TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
```

**Error: "Invalid token"**
```bash
# Get a new token from @BotFather:
# 1. Open Telegram
# 2. Search for @BotFather
# 3. Send: /newbot
# 4. Follow instructions
# 5. Copy the token
# 6. Update .env with the new token
```

### Bot Not Responding in Telegram

**Check SSE server is running:**
```bash
curl http://localhost:8000/health
```

If it returns an error, the SSE server isn't running. Start it first.

**Check bot logs:**
Look at the terminal where you started the bot for error messages.

### Queries Timing Out

**Increase timeout:**
Edit `telegram_bot.py` and change:
```python
async with httpx.AsyncClient(timeout=120.0) as client:
```
to:
```python
async with httpx.AsyncClient(timeout=300.0) as client:  # 5 minutes
```

## Quick Test Script

Save this as `quick_test.sh`:

```bash
#!/bin/bash

echo "🧪 Quick Test Script"
echo ""

# Test 1: Ollama
echo "1. Testing Ollama..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama is running"
else
    echo "❌ Ollama is not running - start with: ollama serve"
    exit 1
fi

# Test 2: SSE Server
echo ""
echo "2. Testing SSE Server..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ SSE Server is running"
    curl -s http://localhost:8000/health | python -m json.tool
else
    echo "❌ SSE Server is not running - start with: uv run cortex-sse"
    exit 1
fi

# Test 3: Simple Query
echo ""
echo "3. Testing simple query..."
echo "Query: What is 5 + 3?"
echo ""

response=$(curl -s -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 5 + 3?", "chat_id": "test"}')

if echo "$response" | grep -q "final_answer"; then
    echo "✅ Query successful!"
    echo "$response" | grep "final_answer"
else
    echo "❌ Query failed"
    echo "Response: $response"
    exit 1
fi

echo ""
echo "✅ All tests passed!"
echo ""
echo "Now test in Telegram:"
echo "1. Open Telegram"
echo "2. Search for your bot"
echo "3. Send: /start"
echo "4. Send: What is 5 + 3?"
```

Make it executable and run:
```bash
chmod +x quick_test.sh
./quick_test.sh
```

## Success Checklist

- [ ] Diagnostic script passes all checks
- [ ] Ollama is running and models are loaded
- [ ] SSE server starts without errors
- [ ] Health check returns `{"status":"healthy","mcp_initialized":true}`
- [ ] curl test query returns correct answer
- [ ] Telegram bot starts without errors
- [ ] Bot responds to `/start` command
- [ ] Bot correctly answers "What is 5 + 3?"
- [ ] Bot shows progress updates during processing

## Next Steps

Once all tests pass:

1. **Try more complex queries** - Test different tools and capabilities
2. **Monitor performance** - Check response times and resource usage
3. **Review logs** - Look for any warnings or errors
4. **Test error handling** - Try invalid queries to see how it handles them
5. **Deploy to production** - See [DEPLOYMENT.md](DEPLOYMENT.md)

## Getting Help

If you're stuck:

1. Run `./diagnostic.sh` to identify issues
2. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for solutions
3. Review the terminal output for error messages
4. Make sure you're running from the project root directory

## Common First-Time Issues

### "Everything looks good but bot doesn't respond"

**Check all three services are running:**
```bash
# Terminal 1: Ollama
ollama serve

# Terminal 2: SSE Server
uv run cortex-sse

# Terminal 3: Telegram Bot
uv run cortex-telegram
```

### "Bot responds but answers are wrong"

This is usually a prompt engineering issue, not a setup issue. The system is working correctly.

### "Slow responses"

First time queries are slower because:
- Ollama loads models into memory
- FAISS index is being built
- Gemini API has some latency

Subsequent queries should be faster.

## Automated Testing

For automated testing, use:

```bash
# Run integration tests
uv run cortex-test

# Or
python test_integration.py
```

This will test all components automatically.

---

**Ready to start?** Run `./diagnostic.sh` first, then follow the steps above!
