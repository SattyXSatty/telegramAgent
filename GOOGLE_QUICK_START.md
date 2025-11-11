# Google Workspace Quick Start

Fast setup guide for Google Sheets and Gmail integration.

## 5-Minute Setup

### 1. Install Dependencies (1 min)

```bash
uv pip install -e .
```

### 2. Get Google Credentials (2 min)

1. Go to https://console.cloud.google.com/
2. Create new project: "cortex-r"
3. Enable APIs:
   - Google Sheets API
   - Gmail API
4. Create OAuth credentials (Desktop app)
5. Download JSON

### 3. Save Credentials (30 sec)

```bash
mkdir -p credentials
# Move downloaded file to:
mv ~/Downloads/client_secret_*.json credentials/google_credentials.json
```

### 4. Restart SSE Server (30 sec)

```bash
# Press Ctrl+C in SSE terminal
uv run cortex-sse
```

### 5. Authenticate (1 min)

- Browser will open automatically
- Choose your Google account
- Click "Continue" (ignore "unverified app" warning)
- Grant permissions
- Done!

## Test It

Send this in Telegram:
```
Calculate 5 + 3, create a Google Sheet with the result, and email it to your-email@example.com
```

Expected:
1. ✅ Calculates: 8
2. ✅ Creates Google Sheet
3. ✅ Emails you the sheet link

## Example Queries

### Create Sheet Only
```
Create a Google Sheet titled "My Results" with the answer to: What is 5 + 3?
```

### Email Only
```
Send an email to john@example.com with subject "Hello" and body "Test message"
```

### Combined (Most Useful)
```
Find the price of Anmol Singh's DLF apartment, create a sheet with the result, and email it to team@example.com
```

## Troubleshooting

### "Credentials not found"
```bash
ls credentials/google_credentials.json
# If missing, download from Google Cloud Console
```

### "Access blocked"
```bash
# Add your email to "Test users" in OAuth consent screen
```

### "Token expired"
```bash
rm credentials/token.pickle
# Restart SSE server and re-authenticate
```

## Files Created

- `credentials/google_credentials.json` - Your OAuth credentials
- `credentials/token.pickle` - Auto-generated access token

## Security

**Never commit credentials to git!**

Already in `.gitignore`:
```
credentials/
*.pickle
```

## Full Documentation

See [GOOGLE_WORKSPACE_SETUP.md](GOOGLE_WORKSPACE_SETUP.md) for complete guide.

---

**That's it!** Start using Google Sheets and Gmail with your agent. 🚀
