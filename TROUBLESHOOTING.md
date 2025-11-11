# Troubleshooting Guide

Common issues and solutions for Cortex-R.

## Environment Variable Issues

### Error: "TELEGRAM_BOT_TOKEN not found in environment"

**Cause:** The `.env` file is missing or doesn't contain the Telegram token.

**Solution:**
```bash
# 1. Check if .env exists
ls -la .env

# 2. If not, create it from example
cp .env.example .env

# 3. Edit and add your token
nano .env

# Add this line:
TELEGRAM_BOT_TOKEN=your_token_from_botfather

# 4. Verify it's there
grep TELEGRAM_BOT_TOKEN .env
```

### Error: "GEMINI_API_KEY not found in environment"

**Cause:** The `.env` file doesn't contain the Gemini API key.

**Solution:**
```bash
# 1. Get your API key from https://makersuite.google.com/app/apikey

# 2. Add to .env file
echo "GEMINI_API_KEY=your_api_key_here" >> .env

# 3. Verify
grep GEMINI_API_KEY .env
```

### Error: "Missing key inputs argument"

**Cause:** Environment variables aren't being loaded.

**Solution:**
```bash
# Make sure you're in the project root
pwd  # Should show your project directory

# Check .env exists
ls -la .env

# Run from project root
cd /path/to/cortex-r
uv run cortex-sse
```

## UV Issues

### Error: "uv: command not found"

**Cause:** UV is not installed or not in PATH.

**Solution:**
```bash
# Install UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH (add to ~/.bashrc or ~/.zshrc)
export PATH="$HOME/.cargo/bin:$PATH"

# Reload shell
source ~/.bashrc  # or source ~/.zshrc

# Verify
uv --version
```

### Error: "No module named 'fastapi'"

**Cause:** Dependencies not installed.

**Solution:**
```bash
# Install dependencies
uv pip install -e .

# Or force reinstall
uv pip install -e . --force-reinstall
```

## Ollama Issues

### Error: Connection refused to localhost:11434

**Cause:** Ollama is not running.

**Solution:**
```bash
# Start Ollama
ollama serve

# In another terminal, verify
curl http://localhost:11434/api/tags

# Should return JSON with models list
```

### Error: "Model not found"

**Cause:** Required models not pulled.

**Solution:**
```bash
# Pull required models
ollama pull nomic-embed-text
ollama pull phi4
ollama pull gemma3:12b

# Verify
ollama list
```

## MCP Server Issues

### Error: "MCP servers not initialized"

**Cause:** Paths in `config/profiles.yaml` are incorrect.

**Solution:**
```bash
# Check current paths
cat config/profiles.yaml | grep cwd

# Update to absolute paths
nano config/profiles.yaml

# Change:
# cwd: I:/TSAI/2025/EAG/Session 8/S8
# To:
# cwd: /absolute/path/to/your/project
```

### Error: "Tool 'add' not found"

**Cause:** MCP server failed to initialize.

**Solution:**
```bash
# Check MCP server files exist
ls -la mcp_server_*.py

# Test MCP server directly
python mcp_server_1.py

# Check for errors in output
```

## Telegram Bot Issues

### Error: "Invalid token"

**Cause:** Telegram token is incorrect or missing.

**Solution:**
```bash
# Get new token from @BotFather
# 1. Open Telegram
# 2. Search for @BotFather
# 3. Send /newbot
# 4. Follow instructions
# 5. Copy token

# Update .env
nano .env
# Set: TELEGRAM_BOT_TOKEN=your_new_token
```

### Error: "Bot not responding"

**Cause:** SSE server not running or not reachable.

**Solution:**
```bash
# Check SSE server is running
curl http://localhost:8000/health

# Should return: {"status": "healthy", "mcp_initialized": true}

# If not, start SSE server
uv run cortex-sse

# Then start bot
uv run cortex-telegram
```

## SSE Server Issues

### Error: "Address already in use"

**Cause:** Port 8000 is already in use (usually from a previous run).

**Solution:**

**Option 1: Use the helper script (easiest)**
```bash
./kill_port.sh 8000
```

**Option 2: Manual kill**
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process (replace PID with actual number)
kill -9 <PID>
```

**Option 3: Use a different port**
```bash
# Edit sse_server.py and change:
# uvicorn.run(app, host="0.0.0.0", port=8000)
# to:
# uvicorn.run(app, host="0.0.0.0", port=8001)
```

### Error: "Health check failed"

**Cause:** Server didn't start properly.

**Solution:**
```bash
# Check logs for errors
uv run cortex-sse

# Look for error messages in output

# Common issues:
# - Missing .env file
# - Ollama not running
# - MCP servers not found
```

## Import Errors

### Error: "No module named 'core'"

**Cause:** Project not installed in editable mode.

**Solution:**
```bash
# Install project
uv pip install -e .

# Verify installation
uv pip list | grep cortex
```

### Error: "No module named 'telegram'"

**Cause:** python-telegram-bot not installed.

**Solution:**
```bash
# Install missing package
uv pip install python-telegram-bot

# Or reinstall all
uv pip install -e .
```

## Performance Issues

### Bot is slow to respond

**Possible causes:**
1. Ollama models not loaded in memory
2. Network latency to Gemini API
3. Large documents in FAISS index

**Solutions:**
```bash
# 1. Preload Ollama models
ollama run nomic-embed-text "test"
ollama run phi4 "test"

# 2. Check Gemini API status
curl https://generativelanguage.googleapis.com/v1beta/models?key=YOUR_KEY

# 3. Clear FAISS index
rm -rf faiss_index/
```

### High memory usage

**Cause:** Ollama models loaded in memory.

**Solution:**
```bash
# Check memory usage
htop

# Ollama typically uses 2-4GB
# This is normal for local LLMs

# To reduce memory:
# - Use smaller models
# - Unload unused models: ollama stop <model>
```

## Testing Issues

### Integration tests failing

**Solution:**
```bash
# Run tests with verbose output
uv run cortex-test

# Check specific failures:
# - Config files: Check config/profiles.yaml and config/models.json
# - Ollama: Make sure it's running
# - SSE server: Start it before running tests
```

## File Permission Issues

### Error: "Permission denied"

**Solution:**
```bash
# Make scripts executable
chmod +x start_all.sh
chmod +x test_sse.py
chmod +x test_integration.py

# Fix .env permissions
chmod 600 .env
```

## Path Issues

### Error: "File not found: config/profiles.yaml"

**Cause:** Running from wrong directory.

**Solution:**
```bash
# Always run from project root
cd /path/to/cortex-r

# Verify you're in the right place
ls -la config/profiles.yaml

# Should show the file
```

## Quick Diagnostic

Run this to check your setup:

```bash
#!/bin/bash

echo "=== Cortex-R Diagnostic ==="
echo ""

echo "1. Checking .env file..."
if [ -f .env ]; then
    echo "✅ .env exists"
    if grep -q "GEMINI_API_KEY" .env; then
        echo "✅ GEMINI_API_KEY found"
    else
        echo "❌ GEMINI_API_KEY missing"
    fi
    if grep -q "TELEGRAM_BOT_TOKEN" .env; then
        echo "✅ TELEGRAM_BOT_TOKEN found"
    else
        echo "❌ TELEGRAM_BOT_TOKEN missing"
    fi
else
    echo "❌ .env file not found"
fi

echo ""
echo "2. Checking Ollama..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama is running"
else
    echo "❌ Ollama is not running"
fi

echo ""
echo "3. Checking UV..."
if command -v uv &> /dev/null; then
    echo "✅ UV is installed"
    uv --version
else
    echo "❌ UV not found"
fi

echo ""
echo "4. Checking Python packages..."
if python -c "import fastapi" 2>/dev/null; then
    echo "✅ FastAPI installed"
else
    echo "❌ FastAPI not installed"
fi

if python -c "import telegram" 2>/dev/null; then
    echo "✅ python-telegram-bot installed"
else
    echo "❌ python-telegram-bot not installed"
fi

echo ""
echo "5. Checking config files..."
if [ -f config/profiles.yaml ]; then
    echo "✅ config/profiles.yaml exists"
else
    echo "❌ config/profiles.yaml not found"
fi

if [ -f config/models.json ]; then
    echo "✅ config/models.json exists"
else
    echo "❌ config/models.json not found"
fi

echo ""
echo "=== End Diagnostic ==="
```

Save this as `diagnostic.sh`, make it executable (`chmod +x diagnostic.sh`), and run it (`./diagnostic.sh`).

## Getting Help

If you're still stuck:

1. Run the diagnostic script above
2. Check the logs for error messages
3. Review the relevant documentation:
   - [README.md](README.md) - General setup
   - [QUICKSTART_TELEGRAM.md](QUICKSTART_TELEGRAM.md) - Quick start
   - [UV_GUIDE.md](UV_GUIDE.md) - UV-specific issues
4. Run integration tests: `uv run cortex-test`

## Common Error Messages Reference

| Error | File | Solution |
|-------|------|----------|
| "TELEGRAM_BOT_TOKEN not found" | telegram_bot.py | Add token to .env |
| "GEMINI_API_KEY not found" | model_manager.py | Add API key to .env |
| "Missing key inputs argument" | model_manager.py | Check .env file exists |
| "Address already in use" | sse_server.py | Kill process on port 8000 |
| "Tool not found" | core/session.py | Check MCP server paths |
| "Connection refused" | modules/memory.py | Start Ollama |
| "Invalid token" | telegram_bot.py | Get new token from BotFather |
| "No module named" | Any | Run `uv pip install -e .` |

## Prevention Tips

1. **Always run from project root**
   ```bash
   cd /path/to/cortex-r
   ```

2. **Keep .env file updated**
   ```bash
   # Check it regularly
   cat .env
   ```

3. **Start Ollama first**
   ```bash
   ollama serve
   ```

4. **Use the convenience script**
   ```bash
   ./start_all.sh
   ```

5. **Run tests after changes**
   ```bash
   uv run cortex-test
   ```
