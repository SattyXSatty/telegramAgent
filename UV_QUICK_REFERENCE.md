# UV Quick Reference Card

Fast reference for UV commands with Cortex-R.

## Installation

```bash
# Install UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Verify
uv --version
```

## Project Setup

```bash
# Install project
uv pip install -e .

# Create virtual environment
uv venv

# Activate venv
source .venv/bin/activate  # Linux/macOS
```

## Running Services

```bash
# CLI Agent
uv run cortex-agent

# SSE Server
uv run cortex-sse

# Telegram Bot
uv run cortex-telegram

# Integration Tests
uv run cortex-test

# Or run scripts directly
uv run agent.py
uv run sse_server.py
uv run telegram_bot.py
uv run test_integration.py
```

## Package Management

```bash
# Install package
uv pip install fastapi

# Install from requirements
uv pip install -r requirements.txt

# Upgrade package
uv pip install --upgrade fastapi

# List packages
uv pip list

# Show package info
uv pip show fastapi
```

## Development

```bash
# Install with dev dependencies
uv pip install -e ".[dev]"

# Reinstall all
uv pip install -e . --force-reinstall

# Clear cache
uv cache clean
```

## Why UV?

- ⚡ **10-100x faster** than pip
- 🔒 **Deterministic** resolution
- 🎯 **Drop-in replacement**
- 🚀 **Built-in runner**

## Common Tasks

| Task | Command |
|------|---------|
| Install project | `uv pip install -e .` |
| Run SSE server | `uv run cortex-sse` |
| Run Telegram bot | `uv run cortex-telegram` |
| Run tests | `uv run cortex-test` |
| Start all | `./start_all.sh` |

## Troubleshooting

```bash
# UV not found
export PATH="$HOME/.cargo/bin:$PATH"

# Reinstall dependencies
uv pip install -e . --force-reinstall

# Clear cache
uv cache clean
```

## More Info

See [UV_GUIDE.md](UV_GUIDE.md) for complete documentation.
