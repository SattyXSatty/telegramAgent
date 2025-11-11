# Fix: "Max Steps Reached" Issue

## Problem

You're seeing: `[no result - max steps reached]`

This means the agent ran out of reasoning steps before completing the task.

## Quick Fix

### 1. Edit Configuration

```bash
nano config/profiles.yaml
```

Change:
```yaml
strategy:
  max_steps: 3  # Too low for complex queries
```

To:
```yaml
strategy:
  max_steps: 5  # Better for document searches
```

Or for very complex queries:
```yaml
strategy:
  max_steps: 7  # Even more thorough
```

### 2. Restart SSE Server

**Important:** Configuration changes only take effect after restart!

```bash
# In SSE server terminal, press Ctrl+C to stop

# Then restart:
uv run cortex-sse
```

### 3. Test Again

Try your query again in Telegram. It should now complete successfully.

---

## Understanding Max Steps

Each "step" is one reasoning iteration:

**Example query:** "What is the price of Anmol Singh's DLF apartment?"

**Step 1:** Perception - Understand the query
**Step 2:** Search documents for "Anmol Singh DLF"
**Step 3:** Search documents for "apartment price"
**Step 4:** Analyze results
**Step 5:** Return final answer

With `max_steps: 3`, the agent stops at Step 3 before finding the answer.

---

## Recommended Settings

| Query Type | Recommended max_steps |
|------------|----------------------|
| Simple math | 3 |
| Basic operations | 3 |
| Single document search | 5 |
| Complex document search | 7 |
| Multi-step reasoning | 7-10 |
| Very complex tasks | 10-15 |

---

## Your Current Issue

Your query: "Anmol Singh DLF apartment price"

This requires:
1. Search for "Anmol Singh"
2. Search for "DLF apartment"
3. Search for "price"
4. Combine results
5. Return answer

**Minimum needed:** 5 steps
**Your setting was:** 3 steps ❌
**New setting:** 5 steps ✅

---

## Verification

After restarting, check the logs:

```
[loop] Step 1 of 5  ← Should show new max
[loop] Step 2 of 5
...
```

---

## Trade-offs

**More steps:**
- ✅ Can handle complex queries
- ✅ More thorough
- ❌ Slower
- ❌ Uses more API calls

**Fewer steps:**
- ✅ Faster
- ✅ Cheaper (fewer API calls)
- ❌ May not complete complex tasks

---

## Quick Commands

```bash
# Edit config
nano config/profiles.yaml

# Restart SSE server
# Press Ctrl+C in SSE terminal, then:
uv run cortex-sse

# Test
# Send query in Telegram
```

---

## Still Having Issues?

If increasing max_steps doesn't help:

1. **Check the logs** - Look for actual errors
2. **Try simpler query** - Break down the question
3. **Check document exists** - Make sure the info is in your documents
4. **See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)**

---

**Done!** Your agent should now handle complex queries better. 🚀
