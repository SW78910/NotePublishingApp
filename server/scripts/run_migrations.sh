#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Set the PYTHONPATH to the parent directory of the script location
export ALEMBIC_CONFIG="${SCRIPT_DIR}/../src/migrations/alembic.ini"

# Run the Alembic upgrade command
alembic upgrade head