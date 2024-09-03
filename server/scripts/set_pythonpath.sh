#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Set the PYTHONPATH to the parent directory of the script location
export PYTHONPATH="${SCRIPT_DIR}/../src"

# Echo the PYTHONPATH for verification
echo "PYTHONPATH is set to: $PYTHONPATH"

python3 src/app.py