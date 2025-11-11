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
    echo "   Run: cp .env.example .env"
fi

echo ""
echo "2. Checking Ollama..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama is running"
    
    # Check for required models
    if curl -s http://localhost:11434/api/tags | grep -q "nomic-embed-text"; then
        echo "✅ nomic-embed-text model found"
    else
        echo "⚠️  nomic-embed-text model not found"
        echo "   Run: ollama pull nomic-embed-text"
    fi
else
    echo "❌ Ollama is not running"
    echo "   Run: ollama serve"
fi

echo ""
echo "3. Checking UV..."
if command -v uv &> /dev/null; then
    echo "✅ UV is installed"
    uv --version
else
    echo "⚠️  UV not found (optional but recommended)"
    echo "   Install: curl -LsSf https://astral.sh/uv/install.sh | sh"
fi

echo ""
echo "4. Checking Python packages..."
if python -c "import fastapi" 2>/dev/null; then
    echo "✅ FastAPI installed"
else
    echo "❌ FastAPI not installed"
    echo "   Run: uv pip install -e . (or pip install -e .)"
fi

if python -c "import telegram" 2>/dev/null; then
    echo "✅ python-telegram-bot installed"
else
    echo "❌ python-telegram-bot not installed"
    echo "   Run: uv pip install -e . (or pip install -e .)"
fi

if python -c "import mcp" 2>/dev/null; then
    echo "✅ MCP installed"
else
    echo "❌ MCP not installed"
    echo "   Run: uv pip install -e . (or pip install -e .)"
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
echo "6. Checking MCP servers..."
for server in mcp_server_1.py mcp_server_2.py mcp_server_3.py; do
    if [ -f "$server" ]; then
        echo "✅ $server exists"
    else
        echo "❌ $server not found"
    fi
done

echo ""
echo "7. Checking SSE server..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ SSE server is running"
    curl -s http://localhost:8000/health | python -m json.tool
else
    echo "⚠️  SSE server is not running"
    echo "   Start with: uv run cortex-sse (or python sse_server.py)"
fi

echo ""
echo "8. Checking current directory..."
if [ -f "agent.py" ] && [ -f "sse_server.py" ] && [ -f "telegram_bot.py" ]; then
    echo "✅ Running from project root"
else
    echo "❌ Not in project root directory"
    echo "   cd to the directory containing agent.py"
fi

echo ""
echo "=== Summary ==="
echo ""

# Count issues
issues=0

[ ! -f .env ] && ((issues++))
! curl -s http://localhost:11434/api/tags > /dev/null 2>&1 && ((issues++))
! python -c "import fastapi" 2>/dev/null && ((issues++))
! python -c "import telegram" 2>/dev/null && ((issues++))
[ ! -f config/profiles.yaml ] && ((issues++))

if [ $issues -eq 0 ]; then
    echo "✅ All checks passed! You're ready to go."
    echo ""
    echo "Start services with:"
    echo "  ./start_all.sh"
    echo ""
    echo "Or manually:"
    echo "  uv run cortex-sse"
    echo "  uv run cortex-telegram"
else
    echo "⚠️  Found $issues issue(s). Please fix them before running."
    echo ""
    echo "Quick fixes:"
    echo "  1. Create .env: cp .env.example .env"
    echo "  2. Start Ollama: ollama serve"
    echo "  3. Install deps: uv pip install -e ."
    echo "  4. Pull models: ollama pull nomic-embed-text"
fi

echo ""
echo "=== End Diagnostic ==="
