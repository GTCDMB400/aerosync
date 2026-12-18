#!/bin/bash
EXPORT_DIR="/tmp/AeroSync_Export/AeroSync"
ZIP_NAME="AeroSync-GitHub-Ready.zip"

mkdir -p "$EXPORT_DIR/backend" "$EXPORT_DIR/frontend" "$EXPORT_DIR/docs" "$EXPORT_DIR/tests"

# Copy clean backend and frontend source files
rsync -a --exclude='__pycache__' --exclude='*.pyc' --exclude='*.log' \
      --exclude='.env' --exclude='venv' --exclude='*.db' --exclude='*.sqlite3' \
      /opt/aerosync/backend/ "$EXPORT_DIR/backend/"

rsync -a --exclude='node_modules' --exclude='dist' --exclude='build' \
      --exclude='.cache' --exclude='.env' \
      /opt/aerosync/frontend/ "$EXPORT_DIR/frontend/"

# Generate safe environment examples
echo -e "DATABASE_URL=\nJWT_SECRET=\nSTRAVA_CLIENT_ID=\nSTRAVA_CLIENT_SECRET=\nVULTR_INFERENCE_API_KEY=\nAEROSYNC_LLM_MODEL=deepseek-v4.1-flash-1214" > "$EXPORT_DIR/backend/.env.example"
echo "VITE_API_URL=http://localhost:8000" > "$EXPORT_DIR/frontend/.env.example"

# Zip into final package
cd /tmp/AeroSync_Export && zip -r "$ZIP_NAME" AeroSync/
echo "Package created at /tmp/AeroSync_Export/AeroSync-GitHub-Ready.zip"
