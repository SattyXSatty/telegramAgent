"""
MCP Server 4: Google Workspace Integration
Provides tools for Google Sheets and Gmail
"""

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel
from typing import Optional, List
import sys
import os
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✅ MCP Server: Loaded .env from {env_path}")
        # Debug: Check if variables are loaded
        if os.environ.get('GMAIL_ADDRESS'):
            print(f"✅ GMAIL_ADDRESS loaded: {os.environ.get('GMAIL_ADDRESS')}")
        if os.environ.get('GMAIL_APP_PASSWORD'):
            print(f"✅ GMAIL_APP_PASSWORD loaded: {'*' * len(os.environ.get('GMAIL_APP_PASSWORD', ''))}")
    else:
        print(f"⚠️  .env file not found at {env_path}")
except ImportError:
    print("⚠️  python-dotenv not installed. Run: uv pip install python-dotenv")

# Google API imports
try:
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    import base64
    import pickle
    GOOGLE_AVAILABLE = True
except ImportError as e:
    print(f"WARNING: Google API libraries not available: {e}")
    print("Install with: uv pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")
    GOOGLE_AVAILABLE = False

# Scopes for Google APIs
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.readonly'  # Needed to get user's email address
]

mcp = FastMCP("Google Workspace")

# Path for credentials
ROOT = Path(__file__).parent
CREDENTIALS_FILE = ROOT / "credentials" / "google_credentials.json"
TOKEN_FILE = ROOT / "credentials" / "token.pickle"


def get_google_credentials():
    """Get or refresh Google API credentials"""
    creds = None
    
    # Load existing token
    if TOKEN_FILE.exists():
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)
    
    # Refresh or get new credentials
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                raise FileNotFoundError(
                    f"Google credentials not found at {CREDENTIALS_FILE}\n"
                    "Please download credentials from Google Cloud Console:\n"
                    "1. Go to https://console.cloud.google.com/\n"
                    "2. Create a project and enable Google Sheets & Gmail APIs\n"
                    "3. Create OAuth 2.0 credentials\n"
                    "4. Download and save as credentials/google_credentials.json"
                )
            
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )
            creds = flow.run_local_server(port=0)
        
        # Save credentials
        TOKEN_FILE.parent.mkdir(exist_ok=True)
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)
    
    return creds


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class CreateSheetInput(BaseModel):
    title: str
    data: List[List[str]]  # 2D array of data


class CreateSheetOutput(BaseModel):
    spreadsheet_id: str
    spreadsheet_url: str
    message: str


class AppendSheetInput(BaseModel):
    spreadsheet_id: str
    range: str  # e.g., "Sheet1!A1:B2"
    data: List[List[str]]


class AppendSheetOutput(BaseModel):
    updated_range: str
    updated_rows: int
    message: str


class SendEmailInput(BaseModel):
    to: str
    subject: str
    body: str
    spreadsheet_url: Optional[str] = None


class SendEmailOutput(BaseModel):
    message_id: str
    message: str


# Removed CreateAndEmailSheetInput/Output - use separate tools instead


# ============================================================================
# GOOGLE SHEETS TOOLS
# ============================================================================

@mcp.tool()
def create_google_sheet(input: CreateSheetInput) -> CreateSheetOutput:
    """
    Create a new Google Sheet with data.
    Usage: create_google_sheet|input={"title":"My Results","data":[["Name","Value"],["Result","42"]]}
    """
    print(f"CALLED: create_google_sheet(title={input.title})")
    
    if not GOOGLE_AVAILABLE:
        return CreateSheetOutput(
            spreadsheet_id="",
            spreadsheet_url="",
            message="Error: Google API libraries not installed. Run: uv pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib"
        )
    
    try:
        creds = get_google_credentials()
        service = build('sheets', 'v4', credentials=creds)
        
        # Create spreadsheet
        spreadsheet = {
            'properties': {
                'title': input.title
            }
        }
        
        spreadsheet = service.spreadsheets().create(
            body=spreadsheet,
            fields='spreadsheetId,spreadsheetUrl'
        ).execute()
        
        spreadsheet_id = spreadsheet.get('spreadsheetId')
        spreadsheet_url = spreadsheet.get('spreadsheetUrl')
        
        # Add data if provided
        if input.data:
            body = {
                'values': input.data
            }
            service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range='Sheet1!A1',
                valueInputOption='RAW',
                body=body
            ).execute()
        
        return CreateSheetOutput(
            spreadsheet_id=spreadsheet_id,
            spreadsheet_url=spreadsheet_url,
            message=f"Created spreadsheet: {input.title}"
        )
    
    except Exception as e:
        return CreateSheetOutput(
            spreadsheet_id="",
            spreadsheet_url="",
            message=f"Error creating sheet: {str(e)}"
        )


@mcp.tool()
def append_to_sheet(input: AppendSheetInput) -> AppendSheetOutput:
    """
    Append data to an existing Google Sheet.
    Usage: append_to_sheet|spreadsheet_id="abc123"|range="Sheet1!A1"|data=[["New", "Data"]]
    """
    print(f"CALLED: append_to_sheet(spreadsheet_id={input.spreadsheet_id})")
    
    try:
        creds = get_google_credentials()
        service = build('sheets', 'v4', credentials=creds)
        
        body = {
            'values': input.data
        }
        
        result = service.spreadsheets().values().append(
            spreadsheetId=input.spreadsheet_id,
            range=input.range,
            valueInputOption='RAW',
            body=body
        ).execute()
        
        return AppendSheetOutput(
            updated_range=result.get('updates', {}).get('updatedRange', ''),
            updated_rows=result.get('updates', {}).get('updatedRows', 0),
            message="Data appended successfully"
        )
    
    except Exception as e:
        return AppendSheetOutput(
            updated_range="",
            updated_rows=0,
            message=f"Error appending data: {str(e)}"
        )


# ============================================================================
# GMAIL TOOLS
# ============================================================================

@mcp.tool()
def send_email(input: SendEmailInput) -> SendEmailOutput:
    """
    Send an email via Gmail using SMTP with App Password.
    Usage: send_email|input={"to":"user@example.com","subject":"Results","body":"Here are the results","spreadsheet_url":"https://..."}
    
    SETUP REQUIRED:
    1. Enable 2FA on your Gmail account
    2. Generate App Password: https://myaccount.google.com/apppasswords
    3. Set environment variables:
       export GMAIL_ADDRESS="your-email@gmail.com"
       export GMAIL_APP_PASSWORD="your-16-char-app-password"
    """
    print(f"CALLED: send_email(to={input.to})")
    
    try:
        # Get Gmail credentials from environment
        gmail_address = os.environ.get('GMAIL_ADDRESS')
        gmail_password = os.environ.get('GMAIL_APP_PASSWORD')
        
        # Debug output
        print(f"DEBUG: GMAIL_ADDRESS = {gmail_address}")
        print(f"DEBUG: GMAIL_APP_PASSWORD = {'*' * len(gmail_password) if gmail_password else 'None'}")
        print(f"DEBUG: All env vars with GMAIL: {[k for k in os.environ.keys() if 'GMAIL' in k]}")
        
        if not gmail_address or not gmail_password:
            return SendEmailOutput(
                message_id="",
                message=f"ERROR: Gmail credentials not configured. GMAIL_ADDRESS={gmail_address}, GMAIL_APP_PASSWORD={'set' if gmail_password else 'not set'}. Check .env file and restart server."
            )
        
        # Build email body
        email_body = input.body
        if input.spreadsheet_url:
            email_body += f"\n\nView the spreadsheet here:\n{input.spreadsheet_url}"
        
        # Use SMTP with App Password (the only method that works reliably)
        import smtplib
        from email.mime.text import MIMEText
        
        msg = MIMEText(email_body)
        msg['To'] = input.to
        msg['From'] = gmail_address
        msg['Subject'] = input.subject
        
        # Connect to Gmail SMTP
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(gmail_address, gmail_password)
        
        # Send email
        server.send_message(msg)
        server.quit()
        
        print(f"✅ Email sent via SMTP to {input.to}")
        
        return SendEmailOutput(
            message_id="smtp_success",
            message=f"Email sent successfully to {input.to}"
        )
    
    except Exception as e:
        error_msg = f"Error sending email: {str(e)}"
        print(f"ERROR: {error_msg}")
        import traceback
        traceback.print_exc()
        return SendEmailOutput(
            message_id="",
            message=error_msg
        )


# ============================================================================
# NOTE: Use create_google_sheet and send_email separately
# This gives the agent more flexibility to handle each step independently
# ============================================================================


# ============================================================================
# RESOURCES
# ============================================================================

@mcp.resource("google://sheets/info")
def get_sheets_info() -> str:
    """Get information about Google Sheets integration"""
    return """
Google Sheets Integration:
- Create new spreadsheets
- Append data to existing sheets
- Share sheets via email

Available tools:
- create_google_sheet: Create a new spreadsheet
- append_to_sheet: Add data to existing sheet
- send_email: Send email with sheet link
- create_sheet_and_email: Create sheet and email in one step
"""


@mcp.resource("google://gmail/info")
def get_gmail_info() -> str:
    """Get information about Gmail integration"""
    return """
Gmail Integration:
- Send emails via Gmail API
- Include spreadsheet links in emails
- Plain text email support

Available tools:
- send_email: Send an email
- create_sheet_and_email: Create sheet and email together
"""


if __name__ == "__main__":
    print("mcp_server_4.py starting (Google Workspace)")
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()  # Run without transport for dev server
    else:
        mcp.run(transport="stdio")  # Run with stdio for direct execution
        print("\nShutting down...")
