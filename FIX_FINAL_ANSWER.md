# Fix: Agent Not Returning Final Answer

## Problem

The agent was reaching max steps without returning a final answer, even when it had found the information.

## Root Cause

Two issues were found:

1. **Hardcoded step limit in prompt:** The decision prompt said "You have 3 attempts" even when max_steps was set to 5 or higher.

2. **Weak final answer trigger:** The prompt wasn't forceful enough about returning FINAL_ANSWER when information was found.

## What Was Fixed

### 1. Dynamic Step Limit

**Before:**
```python
- ⏳ You have 3 attempts. Final attempt must end with FINAL_ANSWER.
```

**After:**
```python
- ⏳ You have {max_steps} attempts. If this is step {step_num} and you have the answer, return FINAL_ANSWER now.
- 🎯 If step {step_num} >= {max_steps - 1}, you MUST return FINAL_ANSWER with whatever information you have.
```

Now the prompt uses the actual max_steps value and forces a final answer on the last step.

### 2. Stronger Final Answer Trigger

**Before:**
```python
- 🔁 Analyze that whether you have already got a good factual result from a tool, do NOT search again — summarize and respond with FINAL_ANSWER.
```

**After:**
```python
- 🔁 **CRITICAL:** If you have already received a good factual result from a tool that answers the question, do NOT search again — immediately respond with FINAL_ANSWER containing that information.
```

Added emphasis and clearer instructions.

### 3. Improved Post-Tool Query

**Before:**
```python
If this fully answers the task, return:
FINAL_ANSWER: your answer

Otherwise, return the next FUNCTION_CALL.
```

**After:**
```python
CRITICAL DECISION:
- If this result contains the answer to the user's question, you MUST return: FINAL_ANSWER: [the actual answer from the result]
- Only call another tool if the result is incomplete or doesn't answer the question
- Do NOT search again if you already have the answer

If this fully answers the task, return:
FINAL_ANSWER: [extract and provide the specific answer]

Otherwise, return the next FUNCTION_CALL.
```

Much more explicit about when to return final answer.

## How to Apply

### 1. Restart SSE Server

**Important:** Changes only take effect after restart!

```bash
# In SSE server terminal, press Ctrl+C

# Then restart:
uv run cortex-sse
```

### 2. Test Your Query

Try your query again in Telegram:
```
What is the price of Anmol Singh's DLF apartment?
```

The agent should now:
1. Search for the information
2. Find it in the documents
3. **Immediately return the answer** instead of searching again
4. Complete in 2-3 steps instead of hitting max steps

## Expected Behavior

### Before Fix
```
Step 1: Search for "Anmol Singh DLF"
Step 2: Search for "apartment price"
Step 3: Search again (unnecessary)
Step 4: Search again (unnecessary)
Step 5: Max steps reached ❌
```

### After Fix
```
Step 1: Search for "Anmol Singh DLF apartment price"
Step 2: Found result: "Rs. 42.94 Crore"
Step 3: Return FINAL_ANSWER: Rs. 42.94 Crore ✅
```

## Verification

Check the SSE server logs after testing:

**Good (should see):**
```
[loop] Step 1 of 5
[perception] Intent: find apartment price
[action] search_documents → [result with price]
[plan] FINAL_ANSWER: Rs. 42.94 Crore
```

**Bad (should NOT see):**
```
[loop] Step 1 of 5
[loop] Step 2 of 5
[loop] Step 3 of 5
[loop] Step 4 of 5
[loop] Step 5 of 5
[agent] Session failed: [no result - max steps reached]
```

## Additional Improvements

The fix also includes:

1. **Force final answer on last step:** If the agent reaches the last step, it MUST return a final answer with whatever information it has.

2. **Better memory context:** The agent now better understands when it has already found the answer in previous steps.

3. **Clearer instructions:** All prompts now use stronger language (MUST, CRITICAL, etc.) to guide the LLM.

## Testing Different Query Types

After restarting, test these to verify the fix:

### Document Search Queries
```
What is the price of Anmol Singh's DLF apartment?
What is the relationship between Gensol and Go-Auto?
What do you know about Don Tapscott?
```

Should complete in 2-3 steps.

### Math Queries
```
What is 5 + 3?
Calculate the square root of 256
```

Should complete in 1-2 steps.

### Complex Queries
```
Find ASCII values of INDIA and sum their exponentials
```

Should complete in 3-4 steps.

## If Still Having Issues

If the agent still reaches max steps:

1. **Check the logs** - Look for what it's doing in each step
2. **Increase max_steps** - Try 7 or 10 for very complex queries
3. **Simplify the query** - Break it into smaller questions
4. **Check document quality** - Make sure the information is clearly stated in your documents

## Files Modified

- `modules/decision.py` - Fixed hardcoded step limit and strengthened prompts
- `core/loop.py` - Improved post-tool query instructions

## Rollback (if needed)

If this causes issues, you can revert by:

```bash
git checkout modules/decision.py core/loop.py
```

Or manually restore the original prompts.

---

**Done!** Restart the SSE server and test. The agent should now properly return final answers. 🚀
