#!/usr/bin/env python3
"""
Test if MCP server 4 (Google Workspace) can be loaded and lists tools
"""

import sys
import asyncio
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_mcp4():
    """Test MCP server 4"""
    print("Testing MCP Server 4 (Google Workspace)...")
    print("=" * 60)
    
    server_script = "mcp_server_4.py"
    working_dir = Path(__file__).parent
    
    try:
        server_params = StdioServerParameters(
            command=sys.executable,
            args=[server_script],
            cwd=str(working_dir)
        )
        
        print(f"Starting server: {server_script}")
        print(f"Working directory: {working_dir}")
        print()
        
        async with stdio_client(server_params) as (read, write):
            print("✅ Server started")
            
            async with ClientSession(read, write) as session:
                print("✅ Session created")
                
                await session.initialize()
                print("✅ Session initialized")
                
                tools_result = await session.list_tools()
                tools = tools_result.tools
                
                print(f"\n📊 Found {len(tools)} tools:")
                print("-" * 60)
                
                for tool in tools:
                    print(f"  • {tool.name}")
                    if hasattr(tool, 'description'):
                        desc = tool.description[:80] + "..." if len(tool.description) > 80 else tool.description
                        print(f"    {desc}")
                
                print()
                
                # Check for Google tools
                google_tools = [
                    'create_google_sheet',
                    'append_to_sheet',
                    'send_email',
                    'create_sheet_and_email'
                ]
                
                print("🔍 Checking for Google Workspace tools:")
                print("-" * 60)
                
                for tool_name in google_tools:
                    found = any(t.name == tool_name for t in tools)
                    status = "✅" if found else "❌"
                    print(f"  {status} {tool_name}")
                
                print()
                
                if all(any(t.name == tool_name for t in tools) for tool_name in google_tools):
                    print("✅ All Google Workspace tools are available!")
                    return True
                else:
                    print("❌ Some Google Workspace tools are missing")
                    return False
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    result = asyncio.run(test_mcp4())
    sys.exit(0 if result else 1)
