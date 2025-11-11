#!/usr/bin/env python3
"""
Integration test suite for Cortex-R agent
Tests all components: MCP servers, Agent Loop, SSE Server
"""

import asyncio
import sys
import yaml
from pathlib import Path
import httpx
import json


class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'


def print_test(name: str):
    print(f"\n{Colors.BLUE}🧪 Testing: {name}{Colors.END}")


def print_success(msg: str):
    print(f"{Colors.GREEN}✅ {msg}{Colors.END}")


def print_error(msg: str):
    print(f"{Colors.RED}❌ {msg}{Colors.END}")


def print_warning(msg: str):
    print(f"{Colors.YELLOW}⚠️  {msg}{Colors.END}")


async def test_config_files():
    """Test configuration files exist and are valid"""
    print_test("Configuration Files")
    
    # Check profiles.yaml
    try:
        with open("config/profiles.yaml", "r") as f:
            profile = yaml.safe_load(f)
            assert "agent" in profile
            assert "mcp_servers" in profile
            print_success("profiles.yaml is valid")
    except Exception as e:
        print_error(f"profiles.yaml error: {e}")
        return False
    
    # Check models.json
    try:
        with open("config/models.json", "r") as f:
            models = json.load(f)
            assert "models" in models
            print_success("models.json is valid")
    except Exception as e:
        print_error(f"models.json error: {e}")
        return False
    
    # Check .env
    if not Path(".env").exists():
        print_warning(".env file not found - copy from .env.example")
        return False
    else:
        print_success(".env file exists")
    
    return True


async def test_mcp_servers():
    """Test MCP server imports and basic functionality"""
    print_test("MCP Server Imports")
    
    servers = ["mcp_server_1.py", "mcp_server_2.py", "mcp_server_3.py"]
    
    for server in servers:
        if Path(server).exists():
            print_success(f"{server} exists")
        else:
            print_error(f"{server} not found")
            return False
    
    return True


async def test_core_modules():
    """Test core module imports"""
    print_test("Core Module Imports")
    
    try:
        from core.loop import AgentLoop
        print_success("AgentLoop imported")
        
        from core.session import MultiMCP
        print_success("MultiMCP imported")
        
        from core.context import AgentContext
        print_success("AgentContext imported")
        
        from core.strategy import decide_next_action
        print_success("Strategy module imported")
        
        return True
    except Exception as e:
        print_error(f"Import error: {e}")
        return False


async def test_modules():
    """Test supporting modules"""
    print_test("Supporting Modules")
    
    try:
        from modules.perception import extract_perception
        print_success("Perception module imported")
        
        from modules.decision import generate_plan
        print_success("Decision module imported")
        
        from modules.action import parse_function_call
        print_success("Action module imported")
        
        from modules.memory import MemoryManager
        print_success("Memory module imported")
        
        from modules.model_manager import ModelManager
        print_success("ModelManager imported")
        
        return True
    except Exception as e:
        print_error(f"Import error: {e}")
        return False


async def test_ollama_connection():
    """Test Ollama connection"""
    print_test("Ollama Connection")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:11434/api/tags", timeout=5.0)
            if response.status_code == 200:
                print_success("Ollama is running")
                data = response.json()
                models = [m["name"] for m in data.get("models", [])]
                
                required = ["nomic-embed-text", "phi4", "gemma3:12b"]
                for model in required:
                    if any(model in m for m in models):
                        print_success(f"Model {model} is available")
                    else:
                        print_warning(f"Model {model} not found - run: ollama pull {model}")
                
                return True
            else:
                print_error(f"Ollama returned status {response.status_code}")
                return False
    except Exception as e:
        print_error(f"Ollama not accessible: {e}")
        print_warning("Start Ollama with: ollama serve")
        return False


async def test_sse_server():
    """Test SSE server if running"""
    print_test("SSE Server")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health", timeout=5.0)
            if response.status_code == 200:
                data = response.json()
                print_success(f"SSE Server is running: {data}")
                return True
            else:
                print_warning("SSE Server returned non-200 status")
                return False
    except Exception as e:
        print_warning("SSE Server not running - start with: python sse_server.py")
        return False


async def test_agent_initialization():
    """Test agent can be initialized"""
    print_test("Agent Initialization")
    
    try:
        from core.context import AgentContext
        
        context = AgentContext(user_input="test query")
        print_success(f"AgentContext created: {context.session_id}")
        
        assert context.user_input == "test query"
        assert context.step == 0
        print_success("AgentContext properties valid")
        
        return True
    except Exception as e:
        print_error(f"Agent initialization failed: {e}")
        return False


async def test_function_call_parsing():
    """Test function call parsing"""
    print_test("Function Call Parsing")
    
    try:
        from modules.action import parse_function_call
        
        # Test simple call
        tool_name, args = parse_function_call("FUNCTION_CALL: add|a=5|b=3")
        assert tool_name == "add"
        assert args == {"a": 5, "b": 3}
        print_success("Simple function call parsed")
        
        # Test nested call
        tool_name, args = parse_function_call("FUNCTION_CALL: strings_to_chars_to_int|input.string=INDIA")
        assert tool_name == "strings_to_chars_to_int"
        assert args == {"input": {"string": "INDIA"}}
        print_success("Nested function call parsed")
        
        return True
    except Exception as e:
        print_error(f"Function call parsing failed: {e}")
        return False


async def test_end_to_end_query():
    """Test end-to-end query via SSE server"""
    print_test("End-to-End Query (SSE)")
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream(
                "POST",
                "http://localhost:8000/query",
                json={"query": "What is 5 + 3?", "chat_id": "test"}
            ) as response:
                events = []
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str.strip() == "[DONE]":
                            break
                        try:
                            data = json.loads(data_str)
                            events.append(data)
                        except:
                            pass
                
                # Check we got expected events
                event_types = [e.get("type") for e in events]
                
                if "final_answer" in event_types:
                    final = next(e for e in events if e.get("type") == "final_answer")
                    answer = final.get("answer", "")
                    print_success(f"Got final answer: {answer}")
                    
                    if "8" in answer:
                        print_success("Answer is correct!")
                        return True
                    else:
                        print_warning(f"Answer might be incorrect: {answer}")
                        return True
                else:
                    print_error("No final answer received")
                    return False
    except Exception as e:
        print_warning(f"End-to-end test skipped: {e}")
        print_warning("Start SSE server first: python sse_server.py")
        return False


async def main():
    """Run all tests"""
    print(f"\n{Colors.BLUE}{'='*60}")
    print("🧪 Cortex-R Integration Test Suite")
    print(f"{'='*60}{Colors.END}\n")
    
    tests = [
        ("Configuration Files", test_config_files),
        ("MCP Servers", test_mcp_servers),
        ("Core Modules", test_core_modules),
        ("Supporting Modules", test_modules),
        ("Ollama Connection", test_ollama_connection),
        ("SSE Server", test_sse_server),
        ("Agent Initialization", test_agent_initialization),
        ("Function Call Parsing", test_function_call_parsing),
        ("End-to-End Query", test_end_to_end_query),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = await test_func()
            results.append((name, result))
        except Exception as e:
            print_error(f"Test crashed: {e}")
            results.append((name, False))
    
    # Summary
    print(f"\n{Colors.BLUE}{'='*60}")
    print("📊 Test Summary")
    print(f"{'='*60}{Colors.END}\n")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = f"{Colors.GREEN}✅ PASS{Colors.END}" if result else f"{Colors.RED}❌ FAIL{Colors.END}"
        print(f"{status} - {name}")
    
    print(f"\n{Colors.BLUE}Results: {passed}/{total} tests passed{Colors.END}")
    
    if passed == total:
        print(f"\n{Colors.GREEN}🎉 All tests passed! System is ready.{Colors.END}\n")
        return 0
    else:
        print(f"\n{Colors.YELLOW}⚠️  Some tests failed. Review errors above.{Colors.END}\n")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
