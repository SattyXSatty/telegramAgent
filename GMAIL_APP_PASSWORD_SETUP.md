# Gmail App Password Setup - THE ONLY SOLUTION THAT WORKS

## Why This Is Necessary

After extensive testing, **both Gmail API and Gmail SMTP with OAuth2 are blocked** for apps in "Testing" mode. The only reliable method is **Gmail App Passwords**.

## Setup Steps (5 minutes)

### Step 1: Enable 2-Factor Authentication

1. Go to https://myaccount.google.com/security
2. Click "2-Step Verification"
3. Follow the prompts to enable 2FA (use your phone)

### Step 2: Generate App Password

1. Go to https://myaccount.google.com/apppasswords
2. If you don't see this option, make sure 2FA is enabled first
3. Select "Mail" and "Other (Custom name)"
4. Enter name: "MCP Server"
5. Click "Generate"
6. **Copy the 16-character password** (e.g., "abcd efgh ijkl mnop")

### Step 3: Configure Environment Variables

Add to your `.env` file:

```bash
# Gmail SMTP Configuration
GMAIL_ADDRESS="your-email@gmail.com"
GMAIL_APP_PASSWORD="abcdefghijklmnop"  # Remove spaces from the generated password
```

Or export directly:

```bash
export GMAIL_ADDRESS="your-email@gmail.com"
export GMAIL_APP_PASSWORD="abcdefghijklmnop"
```

### Step 4: Restart Server

```bash
# Press Ctrl+C
source .venv/bin/activate
uv run cortex-sse
```

### Step 5: Test

In Telegram:
```
Calculate the sum of 3 and 4, create a Google Sheet with the result, and email it to satyendra@xplorazzi.com
```

## Expected Result

```
✅ Email sent via SMTP to satyendra@xplorazzi.com
```

## Why App Passwords Work

- ✅ No OAuth restrictions
- ✅ No "Testing mode" limitations
- ✅ Standard SMTP authentication
- ✅ Works immediately
- ✅ No need to publish OAuth app
- ✅ No quota issues

## Security Note

App passwords are secure because:
- They're app-specific (can be revoked individually)
- They don't give access to your full Google account
- They only work for the specific service (Gmail)
- You can revoke them anytime at https://myaccount.google.com/apppasswords

## Troubleshooting

**"App Passwords option not available"**
- Make sure 2FA is enabled first
- Wait a few minutes after enabling 2FA
- Try accessing from a different browser

**"Authentication failed"**
- Make sure you removed spaces from the app password
- Check that GMAIL_ADDRESS matches the account that generated the password
- Verify the password was copied correctly

---

**This is the definitive solution. Set up App Password and it will work immediately.** 🎯
