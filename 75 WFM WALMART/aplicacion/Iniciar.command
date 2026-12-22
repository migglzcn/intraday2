#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if [[ ! -x .venv/bin/python ]] || ! .venv/bin/python -c 'import flask, mysql.connector, openpyxl' 2>/dev/null; then
  python3 -m venv .venv
  .venv/bin/python -m pip install --find-links=.local/wheels --no-index -r requirements.txt || .venv/bin/python -m pip install -r requirements.txt
fi
if [[ -z "${MYSQL_HOST:-}" && -z "${MYSQL_PORT:-}" && -S /tmp/mysql.sock ]]; then
  export MYSQL_SOCKET="${MYSQL_SOCKET:-/tmp/mysql.sock}"
fi
exec .venv/bin/python app.py --abrir
