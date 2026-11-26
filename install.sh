#!/usr/bin/env bash
set -euo pipefail

# Works both as a local script and when piped from curl:
#   curl -fsSL https://raw.githubusercontent.com/toprakpt1/mixamo-mcp/main/install.sh | bash
if [[ -n "${BASH_SOURCE[0]:-}" && -f "${BASH_SOURCE[0]}" ]]; then
  REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
else
  INSTALL_DIR="${MIXAMO_MCP_DIR:-$HOME/mixamo-mcp}"
  if [[ -d "$INSTALL_DIR/.git" ]]; then
    echo "==> Updating existing checkout: $INSTALL_DIR"
    git -C "$INSTALL_DIR" pull --ff-only
  else
    echo "==> Cloning repository into $INSTALL_DIR"
    git clone https://github.com/toprakpt1/mixamo-mcp.git "$INSTALL_DIR"
  fi
  REPO_DIR="$INSTALL_DIR"
fi
cd "$REPO_DIR"

VENV="$REPO_DIR/.venv"
PY="$VENV/bin/python"

if [[ -x "$PY" ]]; then
  echo "==> Reusing existing virtualenv: $VENV"
elif command -v uv >/dev/null 2>&1; then
  echo "==> Creating virtualenv with uv (Python 3.11)"
  uv venv --python 3.11 "$VENV"
elif command -v python3.11 >/dev/null 2>&1; then
  echo "==> Creating virtualenv with python3.11"
  python3.11 -m venv "$VENV"
else
  echo "ERROR: install uv or python3.11 first." >&2
  exit 1
fi

echo "==> Installing Python dependencies"
if command -v uv >/dev/null 2>&1; then
  uv pip install --python "$PY" -r requirements.txt
else
  "$VENV/bin/pip" install -r requirements.txt
fi

echo "==> Installing Chromium for Playwright"
"$PY" -m playwright install chromium

echo
echo "Done. Log in once with:"
echo "  $PY $REPO_DIR/login.py"
