#!/bin/bash

echo "🧪 Quick Test Script"
echo ""

# Test 1: Ollama
echo "1. Testing Ollama..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama is running"
else
    echo "❌ Ollama is not running"
    echo "   Start with: ollama serve"
    exit 1
fi

# Test 2: SSE Server
echo ""
echo "2. Testing SSE Server..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ SSE Server is running"
    echo ""
    curl -s http://localhost:8000/health | python -m json.tool
else
    echo "❌ SSE Server is not running"
    echo "   Start with: uv run cortex-sse"
    exit 1
fi

# Test 3: Simple Query
echo ""
echo "3. Testing simple query..."
echo "   Query: What is 5 + 3?"
echo ""

response=$(curl -s -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 5 + 3?", "chat_id": "test"}')

if echo "$response" | grep -q "final_answer"; then
    echo "✅ Query successful!"
    echo ""
    echo "   Response events:"
    echo "$response" | grep "data:" | head -10
    echo "   ..."
    echo "$response" | grep "final_answer"
else
    echo "❌ Query failed"
    echo ""
    echo "Response:"
    echo "$response"
    exit 1
fi

echo ""
echo "✅ All tests passed!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Now test in Telegram:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Start the Telegram bot:"
echo "   uv run cortex-telegram"
echo ""
echo "2. Open Telegram and search for your bot"
echo ""
echo "3. Send: /start"
echo ""
echo "4. Send: What is 5 + 3?"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
