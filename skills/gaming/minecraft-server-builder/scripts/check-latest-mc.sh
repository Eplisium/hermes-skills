#!/bin/bash
# Quick version checker for Minecraft ecosystem
# Usage: ./check-latest-mc.sh [paper|purpur|velocity|neoforge|fabric]

set -e

get_mojang() {
    echo "=== Mojang / Minecraft ==="
    curl -s https://launchermeta.mojang.com/mc/game/version_manifest_v2.json | \
        python3 -c "import json,sys; d=json.load(sys.stdin); print(f'Release: {d[\"latest\"][\"release\"]}'); print(f'Snapshot: {d[\"latest\"][\"snapshot\"]}')"
}

get_paper() {
    echo "=== PaperMC ==="
    curl -s https://api.papermc.io/v2/projects/paper | \
        python3 -c "import json,sys; d=json.load(sys.stdin); print('Versions:', d['versions'][-5:])"
}

get_purpur() {
    echo "=== Purpur ==="
    curl -s https://api.purpurmc.org/v2/purpur | \
        python3 -c "import json,sys; d=json.load(sys.stdin); print(f'Current: {d[\"metadata\"][\"current\"]}'); print(f'Builds for 26.1.2: {len(d[\"versions\"][\"26.1.2\"][\"builds\"])} builds')"
}

get_velocity() {
    echo "=== Velocity ==="
    curl -s https://api.papermc.io/v2/projects/velocity | \
        python3 -c "import json,sys; d=json.load(sys.stdin); print('Versions:', d['versions'])"
}

case "${1:-all}" in
    mojang|minecraft) get_mojang ;;
    paper) get_paper ;;
    purpur) get_purpur ;;
    velocity) get_velocity ;;
    all)
        get_mojang
        echo ""
        get_paper
        echo ""
        get_purpur
        echo ""
        get_velocity
        ;;
    *) echo "Usage: $0 [mojang|paper|purpur|velocity|all]" ;;
esac