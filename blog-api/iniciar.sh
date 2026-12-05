#!/usr/bin/env bash
set -euo pipefail
project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$project_dir"
if [[ ! -x .venv/bin/python ]]; then
  if command -v uv >/dev/null; then uv venv .venv; else python3 -m venv .venv; fi
fi
if ! .venv/bin/python -c 'import fastapi, sqlalchemy, httpx, dotenv' >/dev/null 2>&1; then
  if command -v uv >/dev/null; then uv pip install --python .venv/bin/python -r requirements.lock
  else .venv/bin/python -m pip install -r requirements.lock; fi
fi
.venv/bin/python configurar.py --generate
.venv/bin/python importar_contenido.py
exec .venv/bin/python -m uvicorn app.main:app --host "${BLOG_HOST:-127.0.0.1}" --port "${BLOG_PORT:-8000}"
