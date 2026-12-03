# ⚔️ World of Warcraft Server Emulator — Hermes Agent Skill

> A comprehensive knowledge base for running WoW private servers — every emulator core, every expansion from Vanilla through Midnight, repacks, databases, scripting engines, tools, Docker, building from source, and community resources.

**Current for December 2026** (versions and TDBs re-verified against GitHub on 2026-12-03)

---

## 🚀 Install

```bash
# Full skill (SKILL.md + references/ + scripts/ + templates/)
hermes skills install Eplisium/hermes-skills/skills/gaming/wow-server-emulator

# Or tap the whole collection
hermes skills tap add Eplisium/hermes-skills
```

---

## 🎯 Quick Start — What Emulator Do I Need?

| Expansion | Version | Recommended Core | Stars |
|-----------|---------|-----------------|-------|
| **Classic / Vanilla** | 1.12.1 | CMaNGOS Classic | — |
| **The Burning Crusade** | 2.4.3 | CMaNGOS TBC | — |
| **Wrath of the Lich King** | 3.3.5a | **AzerothCore** ⭐ | 9,232 |
| **Cataclysm** | 4.3.4 / 4.4.2 | Cata Preservation Project (4.3.4) / TrinityCore `cata_classic` (4.4.2) | — |
| **Mists of Pandaria** | 5.4.8 | SkyFire 548 | 605 |
| **Midnight** | 12.1.5 | TrinityCore master | 10,920 |

**AzerothCore** is the go-to for WotLK — largest community, most modules, best docs. **TrinityCore** is the only core actively tracking retail WoW.

---

## 📋 What's Covered

### 🏗️ Emulator Cores

| Core | Stars | Versions | Focus |
|------|-------|----------|-------|
| **TrinityCore** | 10,920 | WotLK, Cata Classic, Retail | Most complete, tracks retail |
| **AzerothCore** | 9,232 | WotLK 3.3.5a | Modular, best community |
| **MaNGOS** | 3,106 | Vanilla → MoP | Original emulator (since 2005) |
| **CMaNGOS** | — | Vanilla, TBC, WotLK | Active MaNGOS fork |
| **SkyFire** | 605 | MoP 5.4.8 | Mists of Pandaria |
| **ArcEmu** | 379 | WotLK 3.3.5a | Legacy |
| **OregonCore** | 162 | TBC 2.4.3 | Inactive since 2019 |

### 📦 Databases

- **TDB** (Trinity Database) — official TrinityCore world database
- **AzerothCore DB** — acore_world, acore_characters, acore_auth
- **MaNGOS DB** — version-specific databases
- **Keira3** — web-based database editor (470 stars, v3.10.5)

### 🔧 Tools

| Tool | Stars | Purpose |
|------|-------|---------|
| **Keira3** | 414 | Web DB editor for AzerothCore |
| **Eluna** | 458 | Lua scripting engine |
| **WowPacketParser** | 504 | Parse packet captures to SQL |
| **mod-playerbots** | 779 | AI player bots |
| **Connection Patcher** | — | Client realmlist patching |
| **Map/VMap/MMap Extractors** | — | Extract game data from client |

### 📝 Scripting

| System | Type | Best For |
|--------|------|----------|
| **SmartAI (SAI)** | Database-driven | Simple to moderate NPC AI |
| **C++ Scripts** | Compiled | Complex bosses, custom systems |
| **Eluna (Lua)** | Hot-reloadable | Rapid prototyping, events |
| **ScriptDev2/3** | Pre-written C++ | Dungeon/raid encounters |

### 🐳 Deployment

- **Docker** — CMaNGOS Docker, BotsPlusPlus, community setups
- **Building from source** — Full Linux/Windows build guides
- **Repacks** — Pre-configured packages for quick testing

### 🌐 Communities

| Resource | URL |
|----------|-----|
| AzerothCore Wiki | wiki.azerothcore.org |
| AzerothCore Discord | discord.gg/gPGn5Yj |
| TrinityCore Discord | discord.gg/trinitycore |
| r/wowservers | reddit.com/r/wowservers |
| MaNGOS | getmangos.eu |
| ChromieCraft | chromiecraft.com |

---

## 📁 Skill Structure

```
wow-server-emulator/
├── SKILL.md                 # Main skill file (840+ lines)
├── README.md                # This file
├── references/
│   └── api-endpoints.md     # Live GitHub API endpoints
└── scripts/
    ├── build-azerothcore.sh   # Automated build script
    ├── backup-wow-db.sh       # Database backup utility
    ├── wsl-extractor.sh       # WSL map/vmap extraction
    ├── patch-realmlist.sh     # Client realmlist patcher
    ├── check-latest-wow.sh    # Version checker
    ├── docker-compose.yml     # Containerized deployment
    ├── Dockerfile             # AzerothCore Docker image
    └── .env.example           # Environment template
```

---

## 🏷️ Tags

`world-of-warcraft` `wow` `gaming` `server` `emulator` `trinitycore` `azerothcore` `mangos` `private-server`

---

## 📊 Emulator Comparison

### By Maturity

```
WotLK (3.3.5a)     ██████████████████████████████  Production Ready
Cata Classic (4.4.2) ██████████████████░░░░░░░░░░░  Good
MoP (5.4.8)         ██████████████░░░░░░░░░░░░░░░  Playable
Vanilla (1.12.1)    ████████████████████████░░░░░  Stable (older code)
TBC (2.4.3)         ████████████████████████░░░░░  Stable (older code)
Retail (12.x)       ████░░░░░░░░░░░░░░░░░░░░░░░░  Early/Experimental
```

### By Community Activity

| Core | Discord Activity | GitHub Commits | Module Ecosystem |
|------|----------------- |----------------|----------------- |
| AzerothCore | 🔥 Very High | Daily | 30+ modules |
| TrinityCore | 🔥 High | Daily | Built-in scripts |
| MaNGOS | 🟡 Medium | Weekly | ScriptDev3 |
| CMaNGOS | 🟡 Medium | Weekly | ScriptDev2 |
| SkyFire | 🟠 Low | Monthly | Limited |

---

## 🤝 Contributing

WoW emulation evolves fast. Submit a PR or open an issue:

1. Fork this repo
2. Update `SKILL.md` with the latest information
3. Submit a pull request

Version-specific details (build numbers, repo URLs) are documented with source links so they can be verified at any time.

---

## 📄 License

MIT — Use freely, modify as needed.