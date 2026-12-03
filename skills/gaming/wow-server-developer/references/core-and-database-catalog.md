# Core & Database Script Catalog — Verified September 2026

Per-core tech-stack documentation and a full catalog of ready-to-run scripts (Eluna Lua, modules, C++ patches) and database scripts (base schemas, updates, conversion tooling) for every supported WoW expansion.

**Status legend:** ✅ actively maintained · 🟡 maintenance mode · 🔴 dormant/legacy

---

## 1. TrinityCore (3.3.5 / cata_classic / master)

**Repo:** https://github.com/TrinityCore/TrinityCore
**Branches (verified Aug 31 2026):** `master` = **12.1.0 (Midnight)** · `3.3.5` = WotLK 3.3.5a (12340) · `cata_classic` = Cata Classic 4.4.2 (60895). Both `master` and `cata_classic` received commits Aug 31 2026; `3.3.5` Aug 30 2026 — all active.

| Aspect | 3.3.5 branch | cata_classic branch | master branch |
|---|---|---|---|
| Client | 3.3.5a (12340) | 4.4.2 (60895) | 12.1.0 (Midnight) |
| Auth | SRP6 (SHA-1) | GRUNT | GRUNT + SHA-256 |
| Data files | DBC / MPQ | DBC+DB2 / MPQ | DB2 (WDC5+) / CASC |
| World DB | **TDB 335.25xx** (monthly series, e.g. TDB 335.25101 = Oct 2025 rev 1; check Releases → Assets for newest) | shipped in repo `sql/base` | shipped in repo `sql/base` + `hotfixes` DB |
| MySQL | 5.5+ (5.7/8 OK) | 5.7+ | **8.0 required** |
| Scripting | Eluna (via ElunaTrinityWotlk), C++ hooks | C++ hooks | C++ hooks, DB2 hotfix system |

**Notes for 2026:**
- Midnight (12.0) went live 2026-01-20; TC master tracks 12.1.0.69497. MoP Classic (5.5.x) and Titan Classic (3.80.x) sniffers exist in the ecosystem — TC has **no** official MoP Classic branch; community forks fill that gap.
- TDB 335 is refreshed monthly as `TDB 335.YYMM` — always pull the newest asset, then apply `sql/updates/world` from the repo on top.
- `3.3.5` branch is alive with real commits (Shauren, Aug 2026) — not frozen. Pull before compiling.
- C++ module pattern: `src/server/scripts/` + CMake `scripts/CMakeLists.txt`; custom commands need RBAC sec entry in `auth.rbac_*` tables.

## 2. AzerothCore (WotLK 3.3.5)

**Repo:** https://github.com/azerothcore/azerothcore-wotlk (use `master`, no meaningful "releases" — continuous delivery)
**Status:** ✅ Most actively developed WotLK core in 2026.

| Aspect | Detail |
|---|---|
| Client / Auth | 3.3.5a (12340) / SRP6 (SHA-1) |
| Data files | DBC / MPQ |
| World DB | `acore_world` base + worldserver auto-applies `data/sql/updates` at boot (no manual import) |
| MySQL | 5.7+ / 8.0 / MariaDB 10.2+ |
| Scripting | **mod-eluna** (https://github.com/azerothcore/mod-eluna — first-class module, `modules/` dir) + ALE docs at azerothcore.org/eluna; C++ modules are self-contained dirs with include/exclude confs |
| Build deps | Boost ≥ 1.74, GCC ≥ 9 / Clang, CMake ≥ 3.16 |

**Module ecosystem (drop into `modules/`, enable in `modules/<name>/conf.sh`):**
- **mod-playerbots** (https://github.com/mod-playerbots/mod-playerbots) — the headline 2026 feature: player-like AI bots (dungeons, raids, BGs, auction house). Replacement for old IKE3 playerbots; requires matching AC version.
- **NPCBots** — via pre-merged repo `trickerer/AzerothCore-wotlk-with-NPCBots` (rebased ~weekly; patching AC master yourself is error-prone).
- mod-1v1-arena, mod-cfbg (crossfaction), mod-aoe-loot, mod-transmog, mod-autobalance, mod-eluna, mod-ah-bot, mod-individual-progression, mod-solocraft, mod-beast-master, mod-duel-reset, mod-guild-house, mod-progression-system — all catalogued at https://www.azerothcore.org/catalogue.html

**Eluna path difference:** AC puts Eluna scripts in `lua_scripts/` at the **bin/env root** (same rule as TC — CWD-dependent loading; start worldserver from the dir containing `lua_scripts/`).

## 3. CMaNGOS (Vanilla / TBC / WotLK)

**Repos:** https://github.com/cmangos — `mangos-classic` (1.12.1), `mangos-tbc` (2.4.3), `mangos-wotlk` (3.3.5a)
**Status:** ✅ active (`mangos-tbc` commits Sep 2 2026). Educational focus, blizzlike accuracy, lower overhead than TC/AC.

| Aspect | Detail |
|---|---|
| Auth | SRP6 (SHA-1) — protocol name `SRP6` in realmlist |
| Databases | `realmd` (auth) + `mangos<ver>` (world) + `characters` — **names differ from TC** (`realmd` not `auth`) |
| World DBs | per-branch: `classic-db` (UDB lineage), `tbc-db`, `wotlk-db` — install via `InstallFullDB.sh` from the matching `-db` repo |
| Scripting | **Eluna supported on all three** (merge via https://github.com/ElunaLuaEngine mods; cmangos has eluna branches); C++ scripting via ScriptDev2-style `scriptdev2` |
| Eluna path | `lua_scripts/` next to `mangosd` binaries (CWD rule) |

**Gotchas:** table names diverge from TC (`creature_template` column subset, `command` table, `gossip_menu_option` uses `option_text` vs TC `option_text` OK but `id` vs `OptionID` renames have bitten pack imports — see tc-schema-conversion reference). Playerbots for CMaNGOS exist as `mangos-wotlk` with `playerbots` branch (community), less maintained than AC's mod-playerbots.

## 4. vMaNGOS (progressive Vanilla)

**Repo:** https://github.com/vmangos/core — ✅ active
Progressive core 1.2 → 1.12 (auth/db per-era), own DB packs (`vmangos/db`). Best-in-class Vanilla content accuracy (brotalnia DB). Eluna merge available. Uses `realmd`/`mangos`/`characters` DB names. Choose when the project is authentic-progression Vanilla.

## 5. The-Cataclysm-Preservation-Project (Cata 4.3.4)

**Repo:** https://github.com/The-Cataclysm-Preservation-Project/TrinityCore — ✅ still the only maintained 4.3.4 core (org commits Jul 2026)
**Also:** `kenpb/TCPP` — standalone community packaging of the same core.

| Aspect | Detail |
|---|---|
| Client / build | 4.3.4 (15595) |
| Auth | **GRUNT** (encrypted SRP6), SHA-1 verifier BINARY(40). Client-side `Battle.net-64.dll` LOCAL_VERIFY_HASH blocks naive patches — use TCPPClientDownloader (https://github.com/Geigerkind/TCPPClientDownloader) or x86 client |
| Data files | DBC + DB2 mixed / MPQ |
| Databases | `auth` / `characters` / `world` (TC-style names); world base SQL ships in repo `sql/base`; no TDB equivalent — content DB is community-maintained (UDB-434 for CMaNGOS Cata, `mangosthree` suite for MaNGOS Three) |
| MySQL | 5.6+ |
| Scripting | **No Eluna support.** C++ scripts only (`src/server/scripts/`); AI-written work must go through C++ + recompile or SmartAI in `smart_scripts` |
| Build deps | Boost (1.74+ for recent commits), CMake, MySQL dev libs; 64-bit Linux builds are first-class now |

**Cata 4.3.4 cross-check:** for Cata 4.3.4 (GRUNT, build 15595) keep auth tooling on GRUNT, not BNet; the 64-bit client's `Battle.net-64.dll` integrity check blocks connection patching (see the Cata auth notes in SKILL.md).

## 6. SkyFire 548 (MoP 5.4.8)

**Repo:** https://github.com/ProjectSkyfire/SkyFire_548 — 🟡 semi-active (issues triaged Aug 2026; sporadic commits; Discord support channel). Only MoP option.
| Aspect | Detail |
|---|---|
| Client / build | 5.4.8 (18414) |
| Auth | GRUNT-era login, SHA-1 verifier |
| Data | Pure DB2 (WDB2) / MPQ |
| Databases | `auth`/`characters`/`world` TC-style; world DB ships in repo |
| MySQL | 5.6+ |
| Scripting | Built-in Eluna in ProjectSkyfire tree (legacy merge) + C++; expect API gaps vs TC 3.3.5 Eluna |

Forks: `Lopfest/SkyFire.548` (content fixes), `4jb/SkyFire-MoP` (limited support). Treat all as best-effort; test critical systems before promising to clients.

## 7. Eluna engine (cross-core)

**Engine:** https://github.com/ElunaLuaEngine/Eluna · **API docs:** https://elunaluaengine.github.io/ · **Official example scripts:** https://github.com/ElunaLuaEngine/Scripts
**Integration matrix 2026:** AzerothCore = mod-eluna module (best supported) · TrinityCore 3.3.5 = ElunaTrinityWotlk merged repo · CMaNGOS = eluna branches per expansion · TC cata/master + TCPP = **none** · SkyFire 548 = built-in legacy.
Event IDs and API surface differ per core — always check this skill's pitfall list before writing (ElunaDocs.txt event IDs are wrong for TC).

---

# SCRIPT CATALOG — Ready to Run

## Eluna Lua (WotLK 3.3.5 — TC/AC/CMaNGOS)

**Bundled with this skill** (`references/eluna-advanced-scripts.md`, `references/gossip-npc-reference.md`, `references/item-teleporter-eluna-pattern.md`): multi-page teleporter, text-input gossip, weather NPC, multi-vendor, buff/heal/trainer NPCs, kill announcer with streaks, chat command system, zone effects, runtime spawning, DB access from Lua, timers.

**Official & proven community:**

| Script | Type | Source | Notes |
|---|---|---|---|
| Dynamic Teleporter (official) | Eluna | https://github.com/ElunaLuaEngine/Scripts | Canonical teleporter pattern; adapt categories |
| Transmogrifier (Rochet2) | Eluna | https://github.com/ElunaLuaEngine/Scripts | Set `SAY_X` strings; needs no DB tables |
| AOE Loot | Eluna | https://github.com/laasker/lua_aoe_loot | Mass loot; QoL for solo/fun realms |
| Black Market AH (MoP backport) | Eluna | https://github.com/Youpeoples/Black-Market-Auction-House | Needs Eluna+AIO client mod for UI |
| Guild Warz | Eluna | https://github.com/BlackWolfsDen | Territory PvP |
| Classless/Beastmaster/Deathstone pack | Eluna | https://github.com/SmokeRover/DWrath-ELUNA-3.3.5a | Fun-realm systems |
| treetrees pack (teleporter, enchanter, class vendor…) | Eluna | https://github.com/treetrees/Eluna-Trinity-Scripts-Pack | Large grab-bag; review before import |
| Isidorsson/Cloticc scripts | Eluna | https://github.com/Cloticc/Eluna-scripts | TC + AC compatible, clean |
| NPCBots Autobalance companion | C++ patch | https://github.com/trickerer/Autobalance_for_NPCBots | Scales dungeons for bot groups |
| Daily Quest Reset example | Eluna | https://rip-wow.com (Eluna Scripts Hub, 2026 articles) | Vote-reward & custom vendor NPCs with full walkthroughs |

**Script hubs:** rip-wow.com Eluna Scripts Hub (newest, 2026) · mmopro.org/lua · ac-web.org forums · ownedcore WoW Emulation releases.

## AzerothCore modules (3.3.5)

| Module | Source |
|---|---|
| Playerbots (headline 2026) | https://github.com/mod-playerbots/mod-playerbots |
| NPCBots pre-merged AC repo | https://github.com/trickerer/AzerothCore-wotlk-with-NPCBots |
| 1v1 Arena | https://github.com/azerothcore/mod-1v1-arena |
| Cross-faction BG/Duels | https://github.com/azerothcore/mod-cfbg |
| Full catalogue (30+ modules) | https://www.azerothcore.org/catalogue.html |

## C++ patches (TC 3.3.5)

| Patch | Source | Notes |
|---|---|---|
| NPCBots (trickerer) | https://github.com/trickerer/Trinity-Bots | TC 3.3.5; 10 classes + 9 WC3 hero classes; ~weekly rebases |
| Solo LFG | https://github.com/TrinityCore/TrinityCoreCustomChanges `3.3.5-lfgsolo` | Dungeon finder for solo players |
| Skip DK start area | https://github.com/acidmanifesto/TC-Custom-Scripts | QoL |
| Free flight paths (C++) | see `references/flight-paths-and-riding.md` § C++ patch | DB alternative exists |

## Database script sources (per core)

| Core | Base DB | Updates |
|---|---|---|
| TC 3.3.5 | **TDB 335.25xx** from Releases → Assets (`TDB_full_world_335.25xxxx.7z`; import the `_full` variant first time) | `sql/updates/world/*.sql` from repo, in order |
| AC | `data/sql/base/db_world/` from repo | **auto-applied** from `data/sql/updates` at worldserver boot |
| CMaNGOS | `InstallFullDB.sh` from `cmangos/{classic,tbc,wotlk}-db` | `mangos<exp>/sql/updates` |
| vMaNGOS | `vmangos/core/sql` (+ brotalnia DB packs) | repo update dirs |
| TCPP 4.3.4 | `sql/base/` in repo + community content (UDB-434 for CMaNGOS-Cata, `mangosthree` suite) | repo `sql/updates` |
| SkyFire 548 | world DB in repo root | repo update dirs |
| Auth DB (all TC-lineage) | `sql/base/auth` | auto/`sql/updates/auth` |

**Cata 4.3.4 content note:** no monthly TDB equivalent — TCPP base + community packs are the sources; always schema-check imports (see Community SQL Pack pitfalls in SKILL.md).

---

# DATABASE SCRIPT TOOLING (bundled with this skill)

| Tool / Script | Location | Purpose |
|---|---|---|
| Mega-SQL-Pack converter | `scripts/convert-mega-sql.py` | Character-by-character SQL column/value surgery for importing TC-schema packs into mismatched schemas (regex breaks on quoted parens — this is why) |
| DBC item injector | `scripts/add_item_to_dbc.py` | Add custom items to Spell/Item DBCs |
| MPQ builder | `scripts/create_mpq.c` | Build MPQ archives for custom client data |
| Schema conversion guide | `references/tc-schema-conversion.md` | Column renames/removals/additions for pack imports |
| TC→TC migration guide | `references/trinitycore-schema-migration.md` | Cross-version table mapping |
| SQL dump inspection | `references/sql-dump-inspection.md` | Pre-import audit workflow |
| Community pack compat matrix | `references/community-sql-pack-schema-compat.md` | Which mega-pack files import on which core |
| SQL examples library | `references/sql-examples.md` | creature/item/quest templates, loot, spawns, character/auth/admin queries |
| Community scripts & mods DB | `references/community-scripts-and-mods.md` | 50+ entries with URLs + install steps |

---

# VERSION SELECTION CHEAT SHEET (2026)

| Goal | Pick |
|---|---|
| Fastest path to a modern, scriptable WotLK realm with player-like bots | **AzerothCore + mod-playerbots + mod-eluna** |
| WotLK with C++ NPCBots and TC tooling | **TC 3.3.5 + trickerer Trinity-Bots + ElunaTrinityWotlk** |
| Blizzlike authenticity (Vanilla/TBC) | **CMaNGOS** (or vMaNGOS for progressive Vanilla) |
| Cata 4.3.4 (project standard) | **TCPP** — C++/SmartAI only, no Eluna |
| MoP 5.4.8 | **SkyFire 548** (best-effort) |
| Midnight/current retail emulation | **TC master 12.1.0** (C++ only, experimental content) |
