#!/bin/bash
# Wrapper script to run AI Agent

# Add src to PYTHONPATH
export PYTHONPATH="$(dirname "$0")/src:$PYTHONPATH"

# Run the CLI
python3 -m ai_agent.cli.main "$@"

