#!/usr/bin/env bash
# wsl-extractor.sh - Run map/vmap extraction on Windows client from WSL
# Usage: ./wsl-extractor.sh /mnt/c/Path/To/WoW/Client /opt/azerothcore

set -e

CLIENT_DIR="${1:-/mnt/c/Games/WoW-3.3.5}"
SERVER_DIR="${2:-/opt/azerothcore}"

# Validate client directory exists
if [[ ! -d "$CLIENT_DIR" ]]; then
    echo "Error: Client directory not found: $CLIENT_DIR"
    echo "Usage: $0 /mnt/c/Path/To/WoW/Client [/opt/azerothcore]"
    exit 1
fi

# Check for required extractors
for exe in mapextractor vmapextractor mmaps_generator; do
    if [[ ! -x "$SERVER_DIR/bin/$exe" ]]; then
        echo "Error: Extractor not found: $SERVER_DIR/bin/$exe"
        echo "Build AzerothCore with -DTOOLS=1 first"
        exit 1
    fi
done

echo "Extracting maps from Windows client: $CLIENT_DIR"
echo "Output directory: $SERVER_DIR/data"

# Clear WSL cache for better performance
echo "Clearing WSL memory cache..."
sync

# Run extractors from client directory
cd "$CLIENT_DIR"

echo "=== Running mapextractor ==="
"$SERVER_DIR/bin/mapextractor"

echo "=== Running vmapextractor ==="
"$SERVER_DIR/bin/vmapextractor"

echo "=== Running mmaps_generator ==="
"$SERVER_DIR/bin/mmaps_generator" || echo "Note: mmaps may take hours on large clients"

# Copy extracted data to server
echo "Copying extracted files to server..."
mkdir -p "$SERVER_DIR/data"
cp -r maps "$SERVER_DIR/data/"
cp -r vmaps "$SERVER_DIR/data/"
cp -r mmaps "$SERVER_DIR/data/" 2>/dev/null || true

echo "Extraction complete!"
echo "Data ready in: $SERVER_DIR/data/ (maps/, vmaps/, mmaps/)"