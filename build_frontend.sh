#!/usr/bin/env bash
set -euo pipefail

# Build frontend
echo "[build] Installing Node 20..."
if command -v node >/dev/null 2>&1; then
  echo "[build] Node present: $(node -v)"
else
  echo "[build] Node missing; ensure your platform installs Node before running this script."
fi

echo "[build] Installing frontend deps..."
cd frontend
npm ci || npm install
npm run build

# Copy build to backend/static
cd ..
rm -rf backend/static
mkdir -p backend/static
cp -r frontend/dist/* backend/static/

echo "[build] Frontend built and copied to backend/static ✓"
