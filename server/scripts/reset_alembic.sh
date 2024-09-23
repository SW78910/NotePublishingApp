#!/bin/bash

# scripts/reset_migrations.sh

# Exit immediately if a command exits with a non-zero status
set -e

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Set the project root directory (assuming scripts/ is directly under the project root)
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Set the path to the src directory
SRC_DIR="$PROJECT_ROOT/src"

# Set the path to the migrations directory
MIGRATIONS_DIR="$SRC_DIR/migrations"

# Set the path to the alembic versions directory
VERSIONS_DIR="$MIGRATIONS_DIR/alembic/versions"

# Activate the virtual environment if necessary
# Uncomment and modify the line below if you're using a virtual environment
# source "$PROJECT_ROOT/venv/bin/activate"

# Ensure the alembic command is available
if ! command -v alembic &> /dev/null; then
    echo "Alembic command not found. Please ensure Alembic is installed."
    exit 1
fi

# Set environment variables
export PYTHONPATH="$SRC_DIR"
export ALEMBIC_CONFIG="$MIGRATIONS_DIR/alembic.ini"

# Downgrade the database to the base revision
echo "Downgrading database to base revision..."
alembic downgrade base

# Remove all migration scripts
echo "Deleting migration scripts..."
rm -f "$VERSIONS_DIR"/*.py

# Remove existing tables and alembic_version table from the database
echo "Dropping existing database tables..."
python - <<END
from data_layer.database import dal
from sqlalchemy import MetaData

# Initialize the database connection
dal.init_app()

# Drop all tables defined in your models
dal.BASE.metadata.drop_all(bind=dal.engine)

# Reflect the database to find any remaining tables
metadata = MetaData()
metadata.reflect(bind=dal.engine)

# Drop the 'alembic_version' table if it exists
if 'alembic_version' in metadata.tables:
    alembic_version = metadata.tables['alembic_version']
    alembic_version.drop(bind=dal.engine)
END