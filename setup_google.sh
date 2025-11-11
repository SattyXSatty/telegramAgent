#!/bin/bash

echo "🔧 Google Workspace Setup Helper"
echo "=================================="
echo ""

# Step 1: Create credentials directory
echo "1. Creating credentials directory..."
mkdir -p credentials
echo "   ✅ Created: credentials/"
echo ""

# Step 2: Check if credentials file exists
if [ -f "credentials/google_credentials.json" ]; then
    echo "2. ✅ Google credentials file found"
    echo "   Location: credentials/google_credentials.json"
else
    echo "2. ❌ Google credentials file NOT found"
    echo ""
    echo "   You need to:"
    echo "   a. Go to https://console.cloud.google.com/"
    echo "   b. Create a project (or select existing)"
    echo "   c. Enable Google Sheets API and Gmail API"
    echo "   d. Create OAuth 2.0 credentials (Desktop app)"
    echo "   e. Download the JSON file"
    echo "   f. Save it as: credentials/google_credentials.json"
    echo ""
    echo "   Quick guide: See GOOGLE_QUICK_START.md"
    echo ""
    exit 1
fi

# Step 3: Check if token exists
if [ -f "credentials/token.pickle" ]; then
    echo "3. ✅ Authentication token found"
    echo "   You're already authenticated!"
else
    echo "3. ⚠️  Authentication token NOT found"
    echo "   You'll need to authenticate on first use"
    echo "   (Browser will open automatically)"
fi

echo ""
echo "=================================="
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Restart SSE server: uv run cortex-sse"
echo "2. Test in Telegram"
echo "3. Authenticate when prompted (first time only)"
echo ""
