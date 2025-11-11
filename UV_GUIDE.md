# Using UV with Cortex-R

This guide shows how to use `uv` (the fast Python package installer) with Cortex-R.

## What is UV?

`uv` is an extremely fast Python package installer and resolver written in Rust. It's a drop-in replacement for `pip` and `pip-tools` that's 10-100x faster.

## Installation

### Install UV

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or with pip
pip install uv

# Or with Homebrew (macOS)
brew install uv

# Verify installation
uv --version
```

## Quick Start with UV

### 1. Install Dependencies

```bash
# Install all dependencies
uv pip install -e .

# Or install from requirements.txt
uv pip install -r requirements.txt
```

### 2. Run Scripts with UV

```bash
# Run the CLI agent
uv run agent.py

# Run the SSE server
uv run sse_server.py

# Run the Telegram bot
uv run telegram_bot.py

# Run integration tests
uv run test_integration.py

# Run SSE tests
uv run test_sse.py
```

### 3. Use Project Scripts

The project defines convenient scripts in `pyproject.toml`:

```bash
# Run the CLI agent
uv run cortex-agent

# Run the SSE server
uv run cortex-sse

# Run the Telegram bot
uv run cortex-telegram

# Run integration tests
uv run cortex-test
```

## Virtual Environment Management

### Create Virtual Environment

```bash
# Create a new virtual environment
uv venv

# Activate it
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate  # Windows
```

### Install in Virtual Environment

```bash
# Install project in editable mode
uv pip install -e .

# Install with dev dependencies
uv pip install -e ".[dev]"
```

## Common UV Commands

### Package Management

```bash
# Install a package
uv pip install fastapi

# Install specific version
uv pip install "fastapi==0.115.0"

# Upgrade a package
uv pip install --upgrade fastapi

# Uninstall a package
uv pip uninstall fastapi

# List installed packages
uv pip list

# Show package info
uv pip show fastapi
```

### Dependency Resolution

```bash
# Compile requirements
uv pip compile pyproject.toml -o requirements.txt

# Sync environment with requirements
uv pip sync requirements.txt

# Install from lock file
uv pip install -r requirements.txt
```

## Development Workflow

### Setup Development Environment

```bash
# Clone the repository
git clone <your-repo>
cd cortex-r

# Create virtual environment
uv venv

# Activate virtual environment
source .venv/bin/activate

# Install project with dependencies
uv pip install -e .

# Configure environment
cp .env.example .env
# Edit .env with your API keys
```

### Running Services

```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Start SSE Server
uv run cortex-sse

# Terminal 3: Start Telegram Bot
uv run cortex-telegram
```

### Testing

```bash
# Run integration tests
uv run cortex-test

# Run SSE tests
uv run test_sse.py

# Run with pytest (if installed)
uv run pytest tests/
```

## UV vs PIP Comparison

| Task | pip | uv |
|------|-----|-----|
| Install package | `pip install fastapi` | `uv pip install fastapi` |
| Install from file | `pip install -r requirements.txt` | `uv pip install -r requirements.txt` |
| Install editable | `pip install -e .` | `uv pip install -e .` |
| Run script | `python script.py` | `uv run script.py` |
| Create venv | `python -m venv .venv` | `uv venv` |

## Advanced UV Features

### Lock Files

```bash
# Generate lock file
uv pip compile pyproject.toml -o requirements.lock

# Install from lock file
uv pip sync requirements.lock
```

### Caching

UV automatically caches packages for faster reinstalls:

```bash
# Clear cache
uv cache clean

# Show cache info
uv cache dir
```

### Parallel Installation

UV installs packages in parallel by default:

```bash
# Install with progress
uv pip install -r requirements.txt --verbose

# Install quietly
uv pip install -r requirements.txt --quiet
```

## Integration with Project Scripts

### Using uv run with Scripts

The `pyproject.toml` defines these scripts:

```toml
[project.scripts]
cortex-agent = "agent:main"
cortex-sse = "sse_server:main"
cortex-telegram = "telegram_bot:main"
cortex-test = "test_integration:main"
```

Run them with:

```bash
uv run cortex-agent      # Runs agent.py main()
uv run cortex-sse        # Runs sse_server.py main()
uv run cortex-telegram   # Runs telegram_bot.py main()
uv run cortex-test       # Runs test_integration.py main()
```

## Troubleshooting

### UV not found

```bash
# Add to PATH (if installed via curl)
export PATH="$HOME/.cargo/bin:$PATH"

# Or reinstall
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Environment variables not loading

If you get errors about missing API keys:

```bash
# Make sure .env file exists in project root
ls -la .env

# If not, create it
cp .env.example .env

# Edit with your keys
nano .env  # or your favorite editor

# Verify the file is in the right place
pwd  # Should be in project root
cat .env  # Should show your keys (be careful not to share!)
```

The project now loads `.env` from the project root automatically, so this should work with `uv run`.

### Import errors

```bash
# Reinstall dependencies
uv pip install -e . --force-reinstall

# Or clear cache and reinstall
uv cache clean
uv pip install -e .
```

### Virtual environment issues

```bash
# Remove old venv
rm -rf .venv

# Create new venv
uv venv

# Activate and reinstall
source .venv/bin/activate
uv pip install -e .
```

### "Missing key inputs argument" error

This means your `.env` file isn't being loaded. Make sure:

1. `.env` file exists in project root
2. It contains `GEMINI_API_KEY=your_key_here`
3. You're running from the project root directory

```bash
# Check current directory
pwd

# Should show your project directory
# If not, cd to project root first
cd /path/to/cortex-r

# Then run
uv run cortex-sse
```

## Performance Comparison

Typical installation times:

| Method | Time |
|--------|------|
| pip | ~60 seconds |
| uv | ~5 seconds |

**UV is 10-12x faster!**

## Best Practices

### 1. Use Virtual Environments

Always use a virtual environment:

```bash
uv venv
source .venv/bin/activate
```

### 2. Pin Dependencies

Use lock files for reproducible builds:

```bash
uv pip compile pyproject.toml -o requirements.lock
```

### 3. Use uv run for Scripts

Instead of:
```bash
python sse_server.py
```

Use:
```bash
uv run cortex-sse
```

### 4. Keep UV Updated

```bash
# Update UV itself
uv self update

# Or with pip
pip install --upgrade uv
```

## CI/CD Integration

### GitHub Actions

```yaml
name: Test

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Install uv
        run: curl -LsSf https://astral.sh/uv/install.sh | sh
      
      - name: Install dependencies
        run: uv pip install -e .
      
      - name: Run tests
        run: uv run cortex-test
```

### Docker

```dockerfile
FROM python:3.11-slim

# Install uv
RUN pip install uv

WORKDIR /app
COPY . .

# Install dependencies with uv
RUN uv pip install -e .

CMD ["uv", "run", "cortex-sse"]
```

## Migration from pip

### Step 1: Install UV

```bash
pip install uv
```

### Step 2: Replace pip commands

```bash
# Old
pip install -r requirements.txt

# New
uv pip install -r requirements.txt
```

### Step 3: Use uv run

```bash
# Old
python sse_server.py

# New
uv run cortex-sse
```

### Step 4: Update scripts

Update your shell scripts to use `uv`:

```bash
#!/bin/bash
# Old
python sse_server.py &
python telegram_bot.py &

# New
uv run cortex-sse &
uv run cortex-telegram &
```

## Resources

- **UV Documentation:** https://github.com/astral-sh/uv
- **Installation Guide:** https://astral.sh/uv
- **PyPI Package:** https://pypi.org/project/uv/

## Summary

UV provides:
- ⚡ **10-100x faster** than pip
- 🔒 **Deterministic** dependency resolution
- 🎯 **Drop-in replacement** for pip
- 🚀 **Built-in script runner** with `uv run`
- 📦 **Better caching** and parallel installation

Start using UV today:

```bash
# Install UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project
uv pip install -e .

# Run services
uv run cortex-sse
uv run cortex-telegram
```

Enjoy the speed! 🚀
