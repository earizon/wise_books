#!/usr/bin/env bash
# run_tests.sh — launch the wb_agent.py test suite (uses mock_llm.py as LLM_BIN).
# Extra args are forwarded, e.g.: ./run_tests.sh -v
set -euo pipefail
cd "$(dirname "$0")"
exec python3 -m unittest test_wb_agent "$@"
