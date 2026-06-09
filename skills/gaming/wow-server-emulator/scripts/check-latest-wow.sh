#!/bin/bash
# check-latest-wow.sh - Quick version checker for WoW emulator ecosystem
# Usage: ./check-latest-wow.sh [trinitycore|azerothcore|tdb|modules|all]

set -e

get_trinitycore() {
    echo "=== TrinityCore ==="
    # TrinityCore uses tags, not releases - check latest tag
    curl -s https://api.github.com/repos/TrinityCore/TrinityCore/tags?per_page=5 2>/dev/null | \
        python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    if data:
        tags = [t['name'] for t in data[:3]]
        print(f'Active branches/tags: {tags}')
except:
    print('Could not fetch')
" 2>/dev/null || echo "Could not fetch TrinityCore tags"
    
    curl -s https://api.github.com/repos/TrinityCore/TrinityCore/commits?sha=master 2>/dev/null | \
        python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    if data and len(data) > 0:
        short_sha = data[0].get('sha', '')[:7]
        print(f'Master branch (latest commit): {short_sha}')
except:
    pass
" 2>/dev/null || true
}

get_azerothcore() {
    echo "=== AzerothCore ==="
    curl -s https://api.github.com/repos/azerothcore/azerothcore-wotlk/releases/latest 2>/dev/null | \
        python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    tag = data.get('tag_name', 'unknown')
    print(f'Latest release: {tag}')
except:
    print('No releases found (may use tags instead)')
" 2>/dev/null || echo "Could not fetch AzerothCore release"
    
    curl -s https://api.github.com/repos/azerothcore/azerothcore-wotlk/commits?per_page=3 2>/dev/null | \
        python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    if data:
        print(f'Recent commits: {len(data)}')
except:
    pass
" 2>/dev/null || true
}

get_tdb() {
    echo "=== Trinity Database (TDB) ==="
    curl -s https://api.github.com/repos/TrinityCore/TDB/releases/latest 2>/dev/null | \
        python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    tag = data.get('tag_name', 'unknown')
    print(f'Latest TDB: {tag}')
    pub_date = data.get('published_at', '')[:10]
    if pub_date:
        print(f'Published: {pub_date}')
except:
    print('Could not fetch TDB release')
" 2>/dev/null || echo "Could not fetch TDB release"
}

get_modules() {
    echo "=== Popular Modules ==="
    echo "Checking mod-playerbots..."
    curl -s https://api.github.com/repos/mod-playerbots/mod-playerbots/releases/latest 2>/dev/null | \
        python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(f'  mod-playerbots: {data.get(\"tag_name\", \"unknown\")}')
except:
    print('  mod-playerbots: unavailable')
" 2>/dev/null || echo "  mod-playerbots: unavailable"
    
    echo "Checking Keira3..."
    curl -s https://api.github.com/repos/azerothcore/Keira3/releases/latest 2>/dev/null | \
        python3 -c "
import json, sys
try:
    data = json.load(sys.stdin)
    print(f'  Keira3: {data.get(\"tag_name\", \"unknown\")}')
except:
    print('  Keira3: unavailable')
" 2>/dev/null || echo "  Keira3: unavailable"
}

case "${1:-all}" in
    trinitycore|tc) get_trinitycore ;;
    azerothcore|ac) get_azerothcore ;;
    tdb) get_tdb ;;
    modules) get_modules ;;
    all)
        get_trinitycore
        echo ""
        get_azerothcore
        echo ""
        get_tdb
        echo ""
        get_modules
        ;;
    *) 
        echo "Usage: $0 [trinitycore|azerothcore|tdb|modules|all]"
        echo ""
        echo "Quick reference as of May 2026:"
        echo "  TrinityCore master   → The War Within (12.x) — experimental"
        echo "  TrinityCore 3.3.5    → WotLK (3.3.5a) — stable"
        echo "  TrinityCore cata_classic → Cataclysm Classic (4.4.x)"
        echo "  AzerothCore master   → WotLK (3.3.5a) — recommended"
        echo "  TDB latest           → TDB 1200.26021 (Feb 2026)"
        ;;
esac