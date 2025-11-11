# Google Workspace Integration Setup

Guide to set up Google Sheets and Gmail integration with Cortex-R.

## Overview

The new MCP server (mcp_server_4.py) provides tools to:
- ✅ Create Google Sheets with data
- ✅ Append data to existing sheets
- ✅ Send emails via Gmail
- ✅ Create sheet and email it in one step

## Prerequisites

- Google account
- Google Cloud Project
- OAuth 2.0 credentials

## Setup Steps

### 1. Install Dependencies

```bash
uv pip install -e .
```

This will install:
- `google-api-python-client`
- `google-auth-httplib2`
- `google-auth-oauthlib`

### 2. Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)

2. Click "Select a project" → "New Project"

3. Enter project name: `cortex-r-integration`

4. Click "Create"

### 3. Enable APIs

1. In the Google Cloud Console, go to "APIs & Services" → "Library"

2. Search for and enable:
   - **Google Sheets API**
   - **Gmail API**

### 4. Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"

2. Click "Create Credentials" → "OAuth client ID"

3. If prompted, configure OAuth consent screen:
   - User Type: External
   - App name: Cortex-R
   - User support email: your email
   - Developer contact: your email
   - Click "Save and Continue"
   - Scopes: Skip for now
   - Test users: Add your email
   - Click "Save and Continue"

4. Back to "Create OAuth client ID":
   - Application type: **Desktop app**
   - Name: Cortex-R Desktop
   - Click "Create"

5. Click "Download JSON"

### 5. Save Credentials

1. Create credentials directory:
   ```bash
   mkdir -p credentials
   ```

2. Save the downloaded JSON file as:
   ```bash
   credentials/google_credentials.json
   ```

3. Verify:
   ```bash
   ls -la credentials/google_credentials.json
   ```

### 6. First-Time Authentication

The first time you use Google tools, you'll need to authenticate:

1. Start the SSE server:
   ```bash
   uv run cortex-sse
   ```

2. The server will initialize and try to connect to Google APIs

3. A browser window will open asking you to:
   - Choose your Google account
   - Click "Continue" (it may show "Google hasn't verified this app" - that's okay)
   - Click "Continue" again
   - Grant permissions for:
     - View and manage your spreadsheets
     - Send email on your behalf
   - Click "Allow"

4. The browser will show "The authentication flow has completed"

5. A token file will be saved at `credentials/token.pickle`

6. Future runs will use this token automatically

## Available Tools

### 1. create_google_sheet

Create a new Google Sheet with data.

**Usage:**
```
create_google_sheet|title="Query Results"|data=[["Question", "Answer"], ["What is 5+3?", "8"]]
```

**Returns:**
- spreadsheet_id
- spreadsheet_url
- message

### 2. append_to_sheet

Add data to an existing sheet.

**Usage:**
```
append_to_sheet|spreadsheet_id="abc123"|range="Sheet1!A1"|data=[["New", "Data"]]
```

### 3. send_email

Send an email via Gmail.

**Usage:**
```
send_email|to="user@example.com"|subject="Results"|body="Here are your results"|spreadsheet_url="https://docs.google.com/..."
```

### 4. create_sheet_and_email (Combined)

Create a sheet and email it in one step.

**Usage:**
```
create_sheet_and_email|title="Results"|data=[["Name","Value"],["Result","42"]]|to_email="user@example.com"|subject="Your Results"|body="Please find the results"
```

## Example Queries

### Simple: Create and Email Results

**Query in Telegram:**
```
Find the price of Anmol Singh's DLF apartment, create a Google Sheet with the result, and email it to john@example.com
```

**What happens:**
1. Agent searches documents for the price
2. Finds: "Rs. 42.94 Crore"
3. Creates Google Sheet with:
   ```
   | Question | Answer |
   |----------|--------|
   | Anmol Singh DLF Apartment Price | Rs. 42.94 Crore |
   ```
4. Sends email to john@example.com with sheet link

### Complex: Multiple Results

**Query:**
```
Search for information about Gensol and Go-Auto, create a sheet with the findings, and email it to team@example.com with subject "Research Results"
```

## Testing

### Test Google Sheets

```bash
# In Telegram, send:
Create a Google Sheet titled "Test Sheet" with data: Name in column A, Value in column B, and put "Test" and "123" in the first row
```

### Test Gmail

```bash
# In Telegram, send:
Send an email to your-email@example.com with subject "Test" and body "This is a test email from Cortex-R"
```

### Test Combined

```bash
# In Telegram, send:
Calculate 5 + 3, create a Google Sheet with the result, and email it to your-email@example.com
```

## Troubleshooting

### Error: "Google credentials not found"

**Solution:**
```bash
# Make sure credentials file exists
ls -la credentials/google_credentials.json

# If not, download from Google Cloud Console
```

### Error: "Access blocked: This app's request is invalid"

**Solution:**
1. Go to Google Cloud Console
2. OAuth consent screen
3. Add your email to "Test users"
4. Try again

### Error: "The user has not granted the app"

**Solution:**
1. Delete token file:
   ```bash
   rm credentials/token.pickle
   ```
2. Restart SSE server
3. Re-authenticate in browser

### Error: "API has not been used in project"

**Solution:**
1. Go to Google Cloud Console
2. Enable Google Sheets API and Gmail API
3. Wait a few minutes
4. Try again

### Token Expired

**Solution:**
The token auto-refreshes. If it doesn't:
```bash
rm credentials/token.pickle
# Restart SSE server and re-authenticate
```

## Security Notes

### Credentials Files

**Important:** Never commit credentials to git!

The `.gitignore` already includes:
```
credentials/
*.pickle
```

### Token Storage

The `token.pickle` file contains your access token. Keep it secure:
```bash
chmod 600 credentials/token.pickle
```

### Scopes

The app requests these scopes:
- `https://www.googleapis.com/auth/spreadsheets` - Full access to sheets
- `https://www.googleapis.com/auth/gmail.send` - Send emails only

To reduce permissions, edit `mcp_server_4.py` and change `SCOPES`.

## Advanced Usage

### Custom Email Templates

Edit the email body in your query:
```
Create a sheet with my results and email it to user@example.com with subject "Monthly Report" and body "Dear Team, Please find attached the monthly report. Best regards, Cortex-R"
```

### Multiple Recipients

Currently supports one recipient. To send to multiple:
```
Send email to user1@example.com with the sheet link
Send email to user2@example.com with the sheet link
```

### Sheet Formatting

The basic tool creates plain sheets. For formatting:
1. Create sheet via tool
2. Open the URL
3. Format manually
4. Or extend the tool to support formatting

## Updating Configuration

After setup, restart SSE server:

```bash
# Press Ctrl+C in SSE terminal
uv run cortex-sse
```

The new Google tools will be available!

## File Structure

```
.
├── mcp_server_4.py              # Google Workspace MCP server
├── credentials/
│   ├── google_credentials.json  # OAuth credentials (download from Google)
│   └── token.pickle            # Access token (auto-generated)
├── config/
│   └── profiles.yaml           # Updated with google server
└── models.py                   # Updated with Google models
```

## Next Steps

1. ✅ Complete Google Cloud setup
2. ✅ Download credentials
3. ✅ Install dependencies: `uv pip install -e .`
4. ✅ Restart SSE server: `uv run cortex-sse`
5. ✅ Authenticate in browser (first time only)
6. ✅ Test with a simple query
7. ✅ Use in production!

## Support

If you have issues:
1. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. Verify credentials file exists
3. Check Google Cloud Console for API status
4. Review SSE server logs for errors

---

**Ready to use Google Workspace with Cortex-R!** 🚀
