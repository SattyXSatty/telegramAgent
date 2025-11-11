# 🚀 Setup Google Workspace NOW

## Current Status

✅ **Agent is working!** The tool is being called correctly.  
❌ **Missing:** Google credentials

## What You Need to Do (5 minutes)

### Step 1: Get Google Credentials (3 minutes)

#### 1.1 Go to Google Cloud Console
Open: https://console.cloud.google.com/

#### 1.2 Create or Select Project
- Click "Select a project" → "New Project"
- Name: `cortex-r` (or any name)
- Click "Create"

#### 1.3 Enable APIs
- Go to "APIs & Services" → "Library"
- Search and enable:
  - ✅ **Google Sheets API**
  - ✅ **Gmail API**

#### 1.4 Create OAuth Credentials
- Go to "APIs & Services" → "Credentials"
- Click "Create Credentials" → "OAuth client ID"

**If prompted to configure consent screen:**
- User Type: **External**
- App name: `Cortex-R`
- User support email: your email
- Developer contact: your email
- Click "Save and Continue"
- Scopes: Skip
- Test users: Add your email
- Click "Save and Continue"

**Back to Create OAuth client ID:**
- Application type: **Desktop app**
- Name: `Cortex-R Desktop`
- Click "Create"

#### 1.5 Download Credentials
- Click "Download JSON" button
- Save the file

### Step 2: Save Credentials (30 seconds)

```bash
# Move the downloaded file to credentials directory
mv ~/Downloads/client_secret_*.json credentials/google_credentials.json

# Verify
ls -la credentials/google_credentials.json
```

Should show the file exists.

### Step 3: Restart SSE Server (30 seconds)

```bash
# Press Ctrl+C in SSE server terminal
source .venv/bin/activate
uv run cortex-sse
```

### Step 4: Test in Telegram (1 minute)

Send:
```
Calculate the sum of 3 and 4, create a Google Sheet with the result, and email it to satyendra@xplorazzi.com
```

### Step 5: Authenticate (First Time Only)

A browser will open automatically:

1. **Choose your Google account**
2. **Click "Continue"** 
   - You may see "Google hasn't verified this app"
   - Click "Continue" anyway (it's your own app)
3. **Grant permissions:**
   - ✅ View and manage your spreadsheets
   - ✅ Send email on your behalf
4. **Click "Allow"**
5. **Done!** Browser shows: "The authentication flow has completed"

The token is saved at `credentials/token.pickle` for future use.

---

## Expected Result

After authentication, you'll receive:

1. **Telegram message:**
   ```
   💡 Calculated 3 + 4 = 7, created Google Sheet, and emailed to satyendra@xplorazzi.com
   ```

2. **Email at satyendra@xplorazzi.com:**
   - Subject: "Sum of 3 and 4"
   - Body: "The sum of 3 and 4 is 7. Please find the result in the attached Google Sheet."
   - Link to Google Sheet

3. **Google Sheet:**
   | Calculation | Result |
   |-------------|--------|
   | 3 + 4       | 7      |

---

## Troubleshooting

### "File not found: credentials/google_credentials.json"

```bash
# Check if file exists
ls credentials/google_credentials.json

# If not, download from Google Cloud Console
# Then move it:
mv ~/Downloads/client_secret_*.json credentials/google_credentials.json
```

### "Access blocked: This app's request is invalid"

1. Go to Google Cloud Console
2. OAuth consent screen
3. Add your email to "Test users"
4. Try again

### "The user has not granted the app"

1. Delete token:
   ```bash
   rm credentials/token.pickle
   ```
2. Restart SSE server
3. Try again - browser will open for re-authentication

### Still getting errors?

Check SSE server logs for the actual error message. Common issues:
- APIs not enabled
- Wrong credentials file
- Email not in test users

---

## Quick Commands

```bash
# Setup
./setup_google.sh

# Move credentials
mv ~/Downloads/client_secret_*.json credentials/google_credentials.json

# Restart SSE
source .venv/bin/activate
uv run cortex-sse

# Test
# Send query in Telegram
```

---

## Files Structure

```
.
├── credentials/
│   ├── google_credentials.json  ← You need to add this
│   └── token.pickle            ← Auto-generated on first use
├── mcp_server_4.py             ← Google Workspace tools
└── setup_google.sh             ← Helper script
```

---

## Summary

**Current Status:**
- ✅ Code is working
- ✅ Tool is being called
- ✅ credentials/ directory created
- ❌ Need to add google_credentials.json

**What to do:**
1. Get credentials from Google Cloud Console (3 min)
2. Save as `credentials/google_credentials.json`
3. Restart SSE server
4. Test in Telegram
5. Authenticate when browser opens

---

**Start with Step 1 above!** 🚀

Once you have the credentials file, everything will work!
