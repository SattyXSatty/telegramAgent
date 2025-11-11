#!/usr/bin/env python3
"""
Test sending email directly to see actual error
"""

import sys
import asyncio
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import json

async def test_email():
    """Test create_sheet_and_email tool with proper input format"""
    print("Testing create_sheet_and_email with correct format...")
    print("=" * 60)
    
    server_script = "mcp_server_4.py"
    working_dir = Path(__file__).parent
    
    try:
        server_params = StdioServerParameters(
            command=sys.executable,
            args=[server_script],
            cwd=str(working_dir)
        )
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # Test with input wrapper (correct format)
                tool_name = "create_sheet_and_email"
                arguments = {
                    "input": {
                        "title": "Test Sheet",
                        "data": [["Question", "Answer"], ["3 + 4", "7"]],
                        "to_email": "satyendra@xplorazzi.com",
                        "subject": "Test from Cortex-R",
                        "body": "This is a test email with Google Sheet"
                    }
                }
                
                print(f"Calling tool: {tool_name}")
                print(f"Arguments: {json.dumps(arguments, indent=2)}")
                print()
                
                try:
                    result = await session.call_tool(tool_name, arguments=arguments)
                    print("✅ Tool call completed!")
                    print()
                    print("Result:")
                    print("-" * 60)
                    
                    # Parse result
                    if hasattr(result, 'content'):
                        for content in result.content:
                            if hasattr(content, 'text'):
                                print(content.text)
                                
                                # Try to parse as JSON
                                try:
                                    result_data = json.loads(content.text)
                                    print()
                                    print("Parsed result:")
                                    print(json.dumps(result_data, indent=2))
                                    
                                    if 'spreadsheet_url' in result_data:
                                        print()
                                        print(f"✅ Sheet URL: {result_data['spreadsheet_url']}")
                                    
                                    if 'message' in result_data:
                                        print(f"✅ Message: {result_data['message']}")
                                        
                                except:
                                    pass
                    else:
                        print(result)
                    
                    print()
                    print("-" * 60)
                    print()
                    print("Check your email at: satyendra@xplorazzi.com")
                    print("Also check spam folder!")
                    
                    return True
                    
                except Exception as e:
                    print(f"❌ Tool call failed: {e}")
                    import traceback
                    traceback.print_exc()
                    return False
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    print("This will:")
    print("1. Create a Google Sheet")
    print("2. Email it to satyendra@xplorazzi.com")
    print()
    input("Press Enter to continue...")
    print()
    
    result = asyncio.run(test_email())
    sys.exit(0 if result else 1)
