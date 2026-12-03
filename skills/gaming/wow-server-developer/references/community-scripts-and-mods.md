# Community Scripts & Mods — TrinityCore 3.3.5a

Curated collection of community-made Eluna Lua scripts, SQL modifications, and C++ mods for TrinityCore WotLK private servers. Organized by category with source URLs and application method.

---

## ⭐ NPCBots (trickerer) — AI Party Companions

**The single most popular solo-play modification for WoW private servers.**

**Repos:**
- Mod: https://github.com/trickerer/Trinity-Bots
- Pre-patched TC: https://github.com/trickerer/TrinityCore-3.3.5-with-NPCBots
- Autobalance companion: https://github.com/trickerer/Autobalance_for_NPCBots
- Extended commands (Lua): https://github.com/Day36512/Npcbot_Extended_Commands
- Netherbot addon: Discussion #347 on Trinity-Bots repo

### What It Does

Adds AI-controlled bot NPCs that join your party. They fight, heal, buff, resurrect, equip gear, and can queue dungeons/raids with you. Full class AI for all 10 standard classes + 9 custom WC3-inspired hero classes.

### Classes Available

**Standard (10):** Warrior, Paladin, Hunter, Rogue, Priest, Death Knight, Shaman, Mage, Warlock, Druid

**Custom WC3 Heroes (9):** Blademaster, Sphynx, Archmage, Dreadlord, Spellbreaker, Dark Ranger, Necromancer, Sea Witch, Crypt Lord

### Commands (all `.npcbot` prefix)

| Command | What it does |
|---------|-------------|
| `.npcbot lookup <class#>` | List available bots of that class |
| `.npcbot spawn <creature_link>` | Spawn bot and add to your group |
| `.npcbot remove <target>` | Dismiss a bot |
| `.npcbot role <tank/dps/healer/ranged>` | Assign role |
| `.npcbot spec <spec>` | Change talent spec |
| `.npcbot order cast <name> <spell> <target>` | Force cast (target: me/self/target/mytarget) |
| `.npcbot order distance <value>` | Set follow distance |
| `.npcbot order standstill` | Toggle positioning |
| `.npcbot info` | Show bot gear/stats/talents |
| `.npcbot revive` | Revive dead bot |

Right-click a bot to open gossip menu for gear equipping.

### Installation

**Method A: Pre-patched repo (recommended)**
```bash
git clone https://github.com/trickerer/TrinityCore-3.3.5-with-NPCBots.git --depth 1
cd TrinityCore-3.3.5-with-NPCBots
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo
make worldserver -j1
```
Then apply SQL files from `sql/custom/` to auth, characters, world databases (in order).

**Method B: Patch existing TC**
```bash
# Must match exact TC revision — check README
patch -p1 < NPCBots.patch  # NOT git apply
# Then build and apply SQL
```

### Performance

- Each new grid area loaded by a bot = ~30-50 MB RAM
- Bots in same grid share overhead
- 5-9 bots per player is comfortable
- 300+ bots in one area = lag
- **Recommendation:** Full dungeon group (4 bots + player) is fine

### Eluna Compatibility

NPCBots is C++ core mods, not Eluna. Community forks exist that combine both:
- `ForeverZero/TrinityCore-3.3.5-with-NPCBots` (NPCBots + Eluna)
- `328950225/TrinityCore-NPCBOT-Eluna-zhCN`
- Pre-built repacks commonly bundle both

**Risk:** Merge conflicts if both modify the same core files. Use a pre-combined repo to avoid headaches.

### Autobalance Companion

`trickerer/Autobalance_for_NPCBots` — scales dungeon difficulty based on party size. Essential if running fewer than 5 players + bots.

---

## 📦 SQL Drop-In Packs (No Recompile)

### Trinity Core Mega SQL Pack
**URL:** https://github.com/timothystewart6/trinity-core-mega-sql-pack
30+ SQL files: teleporters, vendors, flying everywhere, heirloom vendor, welcome NPC, buff NPC, boost gear. Import each `.sql` into world DB.

### 144 Vendor NPCs (Jadaev/Khalid)
**URL:** http://www.ac-web.org/forums/showthread.php?198503-All-TrinityCore-Vendors
Entry 500000–500144: gear, consumables, glyphs, mounts, tier sets, PvP gear, everything. Import `creature_template` + `npc_vendor` SQL.

### Portal Master (Rochet2)
**URL:** https://rochet2.github.io/Portal-Master.html
130+ blizzlike teleport destinations, SQL-only. Run `Trinity_Portal_Master.sql` + `Locale Translations.sql` into world DB.

### Glyph Vendor
**URL:** https://talk.trinitycore.org/t/sql-update-i-updated-the-glyph-vendor-script-to-work-with-newer-versions-of-trinitycore/33305
All class glyphs organized by class, entry 90500+.

### Everywhere Flying
From Mega SQL Pack #14. Allows flying mounts in Eastern Kingdoms + Kalimdor.

### Heirloom Vendor
From Mega SQL Pack #25. NPC selling all heirloom items.

### Welcome NPC + Quest
From Mega SQL Pack #31. Auto-spawned NPC for new players with starter quest.

---

## 🎯 Eluna Lua Scripts

### Loot & Economy

| Script | Description | Source |
|--------|-------------|--------|
| **AOE Loot** | MoP-style mass looting — loot all nearby corpses in one click | [github.com/laasker/lua_aoe_loot](https://github.com/laasker/lua_aoe_loot) |
| **Lootable Players** | Dead players drop lootable containers with their gear | [emucoach.com](https://www.emucoach.com/threads/release-lootable-players-trinitycore-eluna-lua-script-litchlight-iii-mobs-revenge.13324/) |
| **Black Market AH** | Full MoP Black Market Auction House with client AddOn | [github.com/Youpeoples/Black-Market-Auction-House](https://github.com/Youpeoples/Black-Market-Auction-House) |
| **AH Bot (Lua)** | Auto buys/sells on AH to keep economy alive | [github.com/mostlynick3/azerothcore-lua-ah-bot](https://github.com/mostlynick3/azerothcore-lua-ah-bot) |
| **AH Discord Announcer** | Pushes AH listings to Discord via webhooks | [github.com/jacatinelord/lua-AuctionHouse-discord-announcer](https://github.com/jacatinelord/lua-AuctionHouse-discord-announcer) |
| **Dynamic Trader** | Vendor with prices that adjust based on server inflation | ac-web.org (Dinkledork) |

### PvP Enhancements

| Script | Description | Source |
|--------|-------------|--------|
| **1v1 Arena** | Queue 1v1 arena via BattleMaster NPC | [github.com/azerothcore/mod-1v1-arena](https://github.com/azerothcore/mod-1v1-arena) |
| **3v3 Solo Queue** | Solo queue for 3v3 arena, auto-matched | [github.com/azerothcore/mod-arena-3v3-solo-queue](https://github.com/azerothcore/mod-arena-3v3-solo-queue) |
| **Cross-Faction BGs** | Mix Alliance/Horde in same BG teams | [github.com/azerothcore/mod-cfbg](https://github.com/azerothcore/mod-cfbg) |
| **Kill Streaks** | MOBA-style kill announcements ("Killing Spree!", "Unstoppable!") | [github.com/devovh/MC](https://github.com/devovh/MC) |
| **Money for Kills** | Gold reward per PvP kill | [github.com/devovh/MC](https://github.com/devovh/MC) |
| **Duel Reset** | Reset CDs/HP/mana after duels | [github.com/devovh/MC](https://github.com/devovh/MC) |
| **PvP Loot Framework** | Per-zone configurable item/gold drops on PvP kills | GitHub `azerothcore-lua` topic |
| **Arena Spectator** | Watch live arena matches | [github.com/devovh/MC](https://github.com/devovh/MC) |
| **Dynamic CTF** | Full capture-the-flag game mode | [github.com/BlackWolfsDen/CPP-Grumboz_Dynamic_Capture_The_Flag](https://github.com/BlackWolfsDen/CPP-Grumboz_Dynamic_Capture_The_Flag) |

### World Events & Announcements

| Script | Description | Source |
|--------|-------------|--------|
| **World Boss Spawn Event** | Auto-spawns configurable world bosses on a timer | rip-wow.com |
| **Timed PvP Arena Event** | Scheduled FFA PvP arena with rewards | rip-wow.com |
| **Boss Death Announcer** | Server-wide raid boss kill + drop announcements | mmopro.org |
| **Fireworks on Level** | Visual fireworks on level up | [github.com/devovh/MC](https://github.com/devovh/MC) |
| **Congrats on Level** | Celebration messages on level up | [github.com/devovh/MC](https://github.com/devovh/MC) |
| **Login Announcer** | Announces player logins server-wide | [github.com/devovh/MC](https://github.com/devovh/MC) |

### Guild & Social

| Script | Description | Source |
|--------|-------------|--------|
| **Guild Warz** | Territory control PvP — guilds claim land, build structures, wage war | [github.com/BlackWolfsDen/Eluna-Grumboz-Guild-Warz](https://github.com/BlackWolfsDen/Eluna-Grumboz-Guild-Warz) |
| **Guild House** | Guilds purchase/customize instanced houses | [github.com/azerothcore/mod-guildhouse](https://github.com/azerothcore/mod-guildhouse) |
| **VIP System (Grumbo'z)** | Vote-based VIP tiers with exclusive commands, scaled PvP rewards | [github.com/BlackWolfsDen/Eluna-Grumboz_VIP_System-Complete](https://github.com/BlackWolfsDen/Eluna-Grumboz_VIP_System-Complete) |
| **Premium System (Salja)** | Tiered VIP account engine with benefits | [github.com/treetrees/Eluna-Trinity-Scripts-Pack](https://github.com/treetrees/Eluna-Trinity-Scripts-Pack) |

### Progression & Rewards

| Script | Description | Source |
|--------|-------------|--------|
| **Prestige System** | CoD-style prestige — reset to lv1 for special rewards at max level | GitHub `eluna-lua-engine` topic |
| **Hardcore/Ironman Mode** | Permadeath with XP bonuses, leaderboards, seasons, trade restrictions | GitHub `eluna-lua-engine` topic |
| **Level Up Rewards** | Milestone rewards (items/gold/titles) at certain levels | AzerothCore Lua ecosystem |
| **Top10 HK Leaderboard** | Displays top 10 players by honorable kills | emucoach.com |

### NPCs & Vendors

| Script | Description | Source |
|--------|-------------|--------|
| **Transmogrifier** | Full transmog NPC with gossip menus | [ElunaLuaEngine/Scripts](https://github.com/ElunaLuaEngine/Scripts) |
| **Beastmaster** | Hunter pet management NPC (rename, abandon, stable, customize) | [ElunaLuaEngine/Scripts](https://github.com/ElunaLuaEngine/Scripts) |
| **Universal Class Vendor** | Shows class-appropriate gear based on player class | treetrees pack |
| **MultiVendor (Lua)** | Multiple vendor inventories on one NPC via gossip | [github.com/New-HavenWotLK/AzerothCore-lua-MultiVendor](https://github.com/New-HavenWotLK/AzerothCore-lua-MultiVendor) |
| **Enchanter NPC** | Apply any enchant to any item via NPC | mmopro.org |
| **Morph NPC** | Change character appearance/model via NPC | [github.com/TomasRytir/AC-MORPH-ELUNA](https://github.com/TomasRytir/AC-MORPH-ELUNA) |
| **Yelling NPC** | NPC periodically yells messages to the zone | treetrees pack |

### Quality of Life

| Script | Description | Source |
|--------|-------------|--------|
| **Adventure Assistant** | Bank/mail/AH/buffs/food/teleport from anywhere via commands | TRINITY 355 repack |
| **Global Mail/Bank/AH** | Access mailbox, bank, AH from anywhere | ornfelt/azerothcore_lua_scripts |
| **Hearthstone No CD** | Remove hearthstone cooldown | TRINITY 355 repack |
| **Solo LFG** | Enter dungeons solo via LFG tool | [github.com/milestorme/mod-solo-lfg](https://github.com/milestorme/mod-solo-lfg) |

### Fun Server / Classless

| Script | Description | Source |
|--------|-------------|--------|
| **Classless System (DWrath)** | Pick abilities from any class — Project Ascension style | [github.com/SmokeRover/DWrath-ELUNA-3.3.5a](https://github.com/SmokeRover/DWrath-ELUNA-3.3.5a) |
| **AstoriaCore Classless** | Pure Lua classless system (easier to port) | [github.com/AstoriaCore/Astoria-CorelessSystem](https://github.com/AstoriaCore/Astoria-CorelessSystem) |

---

## 🔧 C++ Mods (Require Recompile)

| Mod | Description | Source |
|-----|-------------|--------|
| **Transmogrification** | Full transmog system + display vendor | [rochet2.github.io/Transmogrification](https://rochet2.github.io/Transmogrification.html) |
| **Multivendor** | Multiple vendor tabs on one NPC | [rochet2.github.io/Multivendor](https://rochet2.github.io/Multivendor.html) |
| **Multitrainer** | Multiple trainer types on one NPC | [rochet2.github.io/Multitrainer](https://rochet2.github.io/Multitrainer.html) |
| **Reforging** | Cataclysm-style item reforging in WotLK | [rochet2.github.io/Reforging](https://rochet2.github.io/Reforging.html) |
| **GOMove** | In-game GameObject placement tool for GMs | [rochet2.github.io/GOMove](https://rochet2.github.io/GOMove.html) |
| **Dress NPCs** | Equip NPCs in custom gear via DB entries | [rochet2.github.io/Dress-NPCs](https://rochet2.github.io/Dress-NPCs.html) |
| **NPCBots** | AI party companions (detailed above) | [github.com/trickerer/Trinity-Bots](https://github.com/trickerer/Trinity-Bots) |

---

## 🏗️ Frameworks

| Framework | Description | Source |
|-----------|-------------|--------|
| **AIO (Addon.IO)** | Server-to-client Lua addon delivery — enables custom UIs without client mods | [github.com/Rochet2/AIO](https://github.com/Rochet2/AIO) |
| **Player & Item Gossip** | Enables gossip menus on players and items (foundation for many scripts) | [rochet2.github.io](https://rochet2.github.io/Player-and-Item-Gossip.html) |

---

## 🖥️ Client-Side GM/Admin Addons (No Server Changes)

These are WoW client addons (.toc + .lua) that go in `Interface/AddOns/`. They wrap GM commands in a GUI — no server recompile, no Eluna scripts, no SQL. Install by extracting the addon folder into the client's AddOns directory.

**Compatibility:** All addons below work with TrinityCore 3.3.5a. Multiple GM addons can coexist without conflict — they're sandboxed and don't share globals.

### GM Genie (chocochaos) ⭐ Best Overall
**Source:** [github.com/chocochaos/GMGenie](https://github.com/chocochaos/GMGenie) (TrinityCore branch)
**Download:** `filedump.chocochaos.com/GitHub/GMGenie/GMGenie 0.7.3.zip`
**Supports:** 3.3.5a + 4.3.4 (enUS/enGB)

Not just a button panel — actual workflow tools:
- **HUD** — floating panel: open ticket count, GM status toggle, quick access to ticket/builder interfaces
- **Ticket Manager** — read-marking (seen vs unseen), online/offline filtering, sort by id/name/date, shows who else is reading the ticket, assign with one click, inline comments with real-time sync across GMs
- **Spy (Player Info)** — `/why <name>` opens full `.pinfo` in a window. Appear, summon, freeze, unfreeze, revive, rename, customize, change race/class. Lookup other accounts, show ban history. Auto-opens on ticket click
- **Player Macros** — pre-defined whisper/mail/discipline templates. Right-click any player → quick commands. Customizable for recurring situations (warnings, temp bans)
- **Builder** — exact NPC/GameObject placement with precise movement, rotation, and **Lua spawn macros** (script patterns like circles, spirals)
- **Teleport Macros** — save and recall teleport locations

### TrinityAdmin (uipoet) — Most Comprehensive UI
**Source:** [github.com/uipoet/TrinityAdmin](https://github.com/uipoet/TrinityAdmin) (also on ownedcore as TrinityAdmin 3.3.2 r44)
**Supports:** 3.3.5a + 4.3.4, TrinityCore ONLY

Full tabbed interface with 10 sections:
- **GM** — mode toggles, visibility, fly speed
- **CHAR** — character management (level, items, spells, talents)
- **NPC** — spawning, movement, deletion, info
- **GOB** — GameObject management
- **TELE** — teleport database with search
- **TICKETS** — ticket queue management
- **MISC / SERVER / LOG / WHO** — misc commands, server info, log viewer, online player list

**Setup pitfall:** Needs a few initial clicks to initialize locale tables on first run. Click TA icon → Tickets tab → Change Language → TA icon → Who tab → Change Language. Without this, Tickets and Who tabs error on first open.

### MangAdmin (jmeinke) — Legacy
**Source:** [github.com/jmeinke/mangadmin](https://github.com/jmeinke/mangadmin) (116,000+ historical downloads)
The original GM addon. Simpler than the above two but solid for basic tasks. Mostly superseded by GM Genie and TrinityAdmin.

### AzerothCoreAdmin (LightDestory) — AzerothCore Variant
**Source:** [github.com/LightDestory/AzerothCoreAdmin](https://github.com/LightDestory/AzerothCoreAdmin)
Fork of TrinityAdmin adapted for AzerothCore. Same features, different backend commands. Only relevant if running AzerothCore instead of TrinityCore.

### Coexistence
Multiple GM addons can be installed simultaneously — they're sandboxed per-addon. Worst case is UI clutter with two floating panels. Disable any from the character select screen → AddOns button.

### Installation
Download the zip, extract to `<WoW Client>/Interface/AddOns/`. The addon folder (e.g. `GMGenie/`) must be directly inside AddOns, not nested in an extra subfolder. Restart the client or `/reload` to load.

---

## 📚 Community Hubs

| Source | URL | What's There |
|--------|-----|-------------|
| **ElunaLuaEngine/Scripts** | https://github.com/ElunaLuaEngine/Scripts | Official example scripts |
| **ornfelt/azerothcore_lua_scripts** | https://github.com/ornfelt/azerothcore_lua_scripts | Massive curated collection |
| **treetrees/Eluna-Trinity-Scripts-Pack** | https://github.com/treetrees/Eluna-Trinity-Scripts-Pack | Community-aggregated scripts |
| **BlackWolfsDen** | https://github.com/BlackWolfsDen | Guild Warz, VIP, CTF ecosystem |
| **rip-wow.com** | https://rip-wow.com/en/page/eluna-scripts | Free scripts + AI generator |
| **ac-web.org Lua/Eluna** | https://ac-web.org/forums/lua-eluna-scripts.162/ | Forum archive |
| **EmuCoach Eluna** | https://www.emucoach.com/section/eluna.41/ | Releases and scripts |
| **mmopro.org Archive** | https://www.mmopro.org/archive/index.php/f-168.html | C++ scripts and patches |
| **Rochet2's site** | https://rochet2.github.io/ | Gold standard for TC mods |
| **AzerothCore Catalogue** | https://azerothcore.org/catalogue.html | Modules and scripts |

---

## 🎮 Bundled Repacks (Scripts Pre-Installed)

| Repack | Scripts Included | Source |
|--------|-----------------|--------|
| **MC2 / MC Wotlk** | Kill streaks, crossfaction BG, boss announcer, fireworks, duel reset, arena spectator, autobalance | [github.com/devovh/MC](https://github.com/devovh/MC) |
| **TRINITY 355** | Eluna + NPCBots + adventure assistant, starter packages, level rewards, no-CD hearthstone | ownedcore.com |
| **StygianCore** | AzerothCore + Eluna + Triforce Mall, personal teleporter, level-up tokens, world flying | [github.com/StygianTheBest/StygianCore](https://github.com/StygianTheBest/StygianCore) |
| **DWrath-ELUNA** | Classless system + AIO framework + custom UI patches | [github.com/SmokeRover/DWrath-ELUNA-3.3.5a](https://github.com/SmokeRover/DWrath-ELUNA-3.3.5a) |
