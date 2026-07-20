#!/usr/bin/env sh
set -eu

cd backend
export DATABASE_URL="${DATABASE_URL:-sqlite:///:memory:}"
export SECRET_KEY="${SECRET_KEY:-$(python -c 'import secrets; print(secrets.token_hex(32))')}"
PYTHONPATH=. pytest app/tests
