---
name: wow-server-emulator
description: "Comprehensive World of Warcraft private server emulator guide — covers all emulator cores (TrinityCore, AzerothCore, MaNGOS, CMaNGOS, SkyFire, ArcEmu, OregonCore, Cataclysm Preservation Project), every expansion from Vanilla through The War Within, repacks, databases (TDB), tools (Keira3, Eluna), scripting, Docker deployment, building from source, and community resources. Current for June 2026."
tags: [world-of-warcraft, wow, gaming, server, emulator, trinitycore, azerothcore, mangos, private-server]
platforms: [linux, macos, windows]
version: 1.6.0
author: Eplisium
created_by: agent
metadata:
  hermes:
    tags: [world-of-warcraft, wow, gaming, server, emulator, trinitycore, azerothcore, mangos, private-server]
---

# World of Warcraft Server Emulator — Complete Guide

Everything you need to run a WoW private server — emulator cores, expansion versions, databases, scripting, tools, repacks, building from source, Docker, and community resources.

## When to Use This Skill

- Setting up a WoW private server (any expansion)
- Choosing the right emulator core for a WoW version
- Building emulators from source
- Database management and editing
- Scripting (C++, Lua/Eluna, SmartAI)
- Custom content creation
- Performance tuning and troubleshooting
- Finding repacks and community resources

## Quick Decision Guide

**"What emulator should I use?"**

| Expansion | WoW Version | Recommended Core | Alternative |
|-----------|-------------|-----------------|-------------|
| **Classic / Vanilla** | 1.12.1 | **CMaNGOS Classic** | MaNGOS Zero |
| **The Burning Crusade** | 2.4.3 | **CMaNGOS TBC** | OregonCore, MaNGOS One |
| **Wrath of the Lich King** | 3.3.5a | **AzerothCore** | TrinityCore 3.3.5, MaNGOS Two |
| **Cataclysm (original)** | 4.3.4 | **Cataclysm Preservation Project** | MaNGOS Three |
| **Cataclysm Classic** | 4.4.2 | **TrinityCore cata_classic** | — |
| **Mists of Pandaria** | 5.4.8 | **SkyFire 548** | MaNGOS Four |
| **Warlords of Draenor** | 6.x | Limited support | — |
| **Legion** | 7.3.5 | Limited support | — |
| **Battle for Azeroth** | 8.x | Experimental | — |
| **Shadowlands** | 9.x | Experimental | — |
| **Dragonflight** | 10.x | In development | — |
| **The War Within** | 11.x / 12.x | **TrinityCore master** | Early stage |

**AzerothCore** is the go-to for WotLK — largest community, most modules, best documentation. **TrinityCore** is the only core actively tracking retail WoW (master branch = The War Within 12.0.5).

---

## 1. Emulator Cores — Full Comparison

### Tier 1: Actively Maintained, Production-Ready

#### TrinityCore ⭐ 10,581

The most feature-complete WoW emulator. Only core actively tracking retail WoW.

- **GitHub:** github.com/TrinityCore/TrinityCore
- **Language:** C++
- **Database:** MySQL/MariaDB + TDB (Trinity Database)
- **Branches and supported versions:**
  - `master` → **12.0.5.67602** (The War Within) — early/experimental
  - `3.3.5` → **3.3.5a build 12340** (WotLK) — stable, mature
  - `cata_classic` → **4.4.2.60895** (Cataclysm Classic)
  - `wotlk_classic` → WotLK Classic support
- **Scripting:** C++ scripts, SmartAI (SAI), WorldScripts
- **Strengths:** Most complete scripting, active development, large contributor base
- **Best for:** WotLK servers (3.3.5 branch), Cata Classic, cutting-edge retail emulation
- **Latest TDB:** TDB 1200.26021 (2026-02-06)

#### AzerothCore ⭐ 8,415

Community-driven WotLK emulator with modular architecture. Best ecosystem for custom content.

- **GitHub:** github.com/azerothcore/azerothcore-wotlk
- **Language:** C++
- **Database:** MySQL/MariaDB (acore_world, acore_characters, acore_auth)
- **Supported version:** **3.3.5a build 12340** (WotLK)
- **Scripting:** C++, SmartAI, **Eluna Lua scripting**
- **Key modules (via GitHub):**
  - `mod-playerbots` (779 stars) — AI-controlled player bots
  - `mod-individual-progression` (224 stars) — progressive content unlocking
  - `mod-transmog` (166 stars) — transmogrification system
  - `mod-autobalance` (146 stars) — auto-scale content to group size
  - `mod-ollama-chat` (92 stars) — AI-powered NPC chat via LLM
  - `mod-challenge-modes` (60 stars) — challenge mode dungeons
  - `mod-arac` (54 stars) — All Races All Classes
- **Strengths:** Modular design, easiest to customize, largest WotLK community
- **Best for:** WotLK servers with custom content, learning WoW emulation
- **Wiki:** github.com/azerothcore/wiki (124 stars)

#### Cataclysm Preservation Project (TrinityCore Fork)

Community fork of TrinityCore specifically for **4.3.4 original Cataclysm**. Not the same as TrinityCore's `cata_classic` branch (which targets 4.4.2 Cataclysm Classic).

- **GitHub:** github.com/The-Cataclysm-Preservation-Project/TrinityCore
- **Branch:** `master` → **4.3.4** (original Cataclysm, build 15595)
- **Language:** C++
- **Database:** MySQL/MariaDB + TDB
- **Status:** Actively maintained, community-driven
- **Key difference from mainline TrinityCore:** Focused purely on 4.3.4 preservation with fixes and improvements specific to original Cataclysm content (pre-Cataclysm Classic changes)
- **Best for:** 4.3.4 Cataclysm servers that want original Cataclysm content, not the Classic re-release
- **Build:** Same CMake process as mainline TrinityCore
- **Local build:** See `references/cata-preservation-project-build.md` for build notes

### Tier 2: Maintained, Specific Version Focus

#### MaNGOS ⭐ 3,104

The original WoW emulator (since 2005). Modular architecture with version-specific repos.

- **GitHub:** github.com/mangos/MaNGOS (master info repo)
- **Language:** C++
- **Database:** MySQL/MariaDB
- **Cores (separate repos):**
  - `mangosZero` → **1.12.1** (Vanilla/Classic)
  - `mangosOne` → **2.4.3** (TBC)
  - `mangosTwo` → **3.3.5a** (WotLK)
  - `mangosThree` → **4.3.4** (Cataclysm)
  - `mangosFour` → **5.4.8** (MoP)
  - `mangosFive` → **6.x** (WoD) — experimental
- **Scripting:** C++, ScriptDev3, EventAI, Eluna (Lua)
- **Strengths:** Clean codebase, educational, covers most expansions
- **Best for:** Vanilla/TBC servers, learning emulator architecture

#### CMaNGOS (ContinuedMaNGOS)

Community fork of MaNGOS with active maintenance and fixes.

- **GitHub:** github.com/cmangos (classic, tbc, wotlk repos)
- **Supported versions:**
  - `classic` → **1.12.1** (Vanilla)
  - `tbc` → **2.4.3** (TBC)
  - `wotlk` → **3.3.5a** (WotLK)
- **Scripting:** C++, ScriptDev2, SAI
- **Strengths:** More actively maintained than original MaNGOS, good Vanilla/TBC option
- **Best for:** Vanilla and TBC servers with a stable, well-tested core

### Tier 3: Niche / Historical

#### SkyFire ⭐ 549

Mists of Pandaria emulator.

- **GitHub:** github.com/ProjectSkyfire/SkyFire_548
- **Supported version:** **5.4.8** (MoP)
- **Status:** Less active development, community-maintained
- **Best for:** MoP servers when MaNGOS Four isn't sufficient

#### ArcEmu ⭐ 377

Legacy WotLK emulator.

- **GitHub:** github.com/arcemu/arcemu
- **Supported version:** **3.3.5a** (WotLK)
- **Status:** Historical/legacy, not actively developed
- **Best for:** Historical reference, learning

#### OregonCore ⭐ 162

Burning Crusade emulator.

- **GitHub:** github.com/OregonCore/OregonCore
- **Supported version:** **2.4.3** (TBC)
- **Status:** Community-maintained
- **Best for:** TBC servers

---

## 2. WoW Expansion Reference

| Expansion | Version | Build | Client | Best Emulator |
|-----------|---------|-------|--------|---------------|
| Classic (Vanilla) | 1.12.1 | 5875 | 1.12.1 | CMaNGOS Classic, MaNGOS Zero |
| The Burning Crusade | 2.4.3 | 8606 | 2.4.3 | CMaNGOS TBC, OregonCore |
| Wrath of the Lich King | 3.3.5a | 12340 | 3.3.5a | **AzerothCore**, TrinityCore |
| Cataclysm (original) | 4.3.4 | 15595 | 4.3.4 | **Cataclysm Preservation Project**, MaNGOS Three |
| Cataclysm Classic | 4.4.2 | 60895 | 4.4.2 | TrinityCore cata_classic |
| Mists of Pandaria | 5.4.8 | 18414 | 5.4.8 | SkyFire, MaNGOS Four |
| Warlords of Draenor | 6.x | — | 6.x | Limited |
| Legion | 7.3.5 | — | 7.3.5 | Limited |
| Battle for Azeroth | 8.x | — | 8.x | Experimental |
| Shadowlands | 9.x | — | 9.x | Experimental |
| Dragonflight | 10.x | — | 10.x | In development |
| The War Within | 11.x/12.x | 67602 | 12.0.5 | TrinityCore master (early) |

**Reality check:** WotLK (3.3.5a) has the most mature emulation. Cata and MoP are playable but less complete. Legion+ emulation is in early stages — expect missing content and bugs.

---

## 3. Building from Source

### Prerequisites (All Cores)

| Dependency | Version | Purpose |
|-----------|---------|---------|
| **C++ Compiler** | GCC 11+ / Clang 14+ / MSVC 2022 | Core compilation |
| **CMake** | 3.16+ | Build system |
| **MySQL/MariaDB** | 8.0+ / 10.6+ | Database |
| **OpenSSL** | 1.1+ / 3.0+ | Encryption |
| **Boost** | 1.74+ (AzerothCore) / 1.74+ (TrinityCore) | C++ libraries |
| **Git** | 2.x | Source control |

### Linux Build (Ubuntu/Debian) — AzerothCore Example

```bash
# Install dependencies
# (apt install build-essential cmake git libmysqlclient-dev libssl-dev libboost-all-dev)

# Clone source
# (git clone https://github.com/azerothcore/azerothcore-wotlk.git --depth 1)

# Build
# (cd azerothcore-wotlk && mkdir build && cd build)
# (cmake .. -DCMAKE_INSTALL_PREFIX=/opt/azerothcore -DTOOLS=0 -DSCRIPTS=dynamic)
# (make -j$(nproc) && make install)
```

### Linux Build — TrinityCore Example

```bash
# Clone with submodules
# (git clone https://github.com/TrinityCore/TrinityCore.git --branch 3.3.5 --depth 1)
# (cd TrinityCore && git submodule update --init --depth 1)

# Build
# (mkdir build && cd build)
# (cmake .. -DCMAKE_INSTALL_PREFIX=/opt/trinity -DTOOLS=1 -DWITH_WARNINGS=0)
# (make -j$(nproc) && make install)
```

### Windows Build

1. Install Visual Studio 2022 (Community edition)
2. Install CMake, MySQL, OpenSSL, Boost
3. Clone repo, open in VS or use CMake GUI
4. Configure and generate, then build

### Docker

**CMaNGOS Docker** (github.com/Byloth/cmangos-docker) — ready-to-use Docker images for CMaNGOS.

**AzerothCore Docker** — community Docker Compose setups available on GitHub.

**BotsPlusPlus** (github.com/timothystewart6/BotsPlusPlus) — TrinityCore 3.3.5a Docker container with NPC bots pre-configured.

---

## 4. Database Setup

### Database Structure

All cores use a similar 3-database architecture:

| Database | Purpose | Contents |
|----------|---------|----------|
| **auth** (realmd) | Authentication | Accounts, realmlist, bans |
| **characters** | Player data | Characters, inventories, progress |
| **world** | Game world | NPCs, quests, items, spells, maps |

### AzerothCore Database Names

- `acore_auth` — authentication
- `acore_characters` — character data
- `acore_world` — world data

### TrinityCore Database Names

- `auth` — authentication
- `characters` — character data
- `world` — world data
- `hotfixes` — retail data patches (master branch)

### TDB (Trinity Database)

TrinityCore's official world database. Versioned releases tied to game builds.

- **Latest:** TDB 1200.26021 (2026-02-06) for retail master
- **Latest 3.3.5a:** TDB 335.25101 (2025-10-21)
- **Download URL pattern:** `https://github.com/TrinityCore/TrinityCore/releases/download/TDB<build>.<rev>/TDB_full_world_<build>.<rev>_<date>.7z`
  - **Pitfall:** the release *name* has a space (e.g. `TDB 335.25101`) but the URL *tag* does NOT (e.g. `TDB335.25101`). URL-encoding the space returns 404. See pitfall #20.
- **Update process:** TrinityCore has a built-in auto-updater that applies SQL migrations on startup

### Database Import Process

```sql
-- Create databases
CREATE DATABASE `world` DEFAULT CHARACTER SET UTF8MB4;
CREATE DATABASE `characters` DEFAULT CHARACTER SET UTF8MB4;
CREATE DATABASE `auth` DEFAULT CHARACTER SET UTF8MB4;

-- Create user
CREATE USER 'trinity'@'localhost' IDENTIFIED BY 'password';
GRANT ALL PRIVILEGES ON `world`.* TO 'trinity'@'localhost';
GRANT ALL PRIVILEGES ON `characters`.* TO 'trinity'@'localhost';
GRANT ALL PRIVILEGES ON `auth`.* TO 'trinity'@'localhost';
FLUSH PRIVILEGES;
```

Most cores include auto-updaters that handle SQL migrations on startup. No manual import needed after initial setup.

---

## 5. Key Tools

### Keira3 ⭐ 414

Web-based database editor for AzerothCore. The best tool for editing game data without raw SQL.

- **GitHub:** github.com/azerothcore/Keira3
- **Features:**
  - Edit creatures, quests, items, spells, gossip, conditions
  - Visual quest chain editor
  - Loot table editor
  - Creature AI (SmartAI) editor
  - SQL preview before applying changes
  - Cross-platform (Electron app)
- **Install:** Download from GitHub releases or build from source
- **Usage:** Connect to your MySQL database, browse and edit game data

### Eluna (Lua Scripting Engine) ⭐ 439

Lua scripting engine for WoW emulators. Allows writing scripts without recompiling.

- **GitHub:** github.com/ElunaLuaEngine/Eluna
- **Supported cores:** AzerothCore (mod-eluna), TrinityCore, MaNGOS
- **Features:**
  - Write creature AI, quest scripts, spell handlers in Lua
  - Hot-reload without server restart
  - Full API for game objects (Player, Creature, Item, GameObject)
  - Event-driven system
- **Example:**
```lua
-- Simple creature greeting script
local function OnGossipHello(event, player, creature)
    player:GossipMenuAddItem(0, "Hello! Welcome to the server.", 0, 1)
    player:GossipSendMenu(1, creature)
end

RegisterCreatureGossipEvent(CREATURE_ID, 1, OnGossipHello)
```

### WowPacketParser ⭐ 504

Parse WoW packet captures (sniffs) to extract game data.

- **GitHub:** github.com/TrinityCore/WowPacketParser
- **Purpose:** Convert packet captures into SQL inserts for database population
- **Use case:** Reverse-engineering retail game data for emulator databases

### Map/VMap/MMap Extractors

Extractors pull map geometry, visual maps, and pathfinding data from the game client.

- **All cores include extractors** — built alongside the server
- **mapextractor** — extracts terrain data (.map files)
- **vmapextractor** — extracts visual map data (.vmap files)
- **mmaps_generator** — generates movement/pathfinding maps (.mmap files)
- **Required:** You need the matching game client version

### Connection Patcher

Patches the WoW client to connect to custom realmlists.

- Various community tools available on GitHub
- Some cores include built-in connection patching
- Alternative: Edit `realmlist.wtf` in the client's WTF folder

---

## 6. Client Setup

### Realmlist Configuration

Edit `realmlist.wtf` in the WoW client's `WTF/` folder:

```
set realmlist 127.0.0.1
```

For remote servers, replace `127.0.0.1` with the server's IP or domain.

Some clients use `Config.wtf` instead:
```
SET realmlist "127.0.0.1"
```

### Account Creation

Most cores support console/CLI account creation:

```
# In the worldserver console:
# (account create <username> <password>)
# (account set gmlevel <username> 3 -1)  -- Set GM level 3 (Administrator)
```

### GM Command Reference

| Command | Description |
|---------|-------------|
| `.gm on` | Enable GM mode (invisible, fly) |
| `.gm off` | Disable GM mode |
| `.additem <id> [count]` | Add item to inventory |
| `.learn <spell_id>` | Learn a spell |
| `.levelup [levels]` | Level up character |
| `.tele <location>` | Teleport to location |
| `.npc add` | Spawn NPC at cursor |
| `.quest add <id>` | Add quest to log |
| `.reload <table>` | Reload database table |
| `.server restart <seconds>` | Schedule server restart |
| `.announce <message>` | Server-wide announcement |
| `.ban account <name> <duration> <reason>` | Ban account |
| `.kick <name>` | Kick player |

---

## 7. Repacks

Repacks are pre-compiled, pre-configured server packages — no build process required.

### Pros and Cons

| | Repacks | Building from Source |
|-|---------|---------------------|
| **Setup time** | Minutes | Hours |
| **Customization** | Limited | Full control |
| **Updates** | Depends on repack author | Always latest |
| **Learning** | Minimal | Deep understanding |
| **Stability** | Varies | You control it |
| **Recommended for** | Quick testing, learning | Production servers |

### Where to Find Repacks

- **GitHub** — Search for "wow repack" + version
- **ChromieCraft** (chromiecraft.com) — AzerothCore-based progressive server, open source
- **Community Discords** — TrinityCore and AzerothCore Discord servers
- **r/wowservers** — Reddit community for private server discussion

### Notable Repacks

| Repack | Core | Version | Notes |
|--------|------|---------|-------|
| **ChromieCraft** | AzerothCore | 3.3.5a | Progressive content unlocking, open source |
| **BotsPlusPlus** | TrinityCore | 3.3.5a | Docker-based, includes NPC bots |
| **AzerothPanel** | AzerothCore | 3.3.5a | Web-based management panel |

### Recommendation

For production servers, **always build from source**. Repacks are great for:
- Quick testing and evaluation
- Learning the basics before building yourself
- Running a small LAN server for friends

---

## 8. Scripting Systems

### SmartAI (SAI)

Event-based scripting system used by TrinityCore and AzerothCore. Define NPC behavior through database entries (no recompilation needed).

**Events:** EnterCombat, JustDied, KilledUnit, Spawned, Update (timed), etc.
**Actions:** CastSpell, SetPhase, SummonCreature, MoveTo, Talk, etc.
**Targets:** Self, Victim, RandomPlayer, etc.

Best for: Simple to moderate NPC AI, quest scripts, boss mechanics.

### C++ Scripts

Full-power scripting via compiled C++ code. Required for complex boss mechanics and custom systems.

- **Instance scripts** — dungeon/raid encounters
- **Creature scripts** — complex AI
- **World scripts** — global event handlers
- **Spell scripts** — custom spell behavior

Best for: Complex raid bosses, custom game systems, anything requiring performance.

### Eluna (Lua)

Lua scripting engine (see Tools section). Hot-reloadable, no recompilation needed.

Best for: Custom events, NPC interactions, quest scripts, rapid prototyping.

**For the full recipe (file layout, hot-reload, full event ID table, API cheat sheet, worked example, gotchas) see `references/eluna-scripting-recipes.md` and pitfalls #39 + #40 in §16.**

### ScriptDev2 / ScriptDev3

Pre-written C++ script libraries for dungeon/raid encounters.

- **ScriptDev2** — used by CMaNGOS
- **ScriptDev3** — used by MaNGOS (github.com/mangos/ScriptDev3)
- AzerothCore and TrinityCore include their own built-in script libraries

---

## 9. Configuration

### worldserver.conf (Key Settings)

```ini
# Network
WorldServerPort = 8085
BindIP = "0.0.0.0"

# Database
LoginDatabaseInfo     = "127.0.0.1;3306;trinity;password;auth"
WorldDatabaseInfo     = "127.0.0.1;3306;trinity;password;world"
CharacterDatabaseInfo = "127.0.0.1;3306;trinity;password;characters"

# Performance
MapUpdateInterval = 100          # ms between map updates
ChangeWeatherInterval = 600000   # Weather change timer

# Gameplay
MaxPlayerLevel = 80              # WotLK max
StartLevel = 1
StartGold = 0
InstantFlightPaths = 0           # 1 = skip flight path animation
MaxPrimaryTradeSkill = 2         # Max professions

# Security
PlayerBot.AccountLimit = 10
Warden.Enabled = 1               # Anti-cheat

# Rates
Rate.XP.Kill = 1
Rate.XP.Quest = 1
Rate.XP.Explore = 1
Rate.Drop.Item.Poor = 1
Rate.Drop.Item.Normal = 1
Rate.Drop.Item.Uncommon = 1
Rate.Drop.Item.Rare = 1
Rate.Drop.Item.Epic = 1
Rate.Drop.Item.Legendary = 1
Rate.Reputation.Gain = 1
Rate.Honor = 1
```

### authserver.conf / realmd.conf

```ini
# LoginServerPort = 3724
# BindIP = "0.0.0.0"
# Database connection settings (same pattern as worldserver)
```

---

## 10. Performance Tuning

### MySQL/MariaDB Optimization

```ini
# /etc/mysql/mariadb.conf.d/60-wow-server.cnf
[mysqld]
innodb_buffer_pool_size = 2G      # 50-70% of available RAM
innodb_log_file_size = 256M
innodb_flush_log_at_trx_commit = 2
innodb_flush_method = O_DIRECT
max_connections = 100
query_cache_size = 0               # Disable on MariaDB 10.1+
query_cache_type = 0
table_open_cache = 4000
thread_cache_size = 16
```

### Hardware Requirements

| Players | CPU | RAM | Storage | Notes |
|---------|-----|-----|---------|-------|
| 1-10 | 2 cores | 4GB | SSD 20GB | Local testing |
| 10-50 | 4 cores | 8GB | SSD 50GB | Small community |
| 50-200 | 8 cores | 16GB | NVMe 100GB | Medium server |
| 200-500 | 8+ cores | 32GB | NVMe 200GB | Large server |
| 500+ | 16+ cores | 64GB+ | NVMe 500GB+ | Enterprise |

### Linux System Tuning

Same sysctl optimizations as any game server:
- Increase socket buffer sizes (`net.core.rmem_max`, `net.core.wmem_max`)
- Increase connection backlog (`net.core.somaxconn`)
- Enable TCP reuse (`net.ipv4.tcp_tw_reuse`)
- Increase file limits for the server user

---

## 11. Best Communities & Resources

### Official Project Resources

| Resource | URL | Notes |
|----------|-----|-------|
| **AzerothCore Wiki** | wiki.azerothcore.org | Best documentation in the scene |
| **AzerothCore Discord** | discord.gg/gPGn5Yj | Very active, helpful community |
| **TrinityCore Wiki** | trinitycore.info | Build guides, configuration |
| **TrinityCore Discord** | discord.gg/trinitycore | Active development discussion |
| **MaNGOS** | getmangos.eu | Forums, guides, downloads |
| **CMaNGOS** | cmangos.net | Community hub |

### Networking & Security

**Firewall Rules:**
```bash
# Ubuntu/Debian ufw example
ufw allow 3724/tcp  # Auth server
ufw allow 8085/tcp  # World server
ufw allow 8086/tcp  # SOAP (if enabled)
ufw allow 3306/tcp  # MySQL (local only or VPN)
```

**Remote Access Options:**
- **VPN (ZeroTier/Tailscale)** — Best for private servers with friends
- **SSH tunnel** — Secure admin access without exposing DB port
- **ngrok/cloudflared** — Temporary tunnel for testing (not production)

**Realmlist for Remote Servers:**
Edit `WTF/realmlist.wtf` in client:
```
set realmlist your-server-ip-or-domain.com
```
Or use the `patch-realmlist.sh` script in the scripts directory.

### Monitoring & Troubleshooting

**Log patterns to watch in `logs/worldserver.log`:**
- `SQL` errors — Database connectivity or version mismatch
- `Missing` — Missing DBC/map files (run extractors)
- `Segmentation fault` — Core crash, check compatibility
- `Player::Update` — Performance issue, high player count

**Health check commands:**
- `.server info` — Shows connected players, uptime, memory
- `.debug play` — Shows packet processing stats
- Check `characters` database: `SELECT * FROM characters LIMIT 5;`

**Common log locations:**
- AzerothCore: `logs/authserver.log`, `logs/worldserver.log`, `logs/server.log`
- TrinityCore: Same structure
- DB logs: `/var/log/mysql/error.log` or MariaDB equivalent

---

## 12. WSL-Specific Workflows

### Running Extractors on WSL with Windows-Client

**Problem:** WoW extractors need the Windows client files, but require Linux execution.

**Solution:** Share the Windows client folder with WSL and run extractors from Linux:

```bash
# On Windows: Share your WoW client folder
# The Windows client at C:\Games\WoW-3.3.5\ is accessible at /mnt/c/Games/WoW-3.3.5/

# On WSL - run extractors against Windows client
cd /mnt/c/Games/WoW-3.3.5
/opt/azerothcore/bin/mapextractor      # Generates .map files
/opt/azerothcore/bin/vmapextractor    # Generates .vmap files
/opt/azerothcore/bin/mmaps_generator  # Generates .mmap files

# Copy results to Linux server data directory
cp -r maps /opt/azerothcore/data/
cp -r vmaps /opt/azerothcore/data/
cp -r mmaps /opt/azerothcore/data/
```

**Performance tip:** Extractors are faster on WSL2 with ext4. Use `wsl --shutdown && wsl` before extraction to clear caches.

### WSL Filesystem Optimization

```bash
# Add to /etc/wsl.conf for better performance
# [interop]
# appendWindowsPath = false  # Prevents slow Windows path lookups

# Mount Windows drives with metadata for proper permissions
sudo mount -t drvfs C: /mnt/c -o metadata,uid=rue,gid=rue
```

### WSL Database Access

MySQL/MariaDB runs natively on WSL — no issues. For remote DB access:

```ini
# worldserver.conf - use localhost for WSL-native DB
LoginDatabaseInfo = "127.0.0.1;3306;acore;password;acore_auth"
```

---

## 13. Automation Scripts

Ready-to-use scripts are available in `scripts/` directory. See the skill folder at `/home/rue/.hermes/skills/gaming/wow-server-emulator/scripts/`.

### build-azerothcore.sh

```bash
#!/usr/bin/env bash
# Usage: ./build-azerothcore.sh [--install PREFIX] [--branch BRANCH]
# Builds AzerothCore from source with sensible defaults

set -e
SOURCE_DIR="${SOURCE_DIR:-$HOME/src/azerothcore-wotlk}"
INSTALL_PREFIX="${INSTALL_PREFIX:-/opt/azerothcore}"

# Clone or update source
if [[ ! -d "$SOURCE_DIR" ]]; then
    git clone https://github.com/azerothcore/azerothcore-wotlk.git --branch "${BRANCH:-master}" --depth 1 "$SOURCE_DIR"
else
    cd "$SOURCE_DIR" && git pull origin "$BRANCH"
fi

cd "$SOURCE_DIR" && mkdir -p build && cd build
cmake .. -DCMAKE_INSTALL_PREFIX="$INSTALL_PREFIX" -DTOOLS=0 -DSCRIPTS=dynamic -DWITH_WARNINGS=0
make -j$(nproc) && make install
```

### build-trinitycore.sh

```bash
#!/usr/bin/env bash
# Usage: ./build-trinitycore.sh [--install PREFIX] [--with-eluna]
# Builds TrinityCore 3.3.5a from source with Eluna support (optional).

set -e
SOURCE_DIR="${SOURCE_DIR:-$HOME/src/TrinityCore}"
INSTALL_PREFIX="${INSTALL_PREFIX:-/opt/trinitycore}"
USE_ELUNA="${USE_ELUNA:-0}"

# Clone (Eluna fork has Eluna pre-merged; vanilla TC requires patching)
if [[ "$USE_ELUNA" == "1" ]]; then
  REPO="https://github.com/ElunaLuaEngine/ElunaTrinityWotlk.git"
  BRANCH="master"   # Eluna TC only has master, no 3.3.5 branch tag
else
  REPO="https://github.com/TrinityCore/TrinityCore.git"
  BRANCH="3.3.5"
fi

if [[ ! -d "$SOURCE_DIR" ]]; then
  git clone --branch "$BRANCH" --depth 1 "$REPO" "$SOURCE_DIR"
fi
cd "$SOURCE_DIR" && git submodule update --init --depth 1

mkdir -p build && cd build

# MariaDB shim: see templates/FindMySQL.cmake
# On Debian/Ubuntu, MariaDB ships no MySQLConfig.cmake so the default
# find_package(MySQL) fails. Copy the shim here before running cmake.
cp "$SOURCE_DIR/../templates/FindMySQL.cmake" . 2>/dev/null || true

cmake .. -DCMAKE_INSTALL_PREFIX="$INSTALL_PREFIX" \
         -DTOOLS=1 -DWITH_WARNINGS=0 -DSCRIPTS=static \
         -DUSE_COREPCH=1 -DUSE_SCRIPTPCH=1 \
         -DCMAKE_MODULE_PATH="$PWD"
make -j$(nproc) && make install
```

**Note for Debian/Ubuntu + MariaDB hosts:** The default `find_package(MySQL)` fails because MariaDB ships no `MySQLConfig.cmake`. Before running cmake, drop `templates/FindMySQL.cmake` into the build dir and append `-DCMAKE_MODULE_PATH="$PWD"` to the cmake invocation. See pitfall #19.

### backup-wow-db.sh

```bash
#!/usr/bin/env bash
# Usage: ./backup-wow-db.sh [--keep-days N]
# Backs up all WoW databases and map files

TIMESTAMP=$(date +%Y%m%d-%H%M%S)
TARGET_DIR="${BACKUP_DIR:-$HOME/backups}/wow-${TIMESTAMP}"
mkdir -p "$TARGET_DIR"

# Backup both AC and TC database conventions
for DB in acore_auth acore_characters acore_world auth characters world; do
    mysqldump -u root --single-transaction "$DB" > "$TARGET_DIR/${DB}.sql" 2>/dev/null || true
done

# Backup map data
tar -czf "$TARGET_DIR/data.tar.gz" /opt/azerothcore/data/maps /opt/azerothcore/data/vmaps 2>/dev/null || true

# Clean up old backups
find "${BACKUP_DIR:-$HOME/backups}" -name "wow-*" -mtime +"${KEEP_DAYS:-7}" -delete
```

### wsl-extractor.sh

```bash
#!/usr/bin/env bash
# Usage: ./wsl-extractor.sh /mnt/c/Path/To/WoW/Client
# Runs map/vmap extraction on Windows client from WSL

CLIENT_DIR="$1"
SERVER_DIR="${SERVER_DIR:-/opt/azerothcore}"

cd "$CLIENT_DIR"
"$SERVER_DIR/bin/mapextractor"
"$SERVER_DIR/bin/vmapextractor"
"$SERVER_DIR/bin/mmaps_generator" || true

# Copy to server data directory
cp -r maps vmaps mmaps "$SERVER_DIR/data/"
```

### systemd Service Files

See `scripts/azerothcore-auth.service` and `scripts/azerothcore-world.service` for production deployment templates.

### Docker Compose (scripts/docker-compose.yml)

For containerized development/testing with env file support:
```yaml
# Create .env file:
# MYSQL_ROOT_PASSWORD=your_root_password
# MYSQL_USER_PASSWORD=your_acore_password
# 
# Then: docker-compose up -d
```

---

## 14. Web Admin Panels

Most WoW server admins eventually want a real-time dashboard: live status, start/stop buttons, a tailing console, online players, and resource metrics. The community tools (AzerothPanel, etc.) are heavyweight and tied to specific cores. A minimal custom panel is ~500 lines of Node.js and 1000 lines of frontend and gives you everything you need.

**Reference implementation:** `/home/rue/wow-servers/valkyriewow/admin-panel/` — full source, README, screenshot, and systemd service example. Built June 2026 for ValkyrieWoW (WotLK 3.3.5a TC+Eluna). Tested and working.

### Architecture (the pattern works for any core)

```
┌─────────────┐   HTTP/Socket.IO   ┌─────────────────┐
│  Browser UI │ ─────────────────► │  Node.js        │
│  (vanilla)  │ ◄───────────────── │  Express server │
└─────────────┘   live events      │  + Socket.IO    │
                                    │  + chokidar     │
                                    │  + mysql2       │
                                    └────┬──────┬─────┘
                                         │      │
                        ┌────────────────┘      └────────────┐
                        ▼                                   ▼
              ┌──────────────────┐               ┌─────────────────┐
              │ worldserver FIFO │               │  MySQL/MariaDB  │
              │   /tmp/ws_input  │               │  auth/char/world│
              │   (start.sh)     │               └─────────────────┘
              └──────────────────┘
                        ▲
                        │ tail (chokidar)
              ┌─────────┴────────┐
              │  log files       │
              │  logs/*.log      │
              │  bin/Auth.log    │
              └──────────────────┘
```

### Tech stack (battle-tested)

| Layer | Choice | Why |
|-------|--------|-----|
| **Backend** | Node.js + Express 5 | Lightweight, easy to ship |
| **Real-time** | Socket.IO 4 | Auto-reconnect, room-based subscriptions, both WS and long-poll fallback |
| **Log tailing** | chokidar (usePolling:true, interval:400ms) | Reliable across WSL/network mounts where native fs.watch misses events |
| **MySQL** | mysql2/promise pool | Per-DB pool (auth, characters, world) for online players + realmlist |
| **Host metrics** | systeminformation (CPU/RAM/disk/net host-level) **+** `ps` for per-PID | See pitfall #33 |
| **Frontend** | Vanilla HTML/CSS/JS + Cinzel font from Google Fonts | No build step, no framework churn |

### Asset URLs (real, working, no API key)

- **WoW class icons** — `https://wow.zamimg.com/images/wow/icons/medium/class_<name>.jpg` (Blizzard's CDN via Wowhead). Working names: `class_warrior, class_paladin, class_hunter, class_rogue, class_priest, class_deathknight, class_shaman, class_mage, class_warlock, class_druid, class_demonhunter`.
- **WoW class colors** (used by Wowhead/WoWHead armory — copy these exactly):
  - Warrior `#C79C6E`, Paladin `#F58CBA`, Hunter `#ABD473`, Rogue `#FFF569`, Priest `#FFFFFF`
  - Death Knight `#C41F3B`, Shaman `#0070DE`, Mage `#69CCF0`, Warlock `#9482C9`
  - Druid `#FF7D0A`, Demon Hunter `#A330C9`
- **WoW tooltip-style palette**: gold `#FFD100`, gold-deep `#A8740A`, epic purple `#A335EE`, rare blue `#4A90E2`, horde red `#B30000`, alliance blue `#0078FF`.
- **Display font**: `Cinzel` from Google Fonts (the closest free Trajan Pro analog).

### Minimal API surface

| Endpoint | What it does |
|----------|--------------|
| `GET /api/status` | auth/world PIDs, uptimes, CPU, RAM, port-listening, online players |
| `GET /api/players` | Online characters: name, race, class, level, zone, guild |
| `GET /api/realm` | Realm info from `realmlist` (3.3.5a schema only — see pitfall #34) |
| `GET /api/config` | Parsed rates from `worldserver.conf` |
| `GET /api/host` | Host CPU/RAM/disk/net snapshot |
| `GET /api/logs/:name` | Tail last N lines of a log file |
| `POST /api/start` | Calls `start-server.sh` |
| `POST /api/stop` | Calls `stop-server.sh` |
| `POST /api/restart` | Calls stop, waits 4 s, calls start |
| `POST /api/command` | Writes line to worldserver FIFO `/tmp/ws_input` |
| `POST /api/announce` | Writes `server message <text>` to FIFO |
| `POST /api/backup` | Calls `backup-wow.sh` |

WebSocket emits: `status`, `players`, `metrics`, `log` (per-line as files grow). Subscribed via `socket.emit('subscribe-logs')`.

### Security note

A bare admin panel has **no auth**. Do not expose it to the public internet without a reverse proxy (nginx + basic auth, Cloudflare Tunnel with Access, etc.). On a home LAN with WSL port forwarding, it's fine.

For the full architecture, including the Socket.IO log-streaming code (chokidar byte-position tracking), the FIFO command writer, the MySQL pool setup, and the frontend sparkline canvas code, see `references/web-admin-panel.md`. For a working reference implementation, see `/home/rue/wow-servers/valkyriewow/admin-panel/`.

---

## 15. Troubleshooting

### Common Build Errors

| Error | Fix |
|-------|-----|
| `CMake Error: Could not find Boost` | Install libboost-all-dev, set BOOST_ROOT |
| `MySQL not found` | Install libmysqlclient-dev, set MYSQL_INCLUDE_DIR |
| `OpenSSL not found` | Install libssl-dev, set OPENSSL_ROOT_DIR |
| `fatal error: mysql.h` | Missing MySQL dev headers — install -dev package |
| `undefined reference to boost::` | Linker can't find Boost libs — check BOOST_ROOT |

### Common Runtime Issues

| Issue | Fix |
|-------|-----|
| Can't connect to server | Check realmlist.wtf IP, check auth DB realmlist table, check firewall port 3724+8085 |
| "Realm not found" | Realmlist table has wrong address — update `address` field in `realmlist` table |
| Characters stuck | Check characters DB, use `.character delete` or direct SQL |
| NPCs missing | World DB not imported correctly — re-import or check for SQL errors |
| Spells not working | Check spell_dbc table, some spells need C++ script support |
| Server crashing on startup | Check logs/, usually DB version mismatch or missing DBC files |
| DBC/map files missing | Run extractors on the correct game client version |

### DBC/Map/VMap Extraction Issues

- **Must use matching client version** — 3.3.5a extractors need a 3.3.5a client
- **Run extractors from the client's root directory**
- **Maps folder goes in server's data directory**
- **VMaps are optional but recommended** for line-of-sight checks
- **MMaps are optional but recommended** for pathfinding

---

## 16. Pitfalls

1. **Client version must match emulator version exactly** — 3.3.5a server needs 3.3.5a client
2. **Don't mix cores and databases** — TDB is for TrinityCore, AzerothCore has its own DB
3. **Always extract DBC/Maps from the correct client** — wrong version = crashes
4. **WotLK (3.3.5a) is the sweet spot** — most mature emulation, best community support
5. **Retail emulation (11.x/12.x) is experimental** — expect missing content and bugs
6. **Don't use repacks for production** — build from source for stability and updates
7. **MySQL character encoding must be UTF8MB4** — or you'll get broken quest text and NPC names
8. **Firewall must allow ports 3724 (auth) and 8085 (world)** — plus 8086 for SOAP if enabled
9. **Back up your database before applying updates** — migrations can fail
10. **Eluna scripts go in `lua_scripts/` folder** — and are hot-reloadable
11. **SmartAI entries are in the `smart_scripts` table** — not in C++ code
12. **When searching for user WoW projects, check `/home/rue` first** — scanning `/mnt/c`, `/mnt/d`, `/mnt/e` with `find` times out on large drives. Use `find /home/rue -maxdepth 5 -iname "*keyword*"` before resorting to `/mnt/*` scans.
13. **MariaDB version check fails with TrinityCore** — MariaDB reports protocol version 5.5.5, TrinityCore requires >= 5.7. Patch `DatabaseWorkerPool.cpp` to lower `MIN_MYSQL_SERVER_VERSION` to `50500u`. See `cata-fun-realm` skill's `references/mariadb-version-fix.md`.
14. **TrinityCore config reads from install/etc/, not build dir** — After building, copy `.conf` files to `<install-prefix>/etc/` or the server errors on startup.
15. **Extractor make targets differ from directory names** — `make vmap4extractor` (not `vmap4_extractor`), `make vmap4assembler` (not `vmap4_assembler`). Use `make help | grep extract` to find correct names.
16. **TCPP 4.3.4 connection_patcher cannot bypass BNet-64.dll's internal integrity check** — `Battle.net-64.dll` has an Authenticode signature AND an internal `LOCAL_VERIFY_HASH` self-check (visible via `strings`: "VERIFYING_HASH = TRUE/FALSE", "LOCAL_VERIFY_HASH CORRUPT_FILE Download is disabled, aborting check."). The connection_patcher modifies BNet/Signature/Portal/RSA offsets in the DLL but does NOT update the internal hash whitelist or rebuild the signature. When the integrity check fails, the BNet DLL cannot load `.auth` modules and the client falls back to raw Battle.net protocol (first byte 0x40 instead of 0x00 GRUNT) — exactly the "Client Disconnect reason:8 in 20-30ms with empty Auth.log" symptom. **The official fix is `client_launcher_64.exe` + `client_patcher_64.dll`** (runtime patcher that hooks the DLL before the integrity check runs), but these are Windows-only builds — `src/tools/CMakeLists.txt` has `if (WIN32) add_subdirectory(client_launcher/client_patcher)` guard, so `make client_launcher_64` on WSL returns "No rule to make target". No prebuilt binaries are shipped in TCPP releases. WSL users must either: (a) try the x86 (32-bit) client which has different offsets and may not have this issue, (b) build `client_launcher_64` on a Windows VM with VS2022+CMake+OpenSSL+Boost, or (c) switch to WotLK 3.3.5a (no BNet DLL). See `cata-fun-realm` skill's `references/bnet-dll-integrity-check.md` for full diagnosis.
17. **TCPP connection_patcher on Linux writes to `~/.wine/drive_c/...`, not the actual filesystem** — the patcher is hardcoded to assume a WINE environment. For WSL setups where the real Windows cache lives at `/mnt/c/ProgramData/Blizzard Entertainment/Battle.net/Cache/`, you must `rm -rf ~/.wine/drive_c/ProgramData && ln -s /mnt/c/ProgramData ~/.wine/drive_c/ProgramData` before running the patcher — otherwise the patched `.auth` files are written to a stub directory the BNet client never sees. Also: TCPP AuthModules repo already ships pre-patched `.auth` files at the correct paths with SHA-256 matching the filename, so re-running the connection_patcher's Password patch is a no-op — just `cp -r` from the AuthModules repo to the Windows cache.
18. **TrinityCore SRP6 verifier algorithm** (3.3.5a, Eluna TC fork `ElunaLuaEngine/ElunaTrinityWotlk` master branch) — when registering accounts directly in the auth DB instead of via `account create`, the verifier must match TC's exact algorithm or login fails with "[AuthChallenge] account X tried to login with invalid password!" even though the account IS found:
    ```
    v = g ^ SHA1(salt || SHA1(UPPER(username) || ":" || UPPER(password))) mod N
    g = 7
    N = 894B645E89E1535BBDAD5B8B290650530801B18EBFBB5E8FAB3C82872A3E9BB7  (32 bytes)
    ```
    CRITICAL GOTCHA — **`BigNumber::ToByteArray<32>()` defaults to LITTLE-ENDIAN** (see `src/common/Cryptography/BigNumber.h` line 126: `ToByteArray(bool littleEndian = true) const`). Store the verifier as 32 bytes **LITTLE-ENDIAN** in the `account.verifier` BINARY(32) column. Python: `pow(g, x, N).to_bytes(32, 'little')` — **NOT `'big'`**. Using big-endian byte-reverses the verifier and every login attempt fails with "invalid password" while the account is correctly found. The WoW client computes its proof using the password the user typed (no uppercasing of password), so the user MUST type the password in the exact case used to compute the verifier. Since `AccountMgr::CreateAccount` uppercases both username and password via `Utf8ToUpperOnlyLatin` before computing the verifier, the user must type the password in whatever case was used to register. **Simplest workflow: just use the worldserver console `account create <user> <pass>` and `account set password <user> <newpass>` commands — they use TC's own code path and produce bit-exact verifiers, sidestepping all of this.** For scripting, write a tiny C++ tool that calls `Trinity::Crypto::SRP6::MakeRegistrationData(username, password)` directly — link against `build/src/common/libcommon.a` + `build/dep/fmt/libfmt.a` + `-lssl -lcrypto`. Source file: `src/common/Cryptography/Authentication/SRP6.h` and `SRP6.cpp`. See `references/srp6-account-registration.md` for the full bit-exact generator and SQL.
19. **MariaDB doesn't ship a CMake config file** — `find_package(MySQL COMPONENTS lib)` fails on Debian/Ubuntu MariaDB installs even with `libmariadb-dev` installed (only `mariadb_config` is provided). Symptom: `CMake Error: The link interface of target "mysql" contains: MySQL::MySQL but the target was not found`. Fix: provide a `FindMySQL.cmake` shim in your build dir that calls `mariadb_config --include --libs --version` and creates the `MySQL::MySQL` imported target manually, then pass `-DCMAKE_MODULE_PATH=<path>` to cmake. A working shim is in `references/find-mysql-mariadb-shim.md`. Triggers on every TC/AzerothCore/MaNGOS build on Linux distros that default to MariaDB (Ubuntu, Debian, Mint, etc.).
20. **ChromieCraft and other modified clients have stripped map tiles** — the worldserver's startup check in `World.cpp` (around line 1631) calls `MapManager::ExistMapAndVMap` for racial starting zones; if ANY tile is missing it logs "Map file 'X' does not exist!" and FATAL-crashes with "Unable to load critical files - server shutting down !!!". ChromieCraft (and TCPP Cata) strip some unused tiles. Patch to warn-and-continue: change the chained `||` to set a bool flag, then `TC_LOG_WARN` instead of `TC_LOG_FATAL + exit(1)`. Players can still create characters in zones that have map data; only the missing-tile zones won't load. The worldserver will start fine, but you may see `Could not load VMAP name:...` errors at runtime for any zone whose tile is missing. After patching, rebuild `make worldserver -j$(nproc) && make install`. See `references/stripped-client-fix.md` for the exact patch.
21. **TrinityCore logging behavior depends on whether stdout is a TTY** — when authserver/worldserver are started with stdout redirected (e.g. `nohup ./bin/authserver > logs/authserver.log 2>&1 &` or `./bin/worldserver 2>&1 | tee logs/worldserver.log`), TC writes to stdout (so your tee'd log captures everything). When started with stdout attached to a terminal, TC's `LogsDir` setting in `authserver.conf`/`worldserver.conf` takes effect — the default empty value means logs go to the binary's directory as `Auth.log`/`Server.log` (or whatever `LogsDir` points to). **When debugging "why can't I log in", check the log file your launch script writes to (most setups use `logs/authserver.log` and `logs/worldserver.log`).** The auth log shows: `'IP' [AuthChallenge] account X tried to login with invalid password!` (account found but SRP6 mismatch) vs. the absence of any entry (account not found at all).
22. **Default `DataDir = "."` breaks when worldserver runs from anywhere other than the install-prefix root** — the worldserver exits with `ALL required *.dbc files (114) not found by path: ./dbc` if its CWD is not the install prefix. Fix: set `DataDir = "/absolute/path/to/data"` in `worldserver.conf` (e.g. `/home/rue/wow-servers/<realm>/data`). This is independent of the .conf file's location.
23. **Eluna for TrinityCore ships as a pre-merged fork, not a module** — the canonical Eluna+TC fork is `ElunaLuaEngine/ElunaTrinityWotlk` (master branch only — there's no `3.3.5` branch tag, just `master` which is on 3.3.5a). Clone master directly: `git clone --depth 1 https://github.com/ElunaLuaEngine/ElunaTrinityWotlk.git`. The LuaEngine is a git submodule at `src/server/game/LuaEngine`; `git submodule update --init --depth 1` to fetch it.
24. **Background process tracking won't see forked child processes** — when you start a server with `terminal(background=true)`, the tracker records the parent shell + `tee` pipeline, not the actual binary. `process(action='list')` shows empty. The binary IS running — verify with `ps aux | grep <name>` and `ss -tlnp` for listening ports. Likewise, writing to the tracked session's stdin may fail with "stdin not available" because `tee` has already consumed it; use a FIFO or SQL/admin commands instead (see pitfall #25).
25. **Use a FIFO for programmatic worldserver console access** — the worldserver reads from stdin. Attach a named pipe (FIFO) before launch to send GM commands from any shell:
    ```bash
    mkfifo /tmp/ws_input
    ./bin/worldserver < /tmp/ws_input > logs/worldserver.log 2>&1 &
    # From anywhere:
    echo "server info" > /tmp/ws_input
    echo "account set password admin NEWPASS" > /tmp/ws_input
    echo "server shutdown 5" > /tmp/ws_input
    ```
    The FIFO stays open and reusable — no need to be in the worldserver's terminal. Combine with `cronjob` or shell scripts for automated admin tasks. This is also the only reliable way to send commands when the worldserver is running under `nohup` (since `kill -SIGINT` works but is fragile).
26. **TrinityCore SRP6 verifier uses SHA-1, not SHA-256** — `src/common/Cryptography/Authentication/SRP6.cpp::CalculateVerifier` does `v = g ^ SHA1(salt || SHA1(UPPER(user) || ":" || UPPER(pass))) mod N` with `g=7` and the exact 32-byte N `894B645E89E1535BBDAD5B8B290650530801B18EBFBB5E8FAB3C82872A3E9BB7`. (SHA-256 looks plausible — same digest length, both "secure" — but produces verifiers that authserver silently rejects with `'account X tried to login with invalid password!'`.) The WoW client side uses SHA-1 too. See `scripts/create_tc_account.py`.
27. **TrinityCore uppercases username at registration AND login, but NOT password** — `AccountMgr::CreateAccount` calls `Utf8ToUpperOnlyLatin` on both `username` and `password` before hashing for the verifier. `AuthSession` uppercases the username on login (so users can type any case for it) but does NOT uppercase the password. Result: the user must type the password in the EXACT case used at registration. **Easiest convention: pick a case (all-caps, all-lowercase, or no letters at all) and tell users the password in the same case.** Bit-exact script-based account creation is the only way to avoid this if you need mixed-case passwords — see pitfall #18.
28. **Realmlist is configured in the auth DB `realmlist` table, NOT in `worldserver.conf`** — there is no `RealmName` setting in the worldserver config. The realm name, address, port, icon, timezone, and gamebuild are all columns of the `realmlist` table in the auth database. Update via SQL: `UPDATE realmlist SET name='YourRealm', address='1.2.3.4', port=8085, gamebuild=12340 WHERE id=1;`. The `address` field is what the client connects to for the world port — make sure it matches what the client can reach.
29. **WSL2 → Windows client: `127.0.0.1` works AND is more stable than the eth0 IP** — with default `localhostForwarding=true` in WSL (the default), the Windows WoW client connecting to `127.0.0.1:3724` is automatically forwarded to the WSL2 instance's authserver. This is simpler than telling users to use the WSL2 eth0 IP (which **changes on every WSL restart** — WSL2 assigns a new /20 subnet on `wsl --shutdown` or reboot). Configure the realmlist as `set realmlist 127.0.0.1` and forget about IP drift. Verify with `Test-NetConnection -ComputerName 127.0.0.1 -Port 3724` from Windows PowerShell. If `127.0.0.1` doesn't work (older WSL, custom config), the eth0 IP from `hostname -I` (e.g. `172.18.7.247`) also works — bind auth+world to `0.0.0.0` inside WSL2 in both cases. The auth.log will show the source IP as `127.0.0.1` (forwarded) regardless of which address the client used. See `references/wsl2-networking.md`.
30. **mmaps_generator MUST run from the data directory** — `./bin/mmaps_generator` looks for `./maps/` (note: relative path, no absolute). Running it from the install prefix or any other directory fails immediately with "maps directory is empty or does not exist". Always `cd data/` first. Total runtime ~10 min on 32 cores, produces ~2GB of `.mmap`/`.mmtile` files.
31. **Use `nohup ... &` for persistent servers, not `terminal(background=true)`** — `terminal(background=true)` is fine for short-lived processes you want to monitor, but the parent shell + `tee` pipeline dies when the controlling agent process ends. For a server that should survive across many conversation turns, use:
    ```bash
    nohup ./bin/authserver > logs/authserver.log 2>&1 &
    nohup ./bin/worldserver < /tmp/ws_input > logs/worldserver.log 2>&1 &
    disown  # optional, detaches from current shell's job table
    ```
    Then verify with `ps aux | grep -E "(authserver|worldserver)"` and `ss -tlnp | grep -E ":(3724|8085)"`. To stop: `pkill -TERM -f bin/authserver; pkill -TERM -f bin/worldserver`. See `references/wsl2-networking.md` for a complete `start-server.sh` / `stop-server.sh` template.
32. **`pgrep -f "bin/authserver"` matches the bash wrapper, not the C++ binary** — when you start a TC/AzerothCore server with `nohup ... &` or `... | tee logs/...`, `pgrep -f bin/authserver` returns the parent bash + tee pipeline PIDs (which use 5–20 MB) instead of the actual binary (1.3 GB for worldserver). Symptom: a "process is running" check passes but CPU/RAM readings are 0, or the wrong process is killed. **Fix:** use `ps -eo pid=,args= | awk '$2 == "./bin/<name>"' { print $1 }'` to match by the second column (the executable path), or equivalently `ps -eo pid=,comm= | awk '$2 == "<name>"'`. For CPU/RAM metrics, fall back to `ps -p <pid> -o %cpu=,%mem=,rss=`. This generalizes to any C++/native binary started under a shell pipeline. See `references/web-admin-panel.md` for a Node.js implementation.
33. **`systeminformation` Node library doesn't list low-CPU processes reliably** — `si.processLoad('all')` only returns processes with recent CPU activity; idle worldserver/authserver processes (CPU 0%) may be missing entirely. **Fix:** call `si.processes()` for a full list (slower) or just shell out to `ps` for per-PID CPU/RAM as in pitfall #32. Use `systeminformation` only for the host-level metrics (CPU, RAM, disk, network) where it's reliable.
34. **TrinityCore 3.3.5a `realmlist` schema is shorter than the AzerothCore / retail schema** — the canonical columns are `id, name, address, localAddress, localSubnetMask, port, icon, flag, timezone, allowedSecurityLevel, population, gamebuild`. There is **NO** `Region` or `Battlegroup` column in 3.3.5a (those were added for retail/master). Querying with `SELECT Region, Battlegroup FROM realmlist` returns an empty result set on every 3.3.5a server — the failure is silent, not an error, so it's easy to miss. If you copy a `realmlist` query from a generic WoW tutorial, strip those columns. Verify with `DESCRIBE realmlist;` before writing the query.
35. **Admin panel command bar must be the largest, most centered control — small/buried input = "broken" perception** — the worldserver command input is the *primary* control of any WoW admin panel. If you put it in a sidebar, at the bottom of a multi-column dashboard, or with a tiny `TC>` prefix, users will think their commands aren't being sent. Diagnostic chain if a user reports "commands aren't being sent": (1) check the server-side log (`logs/worldserver.log`) for the command echo + response, (2) if present, the backend works — the issue is purely visual, (3) move the command bar to its own "GM Tools" or "Console" view with a huge `TC>` prompt, large input, and prominent SEND button. Same rule for any "primary action" in backend-control UIs: if the user can't see it, they can't tell whether it's broken or hidden. Reference: `references/web-admin-panel.md` § Operational controls must be visually prominent.
36. **Socket.IO rooms are opt-in — a client that never joined the room never receives events sent to it** — if your server uses `io.to('log-stream').emit('log', {...})`, that event only reaches sockets that have explicitly joined the `log-stream` room. `io.emit(...)` is broadcast to all by default, but `.to(room)` is not. The `emit('subscribe-<topic>')` handshake is the canonical pattern. Symptom when missing: first command's response shows up (because the initial REST fetch populates the buffer), but every command after the first silently disappears from the UI even though the server-side log shows the response arriving. Fix: `socket.on('subscribe-logs', () => socket.join('log-stream'))` on the server, `socket.emit('subscribe-logs')` in `socket.on('connect', ...)` on the client. See `references/web-admin-panel.md` § Socket.IO console bug.
37. **Chokidar's `change` event fires faster than your read stream can drain — naive byte-position tracking silently skips bytes** — if `chokidar` fires `change` while your `fs.createReadStream` is still in progress, the `position = newSize` line at the end of the first read clobbers the second read's `start` offset. Symptom: log lines vanish from the live console during heavy output (e.g. worldserver flushing 50KB during map load). Fix: serialize with a `reading` flag and a `pending` flag — if a `change` arrives mid-read, defer it with `setImmediate(drain)` until the current stream's `end` event. See `references/web-admin-panel.md` § Live log streaming.
38. **Hand-build your game-themed assets; don't fetch copyrighted art from external CDNs — but DO use AI image gen for hero/banner/decorative art** — the temptation when building a WotLK-themed UI is to grab the Lich King portrait, official class icons, or Blizzard UI elements from `wow.zamimg.com` or similar. **Don't** for copyrighted content — (a) can't be redistributed even in a self-hosted tool, (b) external CDNs can rate-limit or change URLs, breaking your UI, (c) hand-built SVG is tiny (1-3 KB), infinitely scalable, theme-consistent, and lives with your code. **But** for hero scenes, decorative banners, fantasy-style class icons, and admin portraits, AI image generation (`~/.local/bin/openrouter-img` with `google/gemini-3.1-flash-image-preview`) is the fastest path to "authentic" art — the user explicitly asked for it. Rule: only the WoW class icon set at `https://wow.zamimg.com/images/wow/icons/medium/class_<name>.jpg` is acceptable from external CDNs (community-standard for tooltips for years). Everything else is either hand-built SVG (action icons, status pills, ornaments) or AI-generated (hero art, class-style icons, banners, portraits). See `references/web-admin-panel.md` § AI-generated assets and `references/wotlk-themed-admin-panel.md` for the full asset library recipe.
39. **Eluna Player event IDs are integers — easy to use the wrong one** — `RegisterPlayerEvent(id, handler)` takes an integer, **not** a `PLAYER_EVENT_ON_*` symbol. The names exist only in C++ (`hooks/Hooks.h` `PLAYER_EVENTS_LIST` macro) and are **NOT** exposed as Lua globals. Easy foot-gun: `RegisterPlayerEvent(14, ...)` looks reasonable but `14 = PLAYER_EVENT_ON_MONEY_CHANGE`; the SKILL_CHANGE hook is actually `43`. Always grep the macro for the right ID before writing the call: `grep -E 'PLAYER_EVENT_ON_<NAME>' <eluna-src>/hooks/Hooks.h`. The full 54-event table is in `references/eluna-scripting-recipes.md` § Player event IDs. Also: a few hooks are **mutable** — `PLAYER_EVENT_ON_SKILL_CHANGE` and `ON_GIVE_XP` use the Lua handler's return value as the new value. **Never return a number from those handlers** (return `nil`), or you'll silently mutate the skill/XP gain. Source: `hooks/PlayerHooks.cpp` `OnSkillChange` / `OnGiveXP` use `int valueIndex = lua_gettop(L) - 1; ... ReplaceArgument(skillValue, valueIndex);`.
40. **Eluna `lua_scripts` path is relative to worldserver CWD, not the binary directory** — when the worldserver is started by a `start-server.sh` that does `cd $SERVER_ROOT && nohup ./bin/worldserver ...`, Eluna's `Eluna.ScriptPath = "lua_scripts"` (the default) resolves to `<SERVER_ROOT>/lua_scripts/`, NOT `<SERVER_ROOT>/bin/lua_scripts/` (which exists from the build but is a stub Eluna doesn't read). Create the dir at CWD. The worldserver.log shows the literal config value: `[Eluna]: Searching for scripts in 'lua_scripts'` — if it then says `Loaded and precompiled 0 scripts in N ms`, the path didn't exist when the worldserver started. Fix: (a) create the dir at the CWD-relative path, or (b) set `Eluna.ScriptPath` to an absolute path. Either way, **you must `.reload eluna` (or restart the worldserver) to pick up new files** — `Eluna.ScriptReloader = false` means file changes don't auto-load. Reference: `references/eluna-scripting-recipes.md` § File layout & hot-reload.
41. **Eluna global functions have state restrictions — `GetMapById` is World-state only, not Player state** — Eluna registers global functions with `METHOD_REG_WORLD` or `METHOD_REG_ALL`. Functions restricted to World state only work during script load time, NOT inside gossip handlers, event callbacks, or any Player-state context. `GetMapById(mapId)` is the most commonly hit one — needed for teleporter ground-snap logic which runs inside gossip handlers. Symptom: `attempt to call method 'GetMapById' that does not exist for state: 1` (state 1 = Player state, state 0 = World state). Fix: cache Map objects at script load time in a local table, then use them inside handlers. Only cache continent maps (0, 1, 530, 571) — instance maps are ephemeral. This pattern generalizes: any World-state-only global that returns a persistent object can be cached at load time for Player-state use. See `references/eluna-scripting-recipes.md` § Eluna State Restrictions.

---

## 17. Verification Checklist

After setup, verify:
1. authserver/worldserver processes running
2. Ports 3724 and 8085 listening
3. Logs show successful startup (no SQL errors)
4. Client can connect and see realm in list
5. Can create character and log in
6. NPCs spawn correctly, quests work
7. GM commands functional (`.gm on`, `.server info`)

---

## References

- AzerothCore: github.com/azerothcore/azerothcore-wotlk
- AzerothCore Wiki: wiki.azerothcore.org
- TrinityCore: github.com/TrinityCore/TrinityCore
- TrinityCore Wiki: trinitycore.info
- MaNGOS: getmangos.eu
- CMaNGOS: cmangos.net
- Keira3: github.com/azerothcore/Keira3
- Eluna: github.com/ElunaLuaEngine/Eluna
- SkyFire: github.com/ProjectSkyfire/SkyFire_548
- OregonCore: github.com/OregonCore/OregonCore
- ArcEmu: github.com/arcemu/arcemu
- ChromieCraft: chromiecraft.com
- WowPacketParser: github.com/TrinityCore/WowPacketParser
- mod-playerbots: github.com/mod-playerbots/mod-playerbots
- CMaNGOS Docker: github.com/Byloth/cmangos-docker
- r/wowservers: reddit.com/r/wowservers

---

## References (Skill Files)

- `references/api-endpoints.md` — Live GitHub API endpoints for checking emulator versions, build numbers, and module releases. Query directly for up-to-date information.
- `references/cata-preservation-project-build.md` — Local build notes for the Cataclysm Preservation Project TrinityCore fork (4.3.4) at `~/cata-trinitycore/`.
- `references/srp6-account-registration.md` — Bit-exact SRP6 verifier computation (SHA1, LITTLE-ENDIAN `BigNumber::ToByteArray`) with a tiny C++ tool that links against `libcommon.a` and calls `SRP6::MakeRegistrationData` directly. Use when scripting accounts outside the worldserver console.
- `references/find-mysql-mariadb-shim.md` — Drop-in `FindMySQL.cmake` shim for the MariaDB-on-Debian/Ubuntu `find_package(MySQL)` failure, plus the MariaDB version-check patch.
- `references/web-admin-panel.md` — Full recipe for building a real-time web admin dashboard for any TC/AzerothCore/MaNGOS server. PID detection (ps + awk, not pgrep), FIFO command writer, chokidar byte-position log streaming, online-players query, realmlist query, Socket.IO polling cadence, WoW class icon URLs, class color palette, Cinzel font, drop-in CSS variables, sparkline canvas, systemd service, hand-built SVG asset recipe, **"operational controls must be visually prominent" pitfall**. Reference implementation at `/home/rue/wow-servers/valkyriewow/admin-panel/`.
- `references/wotlk-themed-admin-panel.md` — Specific recipe for a **WotLK frost-and-steel themed** multi-section sidebar admin panel (12 nav items, dashboard + GM tools + server status + database browser). WotLK color palette (extracted from a real reference image), panel/card/ornament CSS recipes, hand-built SVG asset recipes (helm crest, KPI emblems, nav icons, action icons, corner ornaments), multi-line activity chart, view router pattern, GM.log parser regex. Use this when the user wants the "admin product" feel rather than a single-page dashboard.
- `scripts/check-latest-wow.sh` — Quick version checker script for TrinityCore, AzerothCore, TDB, and popular modules.
- `references/wsl2-networking.md` — WSL2 → Windows networking recipe for WoW: finding the WSL2 IP, binding `0.0.0.0`, setting the client realmlist, Windows firewall rules, IP-stability options.
- `references/trinitycore-srp6.md` — Complete SRP6 algorithm reference for TrinityCore account authentication. Documents the exact SHA-1 + N constants (NOT SHA-256!), the case-sensitivity footgun (TC uppercases username at login but NOT password), a Python reference implementation, and a diagnostic checklist for the most common "invalid password" failure modes.
- `references/eluna-scripting-recipes.md` — Eluna Lua scripting patterns for TC/AzerothCore: file layout + hot-reload (`.reload eluna`), full 54-entry WotLK 3.3.5a Player event ID table, API cheat sheet (`Global.SendWorldMessage`, `player:SendBroadcastMessage`, `GetMaxSkillValue`, etc.), WotLK 3.3.5a SkillLine.dbc ID table, color codes, and a complete `skill-max-broadcast` worked example. Pair with pitfalls #39 + #40 in `SKILL.md`.
- `templates/skill-max-broadcast.lua` — Copy-paste starter for a "max a profession → broadcast to the world" Eluna script. Drop into `<SERVER_ROOT>/lua_scripts/` and `.reload eluna`. See the reference above for the full pattern.
- `templates/FindMySQL.cmake` — CMake shim that maps `find_package(MySQL)` to MariaDB's `libmariadb-dev` (no `MySQLConfig.cmake` shipped). Drop into build dir, pass `-DCMAKE_MODULE_PATH`. Works for TC, AzerothCore, MaNGOS, any C++ project on Debian/Ubuntu.
- `scripts/create_tc_account.py` — Python script to create a TrinityCore account with the correct **SRP6-SHA1** verifier (SHA-256 is the common wrong choice — see pitfall #26). Includes case-sensitivity warnings, optional GM-level grant, post-write verification, and a "stuck account" recovery path that clears `failed_logins`/`locked`. Avoids needing the worldserver console.
- `scripts/check-latest-wow.sh` — Quick version checker script for TrinityCore, AzerothCore, TDB, and popular modules.

## Related Skills

- **`cata-fun-realm`** — Full guide for setting up a Pleaseland-style Cataclysm 4.3.4 fun realm with custom gears, NPCs, high rates, PVP areas, and starter rewards.
- **`valkyrie-wotlk-server`** — Operational playbook for a specific 3.3.5a WotLK fun-realm instance on WSL2 (TrinityCore + Eluna). Contains exact paths, MariaDB credentials, GM account, the worldserver FIFO console pattern, and ready-to-use `start-server.sh` / `stop-server.sh` / `restart-worldserver.sh` / `worldserver-cmd.sh` / `backup-wow.sh` scripts. Use as a working template for any new TC+Eluna WotLK private server.