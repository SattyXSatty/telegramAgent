import asyncio
import json
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager
import yaml
from core.loop import AgentLoop
from core.session import MultiMCP
from typing import AsyncGenerator
import sys
from datetime import datetime
import os
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✅ Loaded environment variables from {env_path}")
except ImportError:
    print("⚠️  python-dotenv not installed. Install with: uv pip install python-dotenv")
    print("    Environment variables from .env file will not be loaded.")

app = FastAPI()

# Global MCP instance
multi_mcp = None


def log(stage: str, msg: str):
    """Simple timestamped console logger."""
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] [{stage}] {msg}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize MCP servers on startup"""
    global multi_mcp
    
    log("startup", "Initializing MCP servers...")
    
    # Load MCP server configs
    with open("config/profiles.yaml", "r") as f:
        profile = yaml.safe_load(f)
        mcp_servers = profile.get("mcp_servers", [])
    
    multi_mcp = MultiMCP(server_configs=mcp_servers)
    await multi_mcp.initialize()
    
    log("startup", "MCP servers initialized successfully")
    
    yield
    
    # Cleanup
    log("shutdown", "Shutting down MCP servers...")
    await multi_mcp.shutdown()


app = FastAPI(lifespan=lifespan)


async def stream_agent_response(user_query: str, chat_id: str) -> AsyncGenerator[str, None]:
    """Stream agent execution events as SSE"""
    
    try:
        # Create agent instance
        agent = AgentLoop(
            user_input=user_query,
            dispatcher=multi_mcp
        )
        
        # Stream execution
        max_steps = agent.context.agent_profile.max_steps
        query = user_query
        
        for step in range(max_steps):
            agent.context.step = step
            
            # Send step event
            yield f"data: {json.dumps({'type': 'step', 'step': step + 1, 'stage': 'perception'})}\n\n"
            
            # Import here to avoid circular imports
            from modules.perception import extract_perception
            from modules.action import parse_function_call
            from modules.memory import MemoryItem
            from core.strategy import decide_next_action
            
            # Perception
            perception_raw = await extract_perception(query)
            
            # Handle string responses
            if isinstance(perception_raw, str):
                pr_str = perception_raw.strip()
                
                if pr_str.startswith("FINAL_ANSWER:"):
                    agent.context.final_answer = pr_str
                    final_text = pr_str.replace("FINAL_ANSWER:", "").strip()
                    yield f"data: {json.dumps({'type': 'final_answer', 'answer': final_text})}\n\n"
                    yield "data: [DONE]\n\n"
                    return
                
                if "Your last tool produced this result" in pr_str or "Original user task:" in pr_str:
                    yield f"data: {json.dumps({'type': 'error', 'message': 'LLM echoed prompt'})}\n\n"
                    yield "data: [DONE]\n\n"
                    return
                
                try:
                    perception_raw = json.loads(pr_str)
                except json.JSONDecodeError:
                    yield f"data: {json.dumps({'type': 'error', 'message': 'Invalid perception response'})}\n\n"
                    yield "data: [DONE]\n\n"
                    return
            
            # Parse perception
            from modules.perception import PerceptionResult
            if isinstance(perception_raw, PerceptionResult):
                perception = perception_raw
            else:
                try:
                    if isinstance(perception_raw, str):
                        perception_raw = json.loads(perception_raw)
                    perception = PerceptionResult(**perception_raw)
                except Exception as e:
                    yield f"data: {json.dumps({'type': 'error', 'message': f'Perception failed: {str(e)}'})}\n\n"
                    yield "data: [DONE]\n\n"
                    return
            
            # Send perception event
            yield f"data: {json.dumps({'type': 'perception', 'intent': perception.intent, 'tool_hint': perception.tool_hint})}\n\n"
            
            # Memory retrieval
            retrieved = agent.context.memory.retrieve(
                query=query,
                top_k=agent.context.agent_profile.memory_config["top_k"],
                type_filter=agent.context.agent_profile.memory_config.get("type_filter", None),
                session_filter=agent.context.session_id
            )
            
            # Planning
            yield f"data: {json.dumps({'type': 'step', 'step': step + 1, 'stage': 'planning'})}\n\n"
            
            plan = await decide_next_action(
                context=agent.context,
                perception=perception,
                memory_items=retrieved,
                all_tools=agent.tools
            )
            
            if "FINAL_ANSWER:" in plan:
                final_lines = [line for line in plan.splitlines() if line.strip().startswith("FINAL_ANSWER:")]
                if final_lines:
                    agent.context.final_answer = final_lines[-1].strip()
                else:
                    agent.context.final_answer = "FINAL_ANSWER: [result found, but could not extract]"
                
                final_text = agent.context.final_answer.replace("FINAL_ANSWER:", "").strip()
                yield f"data: {json.dumps({'type': 'final_answer', 'answer': final_text})}\n\n"
                yield "data: [DONE]\n\n"
                return
            
            # Tool execution
            try:
                tool_name, arguments = parse_function_call(plan)
                
                yield f"data: {json.dumps({'type': 'tool_call', 'tool_name': tool_name, 'arguments': str(arguments)})}\n\n"
                
                # Check if tool expects input wrapper
                if agent.tool_expects_input(tool_name):
                    tool_input = {'input': arguments} if not (isinstance(arguments, dict) and 'input' in arguments) else arguments
                else:
                    tool_input = arguments
                
                response = await multi_mcp.call_tool(tool_name, tool_input)
                
                # Parse response
                raw = getattr(response.content, 'text', str(response.content))
                try:
                    result_obj = json.loads(raw) if raw.strip().startswith("{") else raw
                except json.JSONDecodeError:
                    result_obj = raw
                
                result_str = result_obj.get("markdown") if isinstance(result_obj, dict) else str(result_obj)
                
                yield f"data: {json.dumps({'type': 'tool_result', 'result': result_str[:500]})}\n\n"
                
                # Add to memory
                memory_item = MemoryItem(
                    text=f"{tool_name}({arguments}) → {result_str}",
                    type="tool_output",
                    tool_name=tool_name,
                    user_query=query,
                    tags=[tool_name],
                    session_id=agent.context.session_id
                )
                agent.context.add_memory(memory_item)
                
                # Next query
                query = f"""Original user task: {agent.context.user_input}

Your last tool produced this result:

{result_str}

If this fully answers the task, return:
FINAL_ANSWER: your answer

Otherwise, return the next FUNCTION_CALL."""
            
            except Exception as e:
                yield f"data: {json.dumps({'type': 'error', 'message': f'Tool execution failed: {str(e)}'})}\n\n"
                yield "data: [DONE]\n\n"
                return
        
        # Max steps reached
        final_answer = agent.context.final_answer or "FINAL_ANSWER: [no result - max steps reached]"
        final_text = final_answer.replace("FINAL_ANSWER:", "").strip()
        yield f"data: {json.dumps({'type': 'final_answer', 'answer': final_text})}\n\n"
        yield "data: [DONE]\n\n"
    
    except Exception as e:
        log("error", f"Stream error: {str(e)}")
        yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        yield "data: [DONE]\n\n"


@app.post("/query")
async def query_agent(request: Request):
    """Handle query from Telegram bot and stream response"""
    data = await request.json()
    user_query = data.get("query", "")
    chat_id = data.get("chat_id", "unknown")
    
    log("query", f"Received query from chat {chat_id}: {user_query}")
    
    return StreamingResponse(
        stream_agent_response(user_query, chat_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "mcp_initialized": multi_mcp is not None}


def main():
    """Main entry point for the SSE server"""
    import uvicorn
    log("startup", "Starting SSE server on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
