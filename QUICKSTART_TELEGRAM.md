# Quick Start: Telegram Integration

Get your Cortex-R agent running on Telegram in 5 minutes.

## Prerequisites

- Python 3.11+
- Ollama installed and running
- Gemini API key
- Telegram account

## Step-by-Step Setup

### 1. Clone and Install (1 min)

**With UV (Recommended - 10x faster):**
```bash
cd your-project-directory

# Install UV if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv pip install -e .
```

**Or with pip:**
```bash
cd your-project-directory
pip install -e .
```

### 2. Get Telegram Bot Token (2 min)

1. Open Telegram
2. Search for `@BotFather`
3. Send `/newbot`
4. Choose a name: `My Cortex Agent`
5. Choose a username: `my_cortex_bot` (must end in 'bot')
6. Copy the token (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 3. Configure Environment (1 min)

```bash
cp .env.example .env
nano .env  # or use your favorite editor
```

Add your keys:
```
GEMINI_API_KEY=your_gemini_key_here
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
```

### 4. Start Ollama (30 sec)

```bash
# Terminal 1
ollama serve

# Terminal 2
ollama pull nomic-embed-text
ollama pull phi4
ollama pull gemma3:12b
```

### 5. Start Services (30 sec)

**Option 1: Convenience script (auto-detects UV)**
```bash
./start_all.sh
```

**Option 2: Manual with UV**
```bash
# Terminal 1: SSE Server
uv run cortex-sse

# Terminal 2: Telegram Bot
uv run cortex-telegram
```

**Option 3: Manual with Python**
```bash
# Terminal 1: SSE Server
python sse_server.py

# Terminal 2: Telegram Bot
python telegram_bot.py
```

### 6. Test Your Bot (30 sec)

1. Open Telegram
2. Search for your bot username
3. Send `/start`
4. Try: "What is 25 + 17?"

## Verification Checklist

✅ Ollama is running: `curl http://localhost:11434/api/tags`
✅ SSE server is healthy: `curl http://localhost:8000/health`
✅ Bot responds to `/start` in Telegram
✅ Bot answers math questions

## Common Issues

### "Bot not responding"
```bash
# Check SSE server
curl http://localhost:8000/health

# Should return: {"status": "healthy", "mcp_initialized": true}
```

### "MCP servers not initialized"
```bash
# Check paths in config/profiles.yaml
# Make sure they point to your actual project directory
```

### "Ollama connection failed"
```bash
# Start Ollama
ollama serve

# Verify it's running
curl http://localhost:11434/api/tags
```

### "Gemini API error"
```bash
# Verify your API key in .env
# Get a key from: https://makersuite.google.com/app/apikey
```

## Example Queries

Once running, try these in Telegram:

**Math:**
- "What is 144 divided by 12?"
- "Calculate the square root of 256"
- "What's 5 factorial?"

**String Processing:**
- "Find ASCII values of INDIA"
- "Convert HELLO to ASCII and sum exponentials"

**Web Search:**
- "Search for information about AI"
- "What is the relationship between Cricket and Sachin Tendulkar?"

**Document Search** (if you have documents indexed):
- "Search documents for information about X"

## Next Steps

- Add documents to `documents/` folder for search
- Customize agent behavior in `config/profiles.yaml`
- Add new tools to MCP servers
- Deploy to a server for 24/7 availability

## Stopping Services

```bash
# If using start_all.sh, press Ctrl+C

# Or kill processes manually
pkill -f sse_server.py
pkill -f telegram_bot.py
```

## Production Deployment

For production use:

1. **Use a process manager:**
```bash
# Install PM2
npm install -g pm2

# Start services
pm2 start sse_server.py --interpreter python3
pm2 start telegram_bot.py --interpreter python3

# Save configuration
pm2 save
pm2 startup
```

2. **Use Docker:**
```dockerfile
FROM python:3.11
WORKDIR /app
COPY . .
RUN pip install -e .
CMD ["python", "sse_server.py"]
```

3. **Use systemd:**
```ini
[Unit]
Description=Cortex-R SSE Server
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/project
ExecStart=/usr/bin/python3 sse_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## Support

- Check logs: `tail -f sse_server.log`
- Test SSE directly: `python test_sse.py`
- Review architecture: `ARCHITECTURE.md`
- Full docs: `README_TELEGRAM.md`

## Success! 🎉

Your agent is now live on Telegram. Share your bot with friends and start solving problems!
