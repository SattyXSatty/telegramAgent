# Configuration Tips

## Adjusting Agent Behavior

### Max Steps

The `max_steps` setting in `config/profiles.yaml` controls how many reasoning iterations the agent can perform.

**Current setting:** `max_steps: 5`

**When to adjust:**

- **Simple queries (math, basic operations):** 3 steps is enough
- **Document search queries:** 5-7 steps recommended
- **Complex multi-step reasoning:** 7-10 steps
- **Very complex tasks:** 10-15 steps

**Trade-offs:**
- More steps = More thorough but slower
- Fewer steps = Faster but may not complete complex tasks

**Example:**
```yaml
strategy:
  type: conservative
  max_steps: 7  # Increase for complex queries
```

**After changing, restart SSE server:**
```bash
# Press Ctrl+C in SSE server terminal
# Then restart:
uv run cortex-sse
```

---

## Strategy Types

```yaml
strategy:
  type: conservative  # Options: conservative, retry_once, explore_all
```

**Options:**

1. **conservative** (default)
   - Uses tool hints from perception
   - Faster, more focused
   - Best for: Most queries

2. **retry_once**
   - Retries with all tools if hint-based filtering fails
   - More thorough
   - Best for: When tool selection is uncertain

3. **explore_all**
   - Always considers all available tools
   - Slowest but most thorough
   - Best for: Complex reasoning tasks

---

## Memory Configuration

```yaml
memory:
  top_k: 3                    # Number of memories to retrieve
  type_filter: tool_output    # Filter by memory type
  embedding_model: nomic-embed-text
  embedding_url: http://localhost:11434/api/embeddings
```

**Adjusting top_k:**
- **top_k: 1-2** - Fast, minimal context
- **top_k: 3-5** - Balanced (recommended)
- **top_k: 5-10** - More context, slower

**Type filters:**
- `tool_output` - Only tool results
- `fact` - Only facts
- `query` - Only queries
- `all` - Everything (no filter)

---

## LLM Configuration

```yaml
llm:
  text_generation: gemini  # Options: gemini, phi4, gemma3:12b
  embedding: nomic
```

**Text generation models:**

1. **gemini** (default)
   - Fast, accurate
   - Requires API key
   - Best for: Production

2. **phi4** (local)
   - Slower, good quality
   - No API key needed
   - Best for: Privacy, offline

3. **gemma3:12b** (local)
   - Slower, high quality
   - No API key needed
   - Best for: Complex reasoning

**To switch models:**
```yaml
llm:
  text_generation: phi4  # Use local model
```

Then update `config/models.json` if needed.

---

## Persona Settings

```yaml
persona:
  tone: concise              # Options: concise, detailed, friendly
  verbosity: low             # Options: low, medium, high
  behavior_tags: [rational, focused, tool-using]
```

**Tone:**
- `concise` - Short, direct answers
- `detailed` - Comprehensive explanations
- `friendly` - Conversational style

**Verbosity:**
- `low` - Minimal output
- `medium` - Balanced
- `high` - Detailed explanations

---

## MCP Server Configuration

```yaml
mcp_servers:
  - id: math
    script: mcp_server_1.py
    cwd: /absolute/path/to/project
  - id: documents
    script: mcp_server_2.py
    cwd: /absolute/path/to/project
  - id: websearch
    script: mcp_server_3.py
    cwd: /absolute/path/to/project
```

**Important:**
- Use **absolute paths** for `cwd`
- Paths must point to your actual project directory
- All MCP server scripts must exist

**To find your absolute path:**
```bash
cd /path/to/your/project
pwd
# Copy the output and use it in cwd
```

---

## Common Configurations

### For Fast Responses (Simple Queries)
```yaml
strategy:
  type: conservative
  max_steps: 3

memory:
  top_k: 2
  type_filter: tool_output
```

### For Complex Queries (Document Search)
```yaml
strategy:
  type: retry_once
  max_steps: 7

memory:
  top_k: 5
  type_filter: all
```

### For Maximum Accuracy (Slow)
```yaml
strategy:
  type: explore_all
  max_steps: 10

memory:
  top_k: 10
  type_filter: all
```

---

## Troubleshooting Configuration Issues

### "Max steps reached" but query not complete

**Solution:** Increase `max_steps`
```yaml
strategy:
  max_steps: 7  # or higher
```

### Responses are too slow

**Solution:** Reduce steps and memory
```yaml
strategy:
  max_steps: 3

memory:
  top_k: 2
```

### Agent not finding relevant information

**Solution:** Increase memory retrieval
```yaml
memory:
  top_k: 7
  type_filter: all  # Don't filter
```

### Wrong tool being selected

**Solution:** Change strategy
```yaml
strategy:
  type: explore_all  # Consider all tools
```

---

## After Changing Configuration

**Always restart the SSE server:**

```bash
# In SSE server terminal, press Ctrl+C
# Then restart:
uv run cortex-sse
```

**Verify changes took effect:**
```bash
# Check logs for new max_steps value
# Or test with a query
```

---

## Performance Tuning

### For Production (Balanced)
```yaml
strategy:
  type: conservative
  max_steps: 5

memory:
  top_k: 3
  type_filter: tool_output

llm:
  text_generation: gemini
```

### For Development (Fast Iteration)
```yaml
strategy:
  type: conservative
  max_steps: 3

memory:
  top_k: 2
  type_filter: tool_output

llm:
  text_generation: gemini
```

### For Complex Tasks (Thorough)
```yaml
strategy:
  type: retry_once
  max_steps: 10

memory:
  top_k: 7
  type_filter: all

llm:
  text_generation: gemini
```

---

## Monitoring Configuration Impact

### Check Response Times
```bash
# Time a query
time curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is 5 + 3?", "chat_id": "test"}' \
  > /dev/null
```

### Check Step Usage
Look at SSE server logs:
```
[loop] Step 1 of 5
[loop] Step 2 of 5
...
```

If queries consistently use max steps, increase the limit.

---

## Quick Reference

| Setting | Default | Range | Impact |
|---------|---------|-------|--------|
| max_steps | 5 | 3-15 | Query complexity |
| top_k | 3 | 1-10 | Memory context |
| strategy | conservative | 3 types | Tool selection |
| verbosity | low | 3 levels | Output detail |

---

**Need help?** See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for more solutions.
