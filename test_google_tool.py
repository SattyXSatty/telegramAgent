#!/usr/bin/env python3
"""
Test the create_sheet_and_email tool directly
"""

import sys
import asyncio
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_tool():
    """Test create_sheet_and_email tool"""
    print("Testing create_sheet_and_email tool...")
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
                
                # Test parameters
                tool_name = "create_sheet_and_email"
                arguments = {
                    "title": "Test Sheet",
                    "data": [["Question", "Answer"], ["Test", "123"]],
                    "to_email": "test@example.com",
                    "subject": "Test Subject",
                    "body": "Test body"
                }
                
                print(f"Calling tool: {tool_name}")
                print(f"Arguments: {arguments}")
                print()
                
                try:
                    result = await session.call_tool(tool_name, arguments=arguments)
                    print("✅ Tool call successful!")
                    print(f"Result: {result}")
                except Exception as e:
                    print(f"❌ Tool call failed: {e}")
                    import traceback
                    traceback.print_exc()
                    return False
                
                return True
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    result = asyncio.run(test_tool())
    sys.exit(0 if result else 1)
