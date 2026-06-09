#!/bin/bash
# patch-realmlist.sh - Patch WoW client realmlist.wtf for private server connection
# Usage: ./patch-realmlist.sh <server_ip> [client_path]

SERVER_IP="${1:-127.0.0.1}"
CLIENT_PATH="${2:-/mnt/c/Games/WoW-3.3.5}"
REALMLIST_FILE="$CLIENT_PATH/WTF/realmlist.wtf"

# Validate client exists
if [[ ! -d "$CLIENT_PATH" ]]; then
    echo "Error: Client directory not found: $CLIENT_PATH"
    echo "Usage: $0 <server_ip> [client_path]"
    exit 1
fi

# Try Config.wtf first (newer clients), then realmlist.wtf (classic)
if [[ -f "$CLIENT_PATH/WTF/Config.wtf" ]]; then
    REALMLIST_FILE="$CLIENT_PATH/WTF/Config.wtf"
    echo "Patching Config.wtf for newer client..."
    sed -i "s|SET realmlist \".*\"|SET realmlist \"$SERVER_IP\"|g" "$REALMLIST_FILE"
elif [[ -f "$CLIENT_PATH/WTF/realmlist.wtf" ]]; then
    REALMLIST_FILE="$CLIENT_PATH/WTF/realmlist.wtf"
    echo "Patching realmlist.wtf..."
    echo "set realmlist $SERVER_IP" > "$REALMLIST_FILE"
else
    echo "Warning: No realmlist file found. Creating one..."
    mkdir -p "$CLIENT_PATH/WTF"
    echo "set realmlist $SERVER_IP" > "$REALMLIST_FILE"
fi

echo "Realmlist patched to: $SERVER_IP"
echo "File: $REALMLIST_FILE"