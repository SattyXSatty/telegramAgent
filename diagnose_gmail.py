#!/usr/bin/env python3
"""
Diagnose Gmail API issues
"""

import pickle
from pathlib import Path

print("🔍 Gmail API Diagnostics")
print("=" * 60)
print()

# Check token file
token_file = Path("credentials/token.pickle")

if not token_file.exists():
    print("❌ Token file not found")
    print("   Run authentication first")
    exit(1)

print("✅ Token file exists")
print()

# Load and inspect token
try:
    with open(token_file, 'rb') as token:
        creds = pickle.load(token)
    
    print("Token Information:")
    print("-" * 60)
    
    # Check scopes
    if hasattr(creds, 'scopes'):
        print(f"Scopes: {creds.scopes}")
        print()
        
        required_scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/gmail.send'
        ]
        
        print("Checking required scopes:")
        for scope in required_scopes:
            if scope in creds.scopes:
                print(f"  ✅ {scope}")
            else:
                print(f"  ❌ {scope} - MISSING!")
        print()
    
    # Check if valid
    if creds.valid:
        print("✅ Token is valid")
    elif creds.expired:
        print("⚠️  Token is expired (will auto-refresh)")
    else:
        print("❌ Token is invalid")
    
    print()
    
    # Try to use Gmail API
    print("Testing Gmail API...")
    print("-" * 60)
    
    try:
        from googleapiclient.discovery import build
        
        service = build('gmail', 'v1', credentials=creds)
        
        # Try to get profile (doesn't send email, just tests API)
        profile = service.users().getProfile(userId='me').execute()
        
        print(f"✅ Gmail API works!")
        print(f"   Email: {profile.get('emailAddress')}")
        print(f"   Messages: {profile.get('messagesTotal')}")
        print()
        
    except Exception as e:
        print(f"❌ Gmail API error: {e}")
        print()
        print("Common fixes:")
        print("1. Enable Gmail API in Google Cloud Console")
        print("2. Delete token and re-authenticate:")
        print("   rm credentials/token.pickle")
        print("3. Make sure to grant Gmail permissions")
        print()
        
        import traceback
        traceback.print_exc()

except Exception as e:
    print(f"❌ Error reading token: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
