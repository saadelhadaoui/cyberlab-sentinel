#!/usr/bin/env sh
set -eu

cd backend
PYTHONPATH=. pytest app/tests
