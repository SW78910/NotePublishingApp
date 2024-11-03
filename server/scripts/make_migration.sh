#!/bin/bash

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Set the PYTHONPATH to the parent directory of the script location
export ALEMBIC_CONFIG="${SCRIPT_DIR}/../src/migrations/alembic.ini"

# Check if a migration message is provided
if [ -z "$1" ]; then
    echo "Usage: $0 'Your migration message'"
    exit 1
fi

# Create a new migration with autogenerate
alembic revision --autogenerate -m "$1"