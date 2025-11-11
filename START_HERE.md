# 🚀 START HERE - Quick Testing Guide

Follow these steps in order to test your Cortex-R Telegram bot.

## Step 1: Check Your Setup (30 seconds)

```bash
./diagnostic.sh
```

**Fix any issues it reports before continuing!**

Common fixes:
- Missing .env? → `cp .env.example .env` then edit it
- Missing API keys? → Add them to .env file
- Ollama not running? → `ollama serve` in a new terminal

---

## Step 2: Start Services (1 minute)

### Terminal 1: Start Ollama
```bash
ollama serve
```
Leave this running.

### Terminal 2: Start SSE Server
```bash
uv run cortex-sse
```
Wait for "Application startup complete" message.

### Terminal 3: Run Quick Test
```bash
./quick_test.sh
```

If all tests pass ✅, continue to Step 3.

If tests fail ❌, check the error messages and fix issues.

---

## Step 3: Start Telegram Bot (30 seconds)

### Terminal 4: Start Bot
```bash
uv run cortex-telegram
```

You should see: `🤖 Telegram bot starting...`

---

## Step 4: Test in Telegram (1 minute)

1. **Open Telegram** (phone or desktop)

2. **Search for your bot** (username from @BotFather)

3. **Send:** `/start`
   
   Expected: Welcome message with examples

4. **Send:** `What is 5 + 3?`
   
   Expected: 
   - 🤔 Processing...
   - 🧠 Intent: add two numbers
   - ⚙️ Using tool: add
   - 💡 8

---

## ✅ Success!

If you got the correct answer, everything is working!

Try more queries:
- `What is 144 divided by 12?`
- `Calculate the square root of 256`
- `Find ASCII values of INDIA`

---

## ❌ Troubleshooting

### Bot doesn't respond?

**Check SSE server is running:**
```bash
curl http://localhost:8000/health
```
Should return: `{"status":"healthy","mcp_initialized":true}`

**Check all terminals are still running:**
- Terminal 1: Ollama serve
- Terminal 2: SSE server
- Terminal 4: Telegram bot

### Getting errors?

1. Check the terminal output for error messages
2. Run `./diagnostic.sh` again
3. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

### Need help?

See detailed guides:
- [TESTING_GUIDE.md](TESTING_GUIDE.md) - Complete testing guide
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Solutions for all errors
- [QUICKSTART_TELEGRAM.md](QUICKSTART_TELEGRAM.md) - Setup guide

---

## Quick Reference

| Command | Purpose |
|---------|---------|
| `./diagnostic.sh` | Check your setup |
| `./quick_test.sh` | Test SSE server |
| `uv run cortex-sse` | Start SSE server |
| `uv run cortex-telegram` | Start Telegram bot |
| `./start_all.sh` | Start both services |

---

## Visual Flow

```
┌─────────────────┐
│ 1. diagnostic.sh│  ← Start here
└────────┬────────┘
         │ All checks pass?
         ▼
┌─────────────────┐
│ 2. ollama serve │  ← Terminal 1
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 3. cortex-sse   │  ← Terminal 2
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 4. quick_test.sh│  ← Terminal 3
└────────┬────────┘
         │ Tests pass?
         ▼
┌─────────────────┐
│ 5. cortex-      │  ← Terminal 4
│    telegram     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ 6. Test in      │  ← Telegram app
│    Telegram     │
└─────────────────┘
```

---

**Ready?** Run `./diagnostic.sh` now! 🚀
