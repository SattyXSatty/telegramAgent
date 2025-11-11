#!/usr/bin/env python3
"""
Test script for SSE server without Telegram
"""

import httpx
import json
import asyncio


async def test_sse_query(query: str):
    """Test SSE server with a query"""
    print(f"\n🧪 Testing query: {query}")
    print("=" * 60)
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            async with client.stream(
                "POST",
                "http://localhost:8000/query",
                json={"query": query, "chat_id": "test"}
            ) as response:
                async for line in response.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    
                    data_str = line[6:]
                    if data_str.strip() == "[DONE]":
                        print("\n✅ Query completed")
                        break
                    
                    try:
                        data = json.loads(data_str)
                        event_type = data.get("type")
                        
                        if event_type == "step":
                            print(f"\n🔄 Step {data['step']}: {data['stage']}")
                        
                        elif event_type == "perception":
                            print(f"🧠 Intent: {data.get('intent')}")
                            print(f"   Tool hint: {data.get('tool_hint')}")
                        
                        elif event_type == "tool_call":
                            print(f"⚙️  Tool: {data.get('tool_name')}")
                            print(f"   Args: {data.get('arguments')}")
                        
                        elif event_type == "tool_result":
                            result = data.get('result', '')[:200]
                            print(f"✅ Result: {result}...")
                        
                        elif event_type == "final_answer":
                            print(f"\n💡 Final Answer:")
                            print(f"   {data.get('answer')}")
                        
                        elif event_type == "error":
                            print(f"❌ Error: {data.get('message')}")
                    
                    except json.JSONDecodeError as e:
                        print(f"⚠️  JSON decode error: {e}")
                        continue
        
        except httpx.TimeoutException:
            print("⏱️  Request timed out")
        except Exception as e:
            print(f"❌ Error: {e}")


async def test_health():
    """Test health endpoint"""
    print("\n🏥 Testing health endpoint...")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get("http://localhost:8000/health")
            data = response.json()
            print(f"✅ Health: {data}")
        except Exception as e:
            print(f"❌ Health check failed: {e}")


async def main():
    """Run tests"""
    print("🧪 SSE Server Test Suite")
    print("=" * 60)
    
    # Test health
    await test_health()
    
    # Test queries
    test_queries = [
        "What is 5 + 3?",
        "Find ASCII values of INDIA",
        "What is the square root of 49?",
    ]
    
    for query in test_queries:
        await test_sse_query(query)
        await asyncio.sleep(2)
    
    print("\n" + "=" * 60)
    print("✅ All tests completed")


if __name__ == "__main__":
    asyncio.run(main())
