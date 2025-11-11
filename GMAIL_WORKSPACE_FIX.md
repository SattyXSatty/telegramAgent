# Gmail Authentication Issue - Google Workspace Account

## The Problem

`satyendra@xone.ai` is a **Google Workspace** (formerly G Suite) account, not a regular Gmail account. Workspace accounts have additional security restrictions.

## Solutions

### Option 1: Use Regular Gmail Account (EASIEST)

If you have a personal Gmail account (e.g., `satyendra@gmail.com`):

1. Use that account instead
2. Generate app password for the Gmail account
3. Update `.env`:
   ```
   GMAIL_ADDRESS=your-personal@gmail.com
   GMAIL_APP_PASSWORD=your-app-password
   ```

### Option 2: Enable Less Secure Apps for Workspace (If Admin)

If you're the Google Workspace admin for xone.ai:

1. Go to Google Admin Console: https://admin.google.com
2. Security → Access and data control → API controls
3. Enable "Less secure apps access"
4. Wait 10-15 minutes for changes to propagate
5. Try again

### Option 3: Use OAuth2 for Workspace (COMPLEX)

Workspace accounts work better with OAuth2, but this requires:
- Domain-wide delegation
- Service account setup
- Admin approval

### Option 4: Skip Email, Just Create Sheets (SIMPLEST)

Modify the tool to only create sheets without emailing:

```python
# In your Telegram command:
"Calculate sum of 3 and 4 and create a Google Sheet"
# Instead of:
"Calculate sum of 3 and 4, create a Google Sheet, and email it"
```

The sheet URL will be returned in the response.

### Option 5: Use Different Email Service

Use a service like SendGrid, Mailgun, or AWS SES instead of Gmail.

## Recommended: Use Personal Gmail

The fastest solution is to use a personal Gmail account (@gmail.com) for sending emails. Workspace accounts have too many restrictions for app passwords.

**Steps:**
1. Create or use existing personal Gmail account
2. Enable 2FA on that account
3. Generate app password
4. Update `.env` with personal Gmail credentials
5. Test with `python test_gmail_smtp.py`

This will work immediately.
