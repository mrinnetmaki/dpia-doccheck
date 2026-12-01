#!/bin/bash
# Starts Document check. The first start installs the Python packages in this folder (.venv).
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ]; then
  echo "First start: installing the packages. This needs a network connection."
  if command -v uv >/dev/null; then uv venv -q .venv && uv pip install -q --python .venv/bin/python -r requirements.txt
  else python3 -m venv .venv && .venv/bin/python -m pip install -q -r requirements.txt; fi || { rm -rf .venv; echo "Installing did not work."; read -r -p "Press Enter to close."; exit 1; }
fi
exec env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python app/server.py "$@"
