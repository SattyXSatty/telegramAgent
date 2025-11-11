# Troubleshooting: No Email Received

## Symptoms

- Agent says: "Sheet created and emailed"
- Authentication completed successfully
- But no email received

## Quick Checks

### 1. Check Spam Folder

Gmail might mark it as spam since it's from an unverified app.

**Check:**
- Gmail → Spam folder
- Look for email from your Gmail address

### 2. Check Email Address

Make sure the email address is correct:
- `satyendra@xplorazzi.com` (not .co or .in)

### 3. Run Direct Test

```bash
source .venv/bin/activate
python test_email_direct.py
```

This will show the actual error message.

---

## Common Issues

### Issue 1: Gmail API Not Enabled

**Symptoms:**
- Tool returns error about Gmail API

**Fix:**
1. Go to https://console.cloud.google.com/
2. APIs & Services → Library
3. Search "Gmail API"
4. Click "Enable"
5. Wait 1-2 minutes
6. Try again

### Issue 2: Wrong Permissions

**Symptoms:**
- Error about insufficient permissions

**Fix:**
1. Delete token:
   ```bash
   rm credentials/token.pickle
   ```
2. Restart SSE server
3. Re-authenticate
4. Make sure to grant "Send email" permission

### Issue 3: Email Sending Failed Silently

**Symptoms:**
- No error shown but email not sent

**Check SSE server logs for:**
```
Error sending email: [actual error]
```

### Issue 4: Sheet Created But Email Failed

**Symptoms:**
- Google Sheet exists
- But no email sent

**This means:**
- Sheets API works ✅
- Gmail API has issues ❌

**Fix:**
- Enable Gmail API
- Re-authenticate with Gmail permissions

---

## Debugging Steps

### Step 1: Check What Actually Happened

Run the test:
```bash
python test_email_direct.py
```

Look for:
- ✅ "Sheet created" - Sheets API works
- ✅ "Email sent" - Gmail API works
- ❌ "Error: ..." - Shows actual problem

### Step 2: Check Google Cloud Console

1. Go to https://console.cloud.google.com/
2. APIs & Services → Dashboard
3. Check if both are enabled:
   - ✅ Google Sheets API
   - ✅ Gmail API

### Step 3: Check Permissions

```bash
# Delete token and re-authenticate
rm credentials/token.pickle

# Restart SSE server
uv run cortex-sse

# Test again in Telegram
```

When browser opens, make sure you see:
- ✅ "View and manage your spreadsheets"
- ✅ "Send email on your behalf"

Both must be checked!

### Step 4: Check SSE Server Logs

Look for lines like:
```
CALLED: create_sheet_and_email(...)
Error: [actual error message]
```

Or:
```
[action] create_sheet_and_email → Error: ...
```

---

## Expected Success Flow

When it works, you should see:

**SSE Server Logs:**
```
CALLED: create_sheet_and_email(title=..., to=satyendra@xplorazzi.com)
✅ Sheet created: https://docs.google.com/spreadsheets/d/...
✅ Email sent to satyendra@xplorazzi.com
```

**Email Received:**
- From: your Gmail address
- To: satyendra@xplorazzi.com
- Subject: [your subject]
- Body: [your message]
- Link to Google Sheet

---

## Test Checklist

Run through these:

- [ ] Gmail API is enabled in Google Cloud Console
- [ ] Google Sheets API is enabled
- [ ] Token file exists: `ls credentials/token.pickle`
- [ ] Authenticated with both permissions
- [ ] Email address is correct: `satyendra@xplorazzi.com`
- [ ] Checked spam folder
- [ ] Ran `python test_email_direct.py` to see actual error
- [ ] Checked SSE server logs for errors

---

## Still Not Working?

### Get Detailed Error

1. Stop SSE server
2. Run test script:
   ```bash
   python test_email_direct.py
   ```
3. Share the output - it will show the exact error

### Common Error Messages

**"Gmail API has not been used"**
- Enable Gmail API in Google Cloud Console
- Wait 1-2 minutes
- Try again

**"Insufficient permissions"**
- Delete `credentials/token.pickle`
- Re-authenticate
- Grant all permissions

**"Invalid grant"**
- Token expired
- Delete `credentials/token.pickle`
- Re-authenticate

**"User not found"**
- Email address is wrong
- Check spelling

---

## Quick Fix

Most common issue is Gmail API not enabled:

```bash
# 1. Enable Gmail API
# Go to: https://console.cloud.google.com/apis/library/gmail.googleapis.com
# Click "Enable"

# 2. Re-authenticate
rm credentials/token.pickle

# 3. Restart SSE server
uv run cortex-sse

# 4. Test
# Send query in Telegram
```

---

**Run `python test_email_direct.py` to see the actual error!** 🚀
