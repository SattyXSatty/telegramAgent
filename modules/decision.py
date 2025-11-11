from typing import List, Optional
from modules.perception import PerceptionResult
from modules.memory import MemoryItem
from modules.model_manager import ModelManager
from dotenv import load_dotenv
from google import genai
import os
import asyncio

# Optional: import logger if available
try:
    from agent import log
except ImportError:
    import datetime
    def log(stage: str, msg: str):
        now = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"[{now}] [{stage}] {msg}")

model = ModelManager()


async def generate_plan(
    perception: PerceptionResult,
    memory_items: List[MemoryItem],
    tool_descriptions: Optional[str] = None,
    step_num: int = 1,
    max_steps: int = 3
) -> str:
    """Generates the next step plan for the agent: either tool usage or final answer."""

    memory_texts = "\n".join(f"- {m.text}" for m in memory_items) or "None"
    tool_context = f"\nYou have access to the following tools:\n{tool_descriptions}" if tool_descriptions else ""

    prompt = f"""
You are a reasoning-driven AI agent with access to tools and memory.
Your job is to solve the user's request step-by-step by reasoning through the problem, selecting a tool if needed, and continuing until the FINAL_ANSWER is produced.

Respond in **exactly one line** using one of the following formats:

- FUNCTION_CALL: tool_name|param1=value1|param2=value2
- FINAL_ANSWER: [your final result] *(Not description, but actual final answer)

🧠 Context:
- Step: {step_num} of {max_steps}
- Memory: 
{memory_texts}
{tool_context}

🎯 Input Summary:
- User input: "{perception.user_input}"
- Intent: {perception.intent}
- Entities: {', '.join(perception.entities)}
- Tool hint: {perception.tool_hint or 'None'}

✅ Examples:
- FUNCTION_CALL: add|a=5|b=3
- FUNCTION_CALL: strings_to_chars_to_int|input.string=INDIA
- FUNCTION_CALL: int_list_to_exponential_sum|input.int_list=[73,78,68,73,65]
- FINAL_ANSWER: [42] → Always mention final answer to the query, not that some other description.

✅ Examples:
- User asks: "What’s the relationship between Cricket and Sachin Tendulkar"
  - FUNCTION_CALL: search_documents|query="relationship between Cricket and Sachin Tendulkar"
  - [receives a detailed document]
  - FINAL_ANSWER: [Sachin Tendulkar is widely regarded as the "God of Cricket" due to his exceptional skills, longevity, and impact on the sport in India. He is the leading run-scorer in both Test and ODI cricket, and the first to score 100 centuries in international cricket. His influence extends beyond his statistics, as he is seen as a symbol of passion, perseverance, and a national icon. ]

✅ Google Sheets & Email Examples:
- User asks: "Send the sum of 3 and 4 to user@example.com with answer in a Google sheet"
  - Step 1: FUNCTION_CALL: add|a=3|b=4 → Result: 7
  - Step 2: FUNCTION_CALL: create_sheet_and_email|title="Calculation Result"|data=[["Question","Answer"],["3 + 4","7"]]|to_email="user@example.com"|subject="Your Result"|body="Here is your calculation"
  - FINAL_ANSWER: [Calculated 3 + 4 = 7, created Google Sheet, and emailed to user@example.com]

---

📏 IMPORTANT Rules:

- 🚫 Do NOT invent tools. Use only the tools listed above. Tool description has useage pattern, only use that.
- 📄 If the question may relate to public/factual knowledge (like companies, people, places), use the `search_documents` tool to look for the answer.
- 🧮 If the question is mathematical, use the appropriate math tool.
- 📊 **GOOGLE SHEETS & EMAIL:** If the user asks to "send", "email", "create sheet", or "share" results, use `create_sheet_and_email` tool with the data.
- 🔁 **CRITICAL:** If you have already received a good factual result from a tool that answers the question, do NOT search again — immediately respond with FINAL_ANSWER containing that information.
- 📧 **MULTI-STEP TASKS:** If the user wants you to (1) calculate/find something AND (2) create a sheet/email it, you MUST do BOTH steps. First get the answer, then use `create_sheet_and_email`. DO NOT return FINAL_ANSWER until you've done both steps.
- 🚨 **CRITICAL:** If the user mentions "email", "send", "create sheet", or "share" in their request, you MUST call the appropriate Google tool. Do NOT just say you did it - actually call the tool!
- ❌ NEVER repeat tool calls with the same parameters unless the result was empty. When searching rely on first response from tools, as that is the best response probably.
- ❌ NEVER output explanation text — only structured FUNCTION_CALL or FINAL_ANSWER.
- ✅ Use nested keys like `input.string` or `input.int_list`, and square brackets for lists.
- 💡 If no tool fits or you're unsure, end with: FINAL_ANSWER: [unknown]
- ⏳ You have {max_steps} attempts. If this is step {step_num} and you have the answer, return FINAL_ANSWER now.
- 🎯 **If step {step_num} >= {max_steps - 1}, you MUST return FINAL_ANSWER with whatever information you have.**
"""



    try:
        raw = (await model.generate_text(prompt)).strip()
        log("plan", f"LLM output: {raw}")

        for line in raw.splitlines():
            if line.strip().startswith("FUNCTION_CALL:") or line.strip().startswith("FINAL_ANSWER:"):
                return line.strip()

        return "FINAL_ANSWER: [unknown]"

    except Exception as e:
        log("plan", f"⚠️ Planning failed: {e}")
        return "FINAL_ANSWER: [unknown]"

