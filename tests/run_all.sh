#!/usr/bin/env bash
# One command: reset, start, run both pytest suites. Usage: ./tests/run_all.sh
set -u
./start.sh --jar --reset &
sleep 40
pip install -q -r tests/api/requirements.txt
pytest tests/api -q
./start.sh --jar --reset >/dev/null 2>&1 &
sleep 40
pytest tests/e2e -q
