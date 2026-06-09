# WoW Emulator Live API Endpoints & Response Formats

Verified May 2026. Use these to check current versions and build numbers programmatically.

## TrinityCore GitHub API

**Repo:** `TrinityCore/TrinityCore`

**Latest releases:**
`https://api.github.com/repos/TrinityCore/TrinityCore/releases`

**Branches:**
`https://api.github.com/repos/TrinityCore/TrinityCore/branches`

**Branch + latest commit:**
`https://api.github.com/repos/TrinityCore/TrinityCore/commits?sha=master`

**Key branches:**
- `master` → Retail (The War Within 12.x) — experimental
- `3.3.5` → WotLK (3.3.5a) — stable
- `cata_classic` → Cataclysm Classic (4.4.x)
- `wotlk_classic` → WotLK Classic — may be deprecated

## AzerothCore GitHub API

**Repo:** `azerothcore/azerothcore-wotlk`

**Latest release:**
`https://api.github.com/repos/azerothcore/azerothcore-wotlk/releases/latest`

**Latest commits:**
`https://api.github.com/repos/azerothcore/azerothcore-wotlk/commits?per_page=5`

## Trinity Database (TDB)

**Latest release:**
`https://api.github.com/repos/TrinityCore/TDB/releases/latest`

**All releases:**
`https://api.github.com/repos/TrinityCore/TDB/releases`

**Assets include:** TDB world database SQL files for specific game builds.

## CMaNGOS

**Classic repo:**
`https://api.github.com/repos/cmangos-classic/cmangos-classic/releases`

**TBC repo:**
`https://api.github.com/repos/cmangos-tbc/cmangos-tbc/releases`

**WotLK repo:**
`https://api.github.com/repos/cmangos-wotlk/cmangos-wotlk/releases`

## MaNGOS

**Version-specific repos:**
- `mangoszero/mangoszero` — Vanilla 1.12.1
- `mangosone/mangosone` — TBC 2.4.3
- `mangostwo/mangostwo` — WotLK 3.3.5a
- `mangosthree/mangosthree` — Cata 4.3.4
- `mangosfour/mangosfour` — MoP 5.4.8

**Releases endpoint pattern:**
`https://api.github.com/repos/mangos{VERSION}/mangos{VERSION}/releases/latest`

## Popular Modules

| Module | GitHub API |
|--------|------------|
| mod-playerbots | `https://api.github.com/repos/mod-playerbots/mod-playerbots/releases` |
| mod-eluna (Lua) | `https://api.github.com/repos/ElunaLuaEngine/Eluna/releases` |
| Keira3 | `https://api.github.com/repos/azerothcore/Keira3/releases/latest` |
| mod-ollama-chat | `https://api.github.com/repos/azerothcore/mod-ollama-chat/releases` |

## GitHub Rate Limits

- Unauthenticated: 60 requests/hour per IP
- Authenticated: 5000 requests/hour
- Add `?per_page=100` for pagination

## Response Parsing Examples

```bash
# Get latest TrinityCore release tag
curl -s https://api.github.com/repos/TrinityCore/TrinityCore/releases/latest | \
  python3 -c "import json,sys; print(json.load(sys.stdin)['tag_name'])"

# Get latest commit on master branch
curl -s https://api.github.com/repos/TrinityCore/TrinityCore/commits?sha=master | \
  python3 -c "import json,sys; print(json.load(sys.stdin)[0]['sha'][:7])"

# Get latest TDB version
curl -s https://api.github.com/repos/TrinityCore/TDB/releases/latest | \
  python3 -c "import json,sys; print(json.load(sys.stdin)['tag_name'])"
```