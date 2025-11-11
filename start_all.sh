#!/bin/bash

# Start all services for Telegram integration

echo "🚀 Starting Cortex-R Telegram Integration"
echo ""

# Detect if uv is available
if command -v uv &> /dev/null; then
    PYTHON_CMD="uv run"
    echo "✨ Using UV for faster execution"
else
    PYTHON_CMD="python"
    echo "📦 Using standard Python"
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "Please copy .env.example to .env and configure your tokens"
    exit 1
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Ollama is not running. Starting Ollama..."
    echo "Please run: ollama serve"
    echo ""
fi

# Start SSE Server in background
echo "🌐 Starting SSE Server..."
if [ "$PYTHON_CMD" = "uv run" ]; then
    uv run cortex-sse &
else
    python sse_server.py &
fi
SSE_PID=$!
echo "SSE Server PID: $SSE_PID"

# Wait for SSE server to initialize
echo "⏳ Waiting for SSE server to initialize..."
sleep 5

# Check if SSE server is healthy
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ SSE Server is healthy"
else
    echo "❌ SSE Server failed to start"
    kill $SSE_PID
    exit 1
fi

# Start Telegram Bot
echo "🤖 Starting Telegram Bot..."
if [ "$PYTHON_CMD" = "uv run" ]; then
    uv run cortex-telegram &
else
    python telegram_bot.py &
fi
BOT_PID=$!
echo "Telegram Bot PID: $BOT_PID"

echo ""
echo "✅ All services started!"
echo ""
echo "SSE Server: http://localhost:8000"
echo "Health Check: http://localhost:8000/health"
echo ""
echo "To stop all services, run:"
echo "kill $SSE_PID $BOT_PID"
echo ""
echo "Or press Ctrl+C to stop"

# Wait for both processes
wait $SSE_PID $BOT_PID
