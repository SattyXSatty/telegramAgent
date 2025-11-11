#!/usr/bin/env python3
"""
Test Gmail SMTP authentication
Run this to verify your Gmail App Password is working
"""

import smtplib
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env
env_path = Path('.env')
load_dotenv(env_path)

gmail_address = os.environ.get('GMAIL_ADDRESS')
gmail_password = os.environ.get('GMAIL_APP_PASSWORD')

print("=" * 60)
print("Gmail SMTP Test")
print("=" * 60)
print(f"GMAIL_ADDRESS: {gmail_address}")
print(f"GMAIL_APP_PASSWORD: {'*' * len(gmail_password) if gmail_password else 'NOT SET'}")
print()

if not gmail_address or not gmail_password:
    print("❌ ERROR: Gmail credentials not found in .env file")
    print("\nMake sure your .env file contains:")
    print("GMAIL_ADDRESS=your-email@gmail.com")
    print("GMAIL_APP_PASSWORD=your-16-char-password")
    exit(1)

print("Testing SMTP connection...")
try:
    # Connect to Gmail SMTP
    server = smtplib.SMTP('smtp.gmail.com', 587)
    print("✅ Connected to smtp.gmail.com:587")
    
    server.starttls()
    print("✅ TLS started")
    
    server.login(gmail_address, gmail_password)
    print("✅ Authentication successful!")
    
    # Try sending a test email to yourself
    msg = MIMEText("This is a test email from your MCP server.")
    msg['To'] = gmail_address
    msg['From'] = gmail_address
    msg['Subject'] = "MCP Server Test Email"
    
    server.send_message(msg)
    print(f"✅ Test email sent to {gmail_address}")
    
    server.quit()
    print("\n" + "=" * 60)
    print("SUCCESS! Gmail SMTP is working correctly.")
    print("=" * 60)
    
except smtplib.SMTPAuthenticationError as e:
    print(f"\n❌ AUTHENTICATION FAILED: {e}")
    print("\nPossible issues:")
    print("1. App Password is incorrect or expired")
    print("2. 2FA is not enabled on your Gmail account")
    print("3. Wrong Gmail account")
    print("\nTo fix:")
    print("1. Go to https://myaccount.google.com/security")
    print("2. Enable 2-Step Verification if not already enabled")
    print("3. Go to https://myaccount.google.com/apppasswords")
    print("4. Generate a NEW app password")
    print("5. Update .env file with the new password (remove spaces)")
    print("6. Run this test again")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
