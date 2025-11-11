# Python Version Compatibility Fix

## Issue

When using Python 3.13, you may see errors like:
```
onnxruntime>=1.20.0 has no wheels with a matching Python ABI tag (e.g., `cp313`)
```

This happens because some dependencies don't support Python 3.13 yet.

## Solution

Use Python 3.11 (which is already in your `.venv`):

### Option 1: Activate venv first (Recommended)

```bash
# Activate the virtual environment
source .venv/bin/activate

# Now uv will use Python 3.11 from venv
uv pip install -e .
```

### Option 2: Use venv Python directly

```bash
# Use the venv's Python explicitly
.venv/bin/python -m pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### Option 3: Specify Python version for uv

```bash
# Tell uv to use Python 3.11
uv pip install -e . --python 3.11
```

## Verification

Check which Python is being used:

```bash
# Before activating venv
python --version
# May show: Python 3.13.5 (from conda)

# After activating venv
source .venv/bin/activate
python --version
# Should show: Python 3.11.12
```

## Why This Happens

- Your system has Python 3.13 (from conda)
- Your `.venv` has Python 3.11
- Some packages (like onnxruntime) don't support Python 3.13 yet
- Solution: Always activate venv before installing

## Quick Fix for Google Workspace

If you just need to install Google API packages:

```bash
source .venv/bin/activate
uv pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

## Best Practice

Always activate your virtual environment before running commands:

```bash
# Add to your workflow
source .venv/bin/activate

# Then run any command
uv pip install -e .
uv run cortex-sse
uv run cortex-telegram
```

## Automatic Activation

Add to your `~/.zshrc` or `~/.bashrc`:

```bash
# Auto-activate venv when entering project directory
cd() {
    builtin cd "$@"
    if [ -f .venv/bin/activate ]; then
        source .venv/bin/activate
    fi
}
```

## Troubleshooting

### "uv: command not found" after activating venv

UV is installed globally, not in venv. This is fine - just use `uv` normally:

```bash
source .venv/bin/activate
uv pip install -e .  # This works
```

### Still getting Python 3.13 errors

Make sure venv is activated:

```bash
which python
# Should show: /path/to/project/.venv/bin/python

# If not, activate:
source .venv/bin/activate
```

### Want to use Python 3.13

Wait for package updates, or use conda environment:

```bash
conda create -n cortex python=3.11
conda activate cortex
pip install -e .
```

## Summary

✅ **Always activate venv first:**
```bash
source .venv/bin/activate
```

✅ **Then install packages:**
```bash
uv pip install -e .
```

✅ **Or install specific packages:**
```bash
uv pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

---

**Done!** Your Google Workspace integration is now ready to use. 🚀
