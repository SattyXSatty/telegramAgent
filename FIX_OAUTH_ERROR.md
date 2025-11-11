# Fix: OAuth Error 400 - redirect_uri_mismatch

## The Error

```
Access blocked: Cortex-R's request is invalid
Error 400: redirect_uri_mismatch
```

This happens because the redirect URI in your OAuth credentials doesn't match what the app expects.

## Quick Fix

### Option 1: Update OAuth Credentials (Recommended)

1. **Go to Google Cloud Console**
   - https://console.cloud.google.com/

2. **Navigate to Credentials**
   - APIs & Services → Credentials

3. **Edit your OAuth 2.0 Client ID**
   - Click on the client ID you created
   - Look for "Authorized redirect URIs"

4. **Add these URIs:**
   ```
   http://localhost
   http://localhost:8080
   http://localhost:8080/
   http://127.0.0.1
   http://127.0.0.1:8080
   http://127.0.0.1:8080/
   ```

5. **Save**

6. **Download the updated credentials**
   - Click "Download JSON"
   - Replace the old file:
   ```bash
   mv ~/Downloads/client_secret_*.json credentials/google_credentials.json
   ```

7. **Restart and try again**
   ```bash
   # Restart SSE server
   uv run cortex-sse
   
   # Test in Telegram
   ```

---

### Option 2: Recreate OAuth Credentials

If updating doesn't work, create new credentials:

1. **Delete old credentials**
   - Go to APIs & Services → Credentials
   - Delete the existing OAuth 2.0 Client ID

2. **Create new credentials**
   - Click "Create Credentials" → "OAuth client ID"
   - Application type: **Desktop app** (important!)
   - Name: `Cortex-R Desktop`
   - Click "Create"

3. **Download JSON**
   - Click "Download JSON"
   - Save as:
   ```bash
   mv ~/Downloads/client_secret_*.json credentials/google_credentials.json
   ```

4. **Restart and try again**

---

### Option 3: Use Different Application Type

The issue might be that you selected the wrong application type:

1. **Go to Credentials**
2. **Create new OAuth client ID**
3. **Select: Desktop app** (NOT Web application)
4. **Download and save**

---

## Why This Happens

When you create OAuth credentials, Google needs to know where to redirect after authentication:

- **Web application**: Needs specific redirect URIs
- **Desktop app**: Uses localhost automatically ✅ (This is what we need)

If you accidentally created a "Web application" instead of "Desktop app", you'll get this error.

---

## Verification

After fixing, you should see:

1. **Browser opens** when you test
2. **Google sign-in page** appears
3. **No error 400**
4. **Permission screen** shows up
5. **Success!**

---

## Still Getting Error?

### Check Application Type

1. Go to Credentials
2. Click on your OAuth client ID
3. Look at "Application type"
4. Should say: **Desktop** (not Web application)

If it says "Web application":
- Delete it
- Create new one as "Desktop app"

### Check Redirect URIs

If it's a Desktop app, you shouldn't need to manually add redirect URIs. But if you do:

```
http://localhost
http://localhost:8080/
```

---

## Complete Fresh Start

If nothing works, start fresh:

```bash
# 1. Delete old credentials
rm credentials/google_credentials.json
rm credentials/token.pickle

# 2. Go to Google Cloud Console
# 3. Delete old OAuth client ID
# 4. Create NEW OAuth client ID
#    - Type: Desktop app
#    - Name: Cortex-R
# 5. Download JSON
# 6. Save it
mv ~/Downloads/client_secret_*.json credentials/google_credentials.json

# 7. Restart SSE server
uv run cortex-sse

# 8. Test in Telegram
```

---

## Expected Flow (When Working)

1. You test in Telegram
2. Browser opens to: `http://localhost:XXXX`
3. Google sign-in page appears
4. You choose account
5. Permission screen shows
6. You grant permissions
7. Browser shows: "The authentication flow has completed"
8. You can close the browser
9. Telegram shows success!

---

## Quick Checklist

- [ ] OAuth client type is "Desktop app" (not Web)
- [ ] Downloaded the correct JSON file
- [ ] Saved as `credentials/google_credentials.json`
- [ ] File exists: `ls credentials/google_credentials.json`
- [ ] Restarted SSE server
- [ ] Tested in Telegram

---

## Need More Help?

Check the actual error in SSE server logs. Look for lines like:

```
Error: redirect_uri_mismatch
```

Or:

```
FileNotFoundError: credentials/google_credentials.json
```

This will tell you the exact issue.

---

**Most Common Fix:** Make sure you created "Desktop app" not "Web application"! 🚀
