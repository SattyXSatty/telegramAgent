# Setup Checklist

Use this checklist to ensure your Cortex-R Telegram integration is properly configured.

## Pre-Installation

- [ ] Python 3.11 or higher installed
  ```bash
  python --version  # Should show 3.11+
  ```

- [ ] Git installed (if cloning)
  ```bash
  git --version
  ```

- [ ] Sufficient disk space (at least 10GB for Ollama models)
  ```bash
  df -h
  ```

## Installation

- [ ] Project files downloaded/cloned
  ```bash
  ls -la  # Should see agent.py, sse_server.py, etc.
  ```

- [ ] Dependencies installed
  ```bash
  pip install -e .
  # OR
  pip install -r requirements.txt
  ```

- [ ] No installation errors
  ```bash
  python -c "import fastapi, telegram, mcp"
  ```

## Configuration

- [ ] `.env` file created
  ```bash
  cp .env.example .env
  ls -la .env  # Should exist
  ```

- [ ] Gemini API key added to `.env`
  ```bash
  grep GEMINI_API_KEY .env  # Should show your key
  ```

- [ ] Telegram bot token added to `.env`
  ```bash
  grep TELEGRAM_BOT_TOKEN .env  # Should show your token
  ```

- [ ] `config/profiles.yaml` paths are correct
  ```bash
  cat config/profiles.yaml | grep cwd
  # Paths should point to your actual project directory
  ```

- [ ] `config/models.json` is valid
  ```bash
  python -c "import json; json.load(open('config/models.json'))"
  ```

## Ollama Setup

- [ ] Ollama installed
  ```bash
  ollama --version
  ```

- [ ] Ollama service running
  ```bash
  curl http://localhost:11434/api/tags
  # Should return JSON with models list
  ```

- [ ] Required models pulled
  ```bash
  ollama list | grep nomic-embed-text  # Should show model
  ollama list | grep phi4              # Should show model
  ollama list | grep gemma3:12b        # Should show model
  ```

- [ ] If models missing, pull them:
  ```bash
  ollama pull nomic-embed-text
  ollama pull phi4
  ollama pull gemma3:12b
  ```

## MCP Servers

- [ ] MCP server files exist
  ```bash
  ls -la mcp_server_*.py
  # Should show mcp_server_1.py, mcp_server_2.py, mcp_server_3.py
  ```

- [ ] MCP servers can be imported
  ```bash
  python -c "from mcp.server.fastmcp import FastMCP"
  ```

- [ ] Models file exists
  ```bash
  ls -la models.py
  ```

## Core Modules

- [ ] Core modules can be imported
  ```bash
  python -c "from core.loop import AgentLoop"
  python -c "from core.session import MultiMCP"
  python -c "from core.context import AgentContext"
  ```

- [ ] Supporting modules can be imported
  ```bash
  python -c "from modules.perception import extract_perception"
  python -c "from modules.decision import generate_plan"
  python -c "from modules.memory import MemoryManager"
  ```

## Testing

- [ ] Run integration tests
  ```bash
  python test_integration.py
  # Should show mostly passing tests
  ```

- [ ] Configuration tests pass
  ```bash
  python -c "import yaml; yaml.safe_load(open('config/profiles.yaml'))"
  ```

- [ ] Agent can be initialized
  ```bash
  python -c "from core.context import AgentContext; ctx = AgentContext('test'); print(ctx.session_id)"
  ```

## SSE Server

- [ ] SSE server starts without errors
  ```bash
  python sse_server.py &
  SSE_PID=$!
  sleep 5
  ```

- [ ] Health check passes
  ```bash
  curl http://localhost:8000/health
  # Should return: {"status": "healthy", "mcp_initialized": true}
  ```

- [ ] MCP servers initialized
  ```bash
  curl http://localhost:8000/health | grep mcp_initialized
  # Should show: "mcp_initialized": true
  ```

- [ ] Stop test server
  ```bash
  kill $SSE_PID
  ```

## Telegram Bot

- [ ] Bot token is valid
  ```bash
  # Try starting bot briefly
  timeout 5 python telegram_bot.py || true
  # Should not show "Invalid token" error
  ```

- [ ] Bot can connect to Telegram
  ```bash
  # Check bot info via API
  curl "https://api.telegram.org/bot<YOUR_TOKEN>/getMe"
  # Should return bot details
  ```

## End-to-End Test

- [ ] Start all services
  ```bash
  # Terminal 1
  python sse_server.py &
  
  # Terminal 2
  python telegram_bot.py &
  ```

- [ ] Test with curl
  ```bash
  curl -X POST http://localhost:8000/query \
    -H "Content-Type: application/json" \
    -d '{"query": "What is 5 + 3?", "chat_id": "test"}'
  # Should stream events and return answer
  ```

- [ ] Test with Telegram
  - [ ] Open Telegram app
  - [ ] Search for your bot
  - [ ] Send `/start` command
  - [ ] Bot responds with welcome message
  - [ ] Send "What is 5 + 3?"
  - [ ] Bot shows thinking indicator
  - [ ] Bot shows progress updates
  - [ ] Bot returns final answer "8"

## Production Readiness

- [ ] Services configured for auto-start
  ```bash
  # If using systemd
  sudo systemctl status cortex-sse
  sudo systemctl status cortex-telegram
  ```

- [ ] Logs are being written
  ```bash
  ls -la /var/log/cortex-*.log
  # OR
  journalctl -u cortex-sse -n 10
  ```

- [ ] Log rotation configured
  ```bash
  ls -la /etc/logrotate.d/cortex-r
  ```

- [ ] Firewall configured (if applicable)
  ```bash
  sudo ufw status
  ```

- [ ] Monitoring setup (optional)
  ```bash
  # Check if health endpoint is being monitored
  crontab -l | grep health
  ```

- [ ] Backups configured (optional)
  ```bash
  ls -la /backup/cortex-r/
  ```

## Security

- [ ] `.env` file has restricted permissions
  ```bash
  ls -la .env
  # Should show: -rw------- (600)
  chmod 600 .env  # If not
  ```

- [ ] API keys not in git
  ```bash
  git status .env
  # Should show: "Untracked" or not listed
  ```

- [ ] `.gitignore` includes sensitive files
  ```bash
  grep ".env" .gitignore
  grep "*.log" .gitignore
  ```

- [ ] Services running as non-root user (production)
  ```bash
  ps aux | grep sse_server
  # Should not show "root" user
  ```

## Documentation

- [ ] README.md reviewed
- [ ] QUICKSTART_TELEGRAM.md reviewed
- [ ] ARCHITECTURE.md reviewed (optional)
- [ ] DEPLOYMENT.md reviewed (for production)

## Troubleshooting Resources

If any checks fail, refer to:

- [ ] `test_integration.py` - Automated diagnostics
- [ ] `README_TELEGRAM.md` - Troubleshooting section
- [ ] `DEPLOYMENT.md` - Production issues
- [ ] Logs in `/var/log/` or console output

## Common Issues

### Issue: Ollama not running
```bash
# Start Ollama
ollama serve

# Verify
curl http://localhost:11434/api/tags
```

### Issue: MCP servers not initializing
```bash
# Check paths in config/profiles.yaml
cat config/profiles.yaml | grep cwd

# Update to absolute paths
nano config/profiles.yaml
```

### Issue: Telegram bot not responding
```bash
# Check SSE server
curl http://localhost:8000/health

# Check bot token
grep TELEGRAM_BOT_TOKEN .env

# Restart services
pkill -f sse_server.py
pkill -f telegram_bot.py
python sse_server.py &
python telegram_bot.py &
```

### Issue: Import errors
```bash
# Reinstall dependencies
pip install -e . --force-reinstall

# Or
pip install -r requirements.txt --force-reinstall
```

### Issue: Permission denied
```bash
# Fix permissions
chmod +x start_all.sh test_sse.py test_integration.py
chmod 600 .env
```

## Success Criteria

All of the following should be true:

✅ All integration tests pass
✅ SSE server health check returns healthy
✅ Telegram bot responds to `/start`
✅ Bot correctly answers "What is 5 + 3?" with "8"
✅ No errors in logs
✅ Services restart automatically (production)

## Next Steps

Once all checks pass:

1. **Test thoroughly**
   - Try various query types
   - Test error scenarios
   - Verify timeout handling

2. **Monitor performance**
   - Check response times
   - Monitor resource usage
   - Review logs regularly

3. **Deploy to production** (if ready)
   - Follow DEPLOYMENT.md
   - Set up monitoring
   - Configure backups

4. **Iterate and improve**
   - Gather user feedback
   - Add new tools
   - Optimize performance

## Maintenance Checklist

Weekly:
- [ ] Review logs for errors
- [ ] Check disk space
- [ ] Verify all services running
- [ ] Test bot functionality

Monthly:
- [ ] Update dependencies
- [ ] Review and rotate logs
- [ ] Check backup integrity
- [ ] Update Ollama models

Quarterly:
- [ ] Security audit
- [ ] Performance review
- [ ] Documentation updates
- [ ] User feedback review

---

**Date Completed:** _______________

**Completed By:** _______________

**Notes:**
_______________________________________
_______________________________________
_______________________________________
