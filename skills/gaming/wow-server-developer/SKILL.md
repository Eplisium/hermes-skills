---
name: wow-server-developer
description: "Universal WoW private server development — Eluna Lua scripting across all cores (TrinityCore, AzerothCore, CMaNGOS, Cata Pres. Project, SkyFire), cross-expansion SQL schema differences, auth protocols (SRP6/GRUNT/BNet), DBC/DB2 format evolution, build numbers, and every pitfall across all WoW versions from Vanilla through Midnight (12.x). Covers WotLK 3.3.5a (ElunaTrinityCore) + per-core tech-stack docs & script/DB catalogs verified Sep 2026; Cata 4.3.4 covered via the Cata Preservation Project sections."
version: 1.1.0
author: Eplisium, Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [wow, wotlk, vanilla, tbc, cata, mop, retail, trinitycore, azerothcore, cmangos, eluna, lua, scripting, database, mysql, srp6, dbc, db2, auth, wow-dev, c++, sql-migration]
  version: 1.1.0
  created_by: agent
related_skills:
  - wow-server-emulator
---

# WoW Server Developer Skill

Universal reference for developing on any TrinityCore, AzerothCore, CMaNGOS/MaNGOS, Cata Preservation Project, or SkyFire server across all WoW expansions (1.12–12.1). Covers Eluna scripting, database editing, chat formatting, NPC creation, common script patterns, community resources, all hard-won pitfalls, cross-core/expansion compatibility, auth protocols, DBC/DB2 formats, and SQL schema differences, including Cata 4.3.4 (Cata Preservation Project).

---

## ⚠️ CRITICAL PITFALLS (Read First!)

### 1. Eluna Event IDs Are WRONG in ElunaDocs.txt

The generated `ElunaDocs.txt` has **incorrect event IDs** for ElunaTrinityCore. Always use the IDs from `hooks/Hooks.h`:

Full verified list (WotLK 3.3.5a ElunaTrinityCore):
```
1   = OnCharacterCreate     player
2   = OnCharacterDelete     player
3   = OnLogin               player
4   = OnLogout              player
5   = OnSpellCast           player, spell, skipCheck
6   = OnKillPlayer          killer, killed
7   = OnKillCreature        player, creature
8   = OnKilledByCreature    player, killer
9   = OnDuelRequest         player, target
10  = OnDuelStart           player, target
11  = OnDuelEnd             player, winner, type
12  = OnGiveXP              player, amount, victim
13  = OnLevelChange         player, oldLevel
14  = OnMoneyChange         player, amount
15  = OnRepChange           player, factionId, standing, incremental
16  = OnTalentsChange       player, id, level
17  = OnTalentsReset        player, noCost
18  = OnChat                player, msg, type, lang
19  = OnWhisper             player, msg, type, lang, receiver
20  = OnGroupChat           player, msg, type, lang, group
21  = OnGuildChat           player, msg, type, lang, guild
22  = OnChannelChat         player, msg, type, lang, channel
23  = OnEmote               player, emote
24  = OnTextEmote           player, textEmote, guid
25  = OnSave                player
26  = OnBindToInstance      player, difficulty, mapid, permanent
27  = OnUpdateZone          player, newZone, newArea
28  = OnMapChange           player, mapId
29  = OnEquip               player, item, bag, slot
30  = OnFirstLogin          player
31  = OnCanUseItem          player, itemEntry
32  = OnLootItem            player, item, count, guid
33  = OnEnterCombat         player
34  = OnLeaveCombat         player
35  = OnRepop               player
36  = OnResurrect           player
37  = OnLootMoney           player, amount
38  = OnQuestAbandon        player, questId
39  = OnLearnTalents        player, id, level
40  = OnEnvironmentDeath    player, source
41  = OnTradeAccept         player, target
42  = OnCommand             player, command       -- dot commands only (.help, .world, etc.)
43  = OnSkillChange         player, skillId, skillValue
44  = OnLearnSpell          player, spellId
45  = OnAchievementComplete player, achievementId
46  = OnDiscoverArea        player, areaId
47  = OnUpdateArea          player, oldArea, newArea
48  = OnTradeInit           player, target
49  = OnSendMail            player, draft, mailbox, recipient
54  = OnQuestStatusChanged  player, questId
```

### 2. Chat Type Constants (NOT Zero-Indexed!)

In `PLAYER_EVENT_ON_CHAT` (event 18), the `type` parameter uses TrinityCore's `ChatMsg` enum:

| Type | Value | Notes |
|------|-------|-------|
| SAY | **1** | Normal /say |
| PARTY | **2** | /party |
| RAID | **3** | /raid |
| GUILD | **4** | /guild |
| YELL | **5** | /yell (NOT 4!) |
| WHISPER | **7** | /whisper |
| CHANNEL | **14** | Custom channels |
| EMOTE | **20** | /emote |

### 3. Eluna Scripts Path — CWD-DEPENDENT!

`Eluna.ScriptPath = "lua_scripts"` in `worldserver.conf` is **relative to the worldserver's cwd**, NOT the binary's location.

| How you start | cwd | Eluna reads from |
|---|---|---|
| `cd myrealm && ./bin/worldserver` | `myrealm/` | `myrealm/lua_scripts/` ✅ |
| `cd myrealm/bin && ./worldserver` | `myrealm/bin/` | `myrealm/bin/lua_scripts/` ❌ |

```bash
# Verify cwd after starting:
ls -la /proc/$(pgrep -x worldserver)/cwd
# Should point to $SERVER_DIR (your realm's project root), NOT .../bin
```

### 4. Dot Commands vs Slash Commands

- **Dot commands** (`.world`, `.reload eluna`) → processed by TrinityCore, fires `PLAYER_EVENT_ON_COMMAND` (event 42)
- **Slash commands** (`/world`, `/say`) → processed **client-side**, TC never sees them
- You CANNOT register custom `/slash` commands without modifying the client
- To show a command in `.help`, register a C++ `CommandScript` (see C++ section below)

### 5. GetTeam() Returns Faction Template IDs in TrinityCore

`player:GetTeam()` returns **469** (Alliance) or **67** (Horde) in TrinityCore, NOT 0/1!
- The official Eluna examples use 0/1 — this works on AzerothCore/CMaNGOS but NOT TrinityCore
- Always use `player:GetRace()` with a lookup table for reliable faction detection

```lua
-- CORRECT for TrinityCore:
local ALLIANCE_RACES = { [1]=true, [3]=true, [4]=true, [7]=true, [11]=true }
local function isAlliance(player) return ALLIANCE_RACES[player:GetRace()] == true end

-- WRONG for TrinityCore (works on AzerothCore only):
if player:GetTeam() == 0 then ... end  -- NEVER true on TC!
```

### 6. OnSkillChange: Do NOT Return a Number

The C++ side uses the return value as the modified skillValue. Always return `nil` (nothing) from skill-change handlers.

### 7. Color Code Hex Must Be 6 Characters

WoW color codes: `|cffRRGGBB` — exactly **6 hex chars** after `|cff`. NOT 8!
- `|cffF569` ✓ (6 chars) — WAIT, this is only 4. Must be exactly 6!
- `|cffFFF569` ✗ (7 chars — leaves "F569" as literal text!)
- Use `string.format("%06x", value)` and strip any leading FF if present

Common mistake: using `FF0070DD` (8 chars) instead of `0070DD` (6 chars).

### 8. No Nested Color Tags

Each color section needs its own `|cff...|r` pair. Don't nest:
```lua
-- BAD: nested
"|cffFF0000" .. "|cff00FF00text|cffFF0000" .. "|r"
-- GOOD: separate sections
"|cffFF0000Name|r |cff00FF00text|r"
```

### 9. Texture Paths: Use Forward Slashes

```lua
-- GOOD: forward slashes work in WoW and survive all escaping layers
"|TInterface/Icons/INV_Sword_27:12:12:0:-2|t"

-- BAD: escaped backslashes create \\\\ at runtime
"|TInterface\\Icons\\INV_Sword_27:12:12:0:-2|t"   -- icon won't render!
```

### 10. Community SQL Packs Have Schema Mismatches

Most community SQL packs (Mega SQL Pack, AC-Web, repacks) target older TC revisions (TDB ~335.52, 2016-2018). Column names have changed: `gossip_menu.entry` → `MenuID`, `creature_template.Health_mod` → `HealthModifier`, `mindmg/maxdmg/InhabitType/trainer_type` removed, `npc_trainer` table gone. Importing directly causes "Unknown column" or "Column count mismatch" errors. See `references/community-sql-pack-schema-compat.md` for the full column mapping and conversion strategy.

**Key pitfall:** Removing a column name from an INSERT without also removing the corresponding value from each VALUES row causes "Column count doesn't match value count". Simple regex find-replace on column names is NOT enough — you must parse and remove values by position.

### 11. TC Caches creature_template at Startup

When you INSERT a new NPC into `creature_template` via SQL, Eluna's `RegisterCreatureGossipEvent` will fail because TC loaded the creature table at startup before your INSERT.

**Fix:** Full server restart required — `reload eluna` is NOT enough for new NPCs. For existing NPCs, `reload eluna` works fine.

### 12. gossip_menu.MenuID is smallint (max 65535)

The `gossip_menu` table uses `smallint(5) unsigned` for MenuID — **max value is 65535**. If your NPC entry is > 65535 (e.g., 900000), you CANNOT use the same ID for `gossip_menu_id`. Use a separate value ≤ 65535:

```sql
-- BAD: MenuID 900000 overflows smallint!
INSERT INTO gossip_menu (MenuID, TextID) VALUES (900000, 900000);  -- ERROR 1264

-- GOOD: Use a valid ID and link creature_template to it
UPDATE creature_template SET gossip_menu_id = 50000 WHERE Entry = 900000;
INSERT INTO gossip_menu (MenuID, TextID, VerifiedBuild) VALUES (50000, 900000, 0);
-- npc_text.ID is int unsigned (fine for 900000), only gossip_menu.MenuID is limited
```

### 13. GossipMenuAddItem: intid Must Be >= 0

**Eluna rejects negative intid values!** `GossipMenuAddItem(icon, msg, sender, intid)` — the 4th arg (intid) must be >= 0. Using -1 or any negative number causes:

```
bad argument #4 to 'GossipMenuAddItem' (value must be greater than or equal to 0)
```

This silently kills the entire gossip menu — clicking the NPC does nothing.

**Fix:** Use `sender` for special identification instead:
```lua
-- BAD: intid = -1
player:GossipMenuAddItem(0, "Close", 0, -1)   -- CRASH!

-- GOOD: sender = 99 (any high number not used by categories)
player:GossipMenuAddItem(0, "Close", 99, 0)    -- works!
```

### 14. Don't Call GossipComplete() After Teleport()

`player:Teleport()` **invalidates the player object**. Calling any method on it afterward crashes:

```
calling 'GossipComplete' on bad self (Player expected, got pointer to nonexisting (invalidated) object)
```

**Fix:** Teleport already closes the gossip window automatically — just don't call GossipComplete:
```lua
-- BAD:
player:Teleport(map, x, y, z, o)
player:GossipComplete()  -- CRASH! Player object is gone.

-- GOOD:
player:Teleport(map, x, y, z, o)
-- That's it. Gossip closes automatically.
```

### 15. Debugging Eluna Scripts

When scripts fail silently, check **both** log locations:

```bash
# Eluna.log at project root — always has Lua runtime errors
cat $SERVER_DIR/Eluna.log

# logs/worldserver.log — has Eluna load/reload output AND print() statements
# This is where worldserver stdout actually goes (verify: readlink /proc/$(pgrep -x worldserver)/fd/1)
tail -50 $SERVER_DIR/logs/worldserver.log | grep -i "eluna\|lua\|error\|loaded"

# bin/Server.log is from OLDER runs — don't rely on it for current state
```

**Pitfall:** After `reload eluna` via FIFO, the load confirmation (`[Eluna]: Loaded and precompiled N scripts`) and any `print()` output from scripts appear in `logs/worldserver.log`, NOT in `Eluna.log` or `bin/Server.log`. Always check `logs/worldserver.log` first after a reload.

Errors in Eluna.log appear like:
```
2026-06-06_16:33:13 ERROR lua_scripts/npc-teleporter.lua:307: calling 'GossipComplete' on bad self...
```

### 16. creature:RegisterEvent Callback Signature (WRONG IN MOST EXAMPLES!)

**Almost every Eluna example online shows the wrong callback signature.** The correct signature is:

```lua
creature:RegisterEvent(function(eventId, delay, repeats, worldobject)
    -- worldobject is the creature, the 4th argument!
    worldobject:DespawnOrUnsummon(0)
end, delayMs, repeats)
```

**WRONG** (common in community scripts, ElunaDocs, and even official examples):
```lua
creature:RegisterEvent(function(creature, count)  -- WRONG! creature = eventId (a number)
    creature:DespawnOrUnsummon(0)  -- CRASH: calling method on number
end, delayMs, repeats)
```

The C++ source (`OnTimedEvent` in `ServerHooks.cpp`) pushes: `Push(funcRef), Push(delay), Push(calls), Push(obj)`. So the Lua callback receives `(eventId, delay, repeats, worldobject)`.

### 17. There Is NO ON_DESPAWN Creature Event in Eluna

**Event 35 is `CREATURE_EVENT_ON_DIALOG_STATUS`, NOT despawn!** The ElunaDocs.txt lists event 35 as despawn, which is wrong. There is no creature despawn hook in Eluna.

Verified creature event IDs from `hooks/Hooks.h`:
```
1=ON_ENTER_COMBAT, 2=ON_LEAVE_COMBAT, 3=ON_TARGET_DIED, 4=ON_DIED,
5=ON_SPAWN, 6=ON_REACH_WP, 7=ON_AIUPDATE, 8=ON_RECEIVE_EMOTE,
9=ON_DAMAGE_TAKEN, 10=ON_PRE_COMBAT, 12=ON_OWNER_ATTACKED,
14=ON_HIT_BY_SPELL, 15=ON_SPELL_HIT_TARGET, 19=ON_JUST_SUMMONED_CREATURE,
20=ON_SUMMONED_CREATURE_DESPAWN, 22=ON_SUMMONED, 23=ON_RESET,
24=ON_REACH_HOME, 26=ON_CORPSE_REMOVED, 27=ON_MOVE_IN_LOS,
30=ON_DUMMY_EFFECT, 31=ON_QUEST_ACCEPT, 34=ON_QUEST_REWARD,
35=ON_DIALOG_STATUS, 36=ON_ADD, 37=ON_REMOVE
```

**Workaround for despawn cleanup**: Use `creature:RegisterEvent()` with a one-shot timer that calls `CleanupPortal()` then `DespawnOrUnsummon()`. For unexpected despawns (grid unload, etc.), check `activePortals[guid]` when the player re-uses the item.

### 18. Gossip Handler Return Values (CONFUSING!)  

Different events have OPPOSITE return value meanings:

| Event | return false means | return nil/true means |
|-------|-------------------|----------------------|
| OnChat (18) | Suppress original /say | Show normally |
| OnCommand (42) | Suppress "unknown command" | Show error |
| Gossip OnSelect (2) | RESTORE original menu | "I handled it" |
| Gossip OnHello (1) | Skip default menu | Show my menu |

**For custom gossip scripts: DON'T return anything from OnSelect.** Implicit nil = true = handled.

### 19. Line Breaks: Chat Messages vs Mail Body

WoW has TWO different line break syntaxes depending on context:

| Context | Line Break | Notes |
|---------|-----------|-------|
| **Chat messages** (SendBroadcastMessage, SendWorldMessage, etc.) | `\|\|n` | Double-pipe-n is the chat escape |
| **Mail body** (SendMail, MailDraft) | `\n` | Actual newline character in the Lua string |

### 20. MAIL_STATIONERY_DEFAULT Is NOT Exposed to Lua

The C++ constant `MAIL_STATIONERY_DEFAULT` (value 41) is used internally by `SendMail()` but is **NOT registered as a Lua global**. Referencing it in Lua causes `attempt to perform arithmetic on global 'MAIL_STATIONERY_DEFAULT' (a nil value)`.

**Fix:** Pass `nil` for the stationery parameter to use the C++ default:

```lua
-- BAD: MAIL_STATIONERY_DEFAULT doesn't exist in Lua
SendMail(subject, body, guid, 0, MAIL_STATIONERY_DEFAULT, 0, 0, 0, ...)

-- GOOD: nil triggers the C++ default (41 = MAIL_STATIONERY_DEFAULT)
SendMail(subject, body, guid, 0, nil, 0, 0, 0, ...)
```

Stationery values (for reference): 1=TEST, 41=DEFAULT, 61=GM, 62=AUCTION, 64=Valentine, 65=Christmas, 67=Orphan. But you must pass the number directly — the named constants don't exist in Lua.

### 21. `reload item_template` Does NOT Load New Items

**Symptom:** After inserting a new `item_template` row via SQL, Eluna's `SendMail()` or `player:AddItem()` fails with "Item entry NNNNN does not exist", even after running `reload item_template`.

**Root cause:** TrinityCore's `reload item_template` command **only updates existing entries** in the in-memory cache. It does NOT scan for newly inserted rows. New items are only loaded during server startup.

**Fix:** Full worldserver restart is required after inserting new `item_template` rows:

```bash
# Stop worldserver cleanly (`saveall`, then `server shutdown 1`), then start it again from the project root:
cd "$SERVER_DIR" && ./bin/worldserver
```

Additionally, `reload item_template` may not reliably refresh display ID changes on existing items either. When changing `displayid`, restart is the safest approach.

### 22. Custom Items Need Existing Display IDs (Red Question Mark = Invalid)

**Symptom:** Custom item shows as a red question mark icon in inventory.

**Root cause:** The `displayid` value in `item_template` doesn't exist in the client's `ItemDisplayInfo.dbc` file. The client falls back to a red `?` placeholder.

**Fix:** Reuse display IDs from existing items that are confirmed to work in your client version. Query the DB for items with similar appearance:

```sql
-- Find display IDs used by readable books
SELECT displayid, COUNT(*) as cnt, GROUP_CONCAT(name SEPARATOR ', ') as examples
FROM item_template WHERE PageText > 0 AND class = 15
GROUP BY displayid ORDER BY cnt DESC LIMIT 20;

-- Good book display IDs for WotLK 3.3.5a:
-- 9319  = "An Unopened Tome of Advice" / "Steamy Romance Novel" (leather-bound book)
-- 1143  = "The Story of Morgan Ladimore" (journal)
-- 7138  = "Grelin Whitebeard's Journal" (small journal)
-- 3426  = "Berard's Journal" / "Brazie's Guide" (notebook)
```

**Critical:** Display IDs are expansion-specific. A display ID that works in Cataclysm (e.g. 13005) may not exist in WotLK 3.3.5a. Always verify against items that exist in your target expansion.

**Client-side WDB cache pitfall:** Even after fixing the display ID on the server, the client caches item data in `Cache/WDB/<locale>/itemcache.wdb`. If the client previously cached the item with the wrong display ID, it will continue showing the red `?` until the cache is cleared:

```bash
# Close the WoW client first. WOW_CLIENT = your client folder (under WSL, the Windows path via /mnt/<drive>/)
rm "$WOW_CLIENT/Cache/WDB/enUS/itemcache.wdb"
rm "$WOW_CLIENT/Cache/WDB/enUS/itemnamecache.wdb"
rm "$WOW_CLIENT/Cache/WDB/enUS/itemtextcache.wdb"
rm "$WOW_CLIENT/Cache/WDB/enUS/pagetextcache.wdb"
```

### 23. SMSG_LEARNED_SPELL Double-Send — Duplicate Mounts/Pets/Spells

**Symptom:** When learning a mount, companion pet, or spell, it appears TWICE in the collection UI. Chat messages also duplicate. The `character_spell` table has NO duplicate rows — the bug is server-side packet duplication.

**Root cause:** `Player::LearnSpell()` in `Player.cpp` sends `SMSG_LEARNED_SPELL` twice — once via the modern `WorldPackets::Spells::LearnedSpell` API and once via the legacy `WorldPacket` construction. Classic merge conflict artifact from TC's WorldPackets API migration.

```cpp
// THE BUG — both sends fire for every spell learned:
WorldPackets::Spells::LearnedSpell learnedSpell;
learnedSpell.SpellID = spell_id;
SendDirectMessage(learnedSpell.Write());        // ← Modern API send
WorldPacket data(SMSG_LEARNED_SPELL, 6);
data << uint32(spell_id);
data << uint16(0);
SendDirectMessage(&data);                       // ← Legacy send (THE DUPLICATE)
```

**Fix:** Remove the legacy `WorldPacket` block. Keep only the `WorldPackets::Spells::LearnedSpell` version.

**Detection:** `grep -n "SMSG_LEARNED_SPELL" Player.cpp` — if TWO `SendDirectMessage` calls appear in `LearnSpell()`, the bug is present.

### 24. AdvanceAllSkills Doesn't Grant Language SPELLS

**Symptom:** After `player:AdvanceAllSkills(1000)` on level-up, characters have language skill VALUES at 300 but can't speak. Error: "You cannot speak that language." May also have wrong cross-faction languages (Human with Orcish but missing Common).

**Root cause:** `AdvanceAllSkills()` advances skill values but does NOT call `LearnSpell()` for language spells. The client checks the SPELL (in spellbook), not the skill value. Additionally, the skill maxing can inadvertently grant wrong cross-faction language spells through indirect paths while missing the character's actual racial language.

**Fix:** Explicitly learn the racial language spell before AdvanceAllSkills:

```lua
local RACIAL_LANGUAGE = {
    [1]=668, [2]=669, [3]=672, [4]=671, [5]=17737,
    [6]=669, [7]=7340, [8]=669, [10]=7340, [11]=7341,
}
local race = player:GetRace()
local langSpell = RACIAL_LANGUAGE[race]
if langSpell and not player:HasSpell(langSpell) then
    player:LearnSpell(langSpell, false)
end
player:AdvanceAllSkills(1000)
```

**Key insight:** Racial language = a SPELL, not just a skill. `HasSkill()` can return true while the spell is missing. Always use `HasSpell()` / `LearnSpell()` for languages.

### 25. GetMapById Is World-State Only (Single-State = Broken!)

`GetMapById(mapId)` is registered as `METHOD_REG_WORLD` in TrinityCore Eluna — it only works in **multi-state** mode. In **single-state** mode (the default for most servers), calling it anywhere — at load time, in gossip handlers, in event handlers — fails with:

```
attempt to call method 'GetMapById' that does not exist for state: <N>
```

The "state" value in the error is the first argument passed to the function (the map ID), not an actual state identifier.

**Workaround**: Use `player:GetMap()` to get the Map object for the player's current map. For cross-map queries, there is no Eluna workaround in single-state mode — you must hardcode data or use database queries.

---

## Cross-Expansion Quick Reference

A single source of truth for every WoW expansion's client build, emulator core, auth protocol, DBC format, and database schema — so an AI can orient itself immediately regardless of which version you're targeting.

### Complete Build & Emulator Table

| Expansion | Final Patch | Client Build | Protocol | DBC Format | Storage | Recommended Core | Supported Cores |
|-----------|------------|-------------|----------|------------|---------|-----------------|----------------|
| **Classic (Vanilla)** | 1.12.1 | **5875** | SRP6 | DBC (*.dbc) | MPQ | **CMaNGOS Classic** | MaNGOS Zero, vMaNGOS |
| **The Burning Crusade** | 2.4.3 | **8606** | SRP6 | DBC (*.dbc) | MPQ | **CMaNGOS TBC** | OregonCore, MaNGOS One |
| **Wrath of the Lich King** | 3.3.5a | **12340** | SRP6 | DBC (*.dbc) | MPQ | **AzerothCore** / TrinityCore 3.3.5 | CMaNGOS WotLK, MaNGOS Two |
| **Cataclysm (original)** | 4.3.4 | **15595** | GRUNT | DBC + DB2 | MPQ | **Cataclysm Pres. Project** | MaNGOS Three |
| **Cataclysm Classic** | 4.4.2 | **60895** | GRUNT | DBC + DB2 | MPQ | TrinityCore `cata_classic` | — |
| **Mists of Pandaria** | 5.4.8 | **18414** | GRUNT | DB2 (WDB2+) | MPQ | **SkyFire 548** | MaNGOS Four |
| **Warlords of Draenor** | 6.2.3 | **20740+** | GRUNT | DB2 (WDB3+) | **CASC** | Limited (TC master) | — |
| **Legion** | 7.3.5 | **25600** | GRUNT | DB2 (WDC1+) | CASC | Experimental (TC master) | — |
| **Battle for Azeroth** | 8.3.7 | **33528** | GRUNT | DB2 (WDC2+) | CASC | Experimental (TC master) | — |
| **Shadowlands** | 9.2.7 | **45745** | GRUNT | DB2 (WDC3+) | CASC | Experimental (TC master) | — |
| **Dragonflight** | 10.2.7 | **53040** | GRUNT | DB2 (WDC4+) | CASC | Experimental (TC master) | — |
| **The War Within** | 11.2.7 | — | GRUNT | DB2 (WDC5+) | CASC | TC `master` (superseded) | — |
| **Midnight** | 12.0.7 | **68974** | GRUNT | DB2 (WDC5+) | CASC | **TrinityCore `master`** | — |
| **Midnight .1** | 12.1.0 | **69497** | GRUNT | DB2 (WDC5+) | CASC | TrinityCore `master` (current) | — |
| **MoP Classic** | 5.5.x | — | GRUNT | DB2+hotfixes | CASC | Community sniffers only | — |

(Pre-2026 tables mislabeled Midnight as "TWW 12.0.7/68256" — 12.0.x is Midnight, shipped 2026-01-20.)

**Key observations for AI development:**
- **Vanilla–WotLK (1.12–3.3.5):** Pure DBC, pure MPQ, classic SRP6 auth. Most mature emulation. CMaNGOS for authenticity, TC/AC for features.
- **Cata 4.3.4:** The transition point. DB2 files appear beside DBCs. Auth switches to GRUNT. The TCPP fork is the only maintained option.
- **MoP 5.4.8:** Pure DB2 (no more DBCs). SkyFire_548 is the only option. Auth still GRUNT.
- **WoD onward (6.0+):** CASC storage replaces MPQ. DBC fully replaced by DB2 with ever-evolving WDC versions. Emulation is experimental — only TrinityCore master tracks these.
- **2026 state (verified 2026-09-04):** TC master=Midnight 12.1.0 (69497), cata_classic=4.4.2, 3.3.5 active (Aug 2026 commits); AzerothCore = fastest-moving WotLK core (mod-playerbots era); CMaNGOS active; TCPP = only maintained 4.3.4 core; SkyFire 548 maintenance mode. Full per-core stacks + script/DB catalogs: `references/core-and-database-catalog.md`.

### Auth Protocol Comparison

The WoW login protocol changed significantly across versions. An AI writing auth-related code needs to know which protocol applies:

| Aspect | Vanilla–WotLK (1.12–3.3.5) | Cata–WoD (4.0–6.x) | Legion+ (7.0+) |
|--------|---------------------------|---------------------|----------------|
| **Protocol Name** | SRP6 (RFC 2945 variant) | GRUNT (encrypted SRP6) | GRUNT (evolved) |
| **Hash** | SHA-1 | SHA-1 | SHA-256 (from 7.0+) |
| **Verifier Key** | `g^x mod N`, g=7, N=32-byte hex | Same, little-endian | Same |
| **Packet Header** | CMD byte + size | Encrypted size + cmd | Encrypted + sequence |
| **BNet Integration** | None (no Battle.net) | Optional (4.x Cata has BNet-64.dll) | Required (Battle.net app) |
| **Binary Auth Modules** | None | `.auth` files (TCPP Cata) | `.auth` files via BNet |
| **Reconnect** | Simple challenge | Expanded challenge | Encrypted challenge |

**Critical:** TrinityCore 3.3.5a and CMaNGOS use SRP6 with **SHA-1**, NOT SHA-256. The Cata Preservation Project and newer TC branches use GRUNT. The SHA-256 shift happens at the 7.0 client and server side, but most 3.3.5a emulators still use SHA-1. Always verify the hash algorithm before writing auth tooling.

**For Cata 4.3.4 specifically:**
- TCPP uses GRUNT protocol, not raw SRP6
- The `Battle.net-64.dll` in the Windows client has an internal `LOCAL_VERIFY_HASH` integrity check that blocks connection patching
- Workaround: use `client_launcher_64.exe` + `client_patcher_64.dll` (Windows-only builds) OR switch to the x86 (32-bit) client

### DBC/DB2 Format Evolution

DBC/DB2 files are the game's database-of-record for spells, items, NPCs, etc. The format varies by expansion:

| Era | Format | Ext | Max Fields | Example Files |
|-----|--------|-----|-----------|---------------|
| **Vanilla–WotLK** | DBC (WDBC) | `.dbc` | 234 (Spell.dbc) | Spell.dbc, Item.dbc, etc. |
| **Cata 4.x** | DBC + DB2 | `.dbc` + `.db2` | Varies | Some DB2, most still DBC |
| **MoP 5.x** | DB2 (WDB2) | `.db2` | Varies | Spell.db2, Item.db2 |
| **WoD 6.x** | DB2 (WDB3) | `.db2` | Varies | All .db2 |
| **Legion 7.0–7.2** | DB2 (WDB4–WDB6) | `.db2` | Varies | WDC1 transition |
| **Legion 7.3** | DB2 (WDC1) | `.db2` | Varies | First WDC format |
| **BfA 8.0** | DB2 (WDC2) | `.db2` | Varies | WDC2 |
| **BfA 8.1–SL** | DB2 (WDC3+) | `.db2` | Varies | WDC3+ |
| **Dragonflight** | DB2 (WDC4–5) | `.db2` | Varies | WDC4/WDC5 |

**Pitfall for AI parsers:**
- WotLK Spell.dbc has **234 fields** (WDBC format), but TrinityCore's `SpellEntryfmt` may list 235. Always use `CustomSpellEntryfmt` (234 chars) for custom forks.
- The DBC binary field positions **do NOT match** the C++ struct layout. `EffectApplyAuraName1` is at field 95 in the binary, not field 52 as the struct suggests.
- Cata introduced DB2 alongside DBCs — some tables exist in both formats simultaneously.
- From WoD onward, all game data is in DB2 files stored inside CASC archives (not MPQ).
- Server-side: TC/AzerothCore reads DBC/DB2 files at startup. The `DataDir` config must point to the extracted files. Missing or mismatched DBCs = server won't start.

### Database Schema Differences by Expansion

The MySQL database schemas diverge significantly across versions. An AI connecting to a WoW emulator DB must know which schema it's dealing with:

| Aspect | WotLK (3.3.5) | Cata (4.3.4 TCPP) | MoP (5.4.8 SkyFire) | Retail (TC Master) |
|--------|--------------|--------------------|--------------------|-------------------|
| **Auth DB** | `auth` | `auth` | `auth` | `auth` |
| **Characters DB** | `characters` | `characters` | `characters` | `characters` |
| **World DB** | `world` | `world` | `world` | `world` |
| **Hotfixes DB** | None | None | None | `hotfixes` (master only) |
| **realmlist.address** | `VARCHAR(32)` | `VARCHAR(255)` | `VARCHAR(255)` | `VARCHAR(255)` |
| **realmlist.Region** | ❌ Not present | ❌ Not present | ❌ | ✅ Added |
| **realmlist.Battlegroup** | ❌ Not present | ❌ Not present | ❌ | ✅ Added |
| **character_template** | ❌ | ❌ | ✅ Yes | ✅ Yes |
| **creature_template** | ~90 columns | ~100 columns | ~110 columns | ~130 columns |
| **item_template** | ~120 columns | ~130 columns | ~140 columns | Replaced by `item_sparse` + hotfixes |
| **spell_dbc** | Present | Present | Present | Replaced by `spell_*` DB2-derived tables |
| **account.verifier** | `BINARY(40)` SHA-1 | `BINARY(40)` SHA-1 | `BINARY(40)` SHA-1 | `BINARY(64)` SHA-256 |
| **MySQL Min Version** | 5.5+ | 5.5+ | 5.6+ | 5.7+ |

**Pitfalls:**
- WotLK realmlist has NO Region/Battlegroup columns. Copying a query from a retail guide silently returns empty results.
- Retail/master TC uses `item_sparse` + hotfixes DB for items, NOT `item_template`. The old `item_template` table may not exist or be empty.
- Retail TC uses `spell_*` tables derived from DB2 files via hotfixes — `spell_dbc` may not exist.
- The `account.verifier` column is `BINARY(40)` for SHA-1 (pre-Legion) and `BINARY(64)` for SHA-256 (Legion+). Big-endian vs little-endian mismatch between C++ `BigNumber::ToByteArray` (default = little-endian) and Python `int.to_bytes()` (default = big-endian) is a constant source of auth bugs.

---

### Gossip Menu UI Best Practices

When building NPC gossip menus (teleporters, vendors, etc.):

- **NPC greeting text** goes in `npc_text` DB table, NOT as `GossipMenuAddItem` entries. Greeting lines waste gossip slots and are confusing when clickable.
- **Don't add description lines** as menu items — they eat slots. Put descriptions in `npc_text` or omit.
- **Use consistent icons** (`I_DOT` for all items) with inline `|T...|t` textures for visual distinction. Per-category `gossip_icon` fields create "random icon" noise.
- **Icon paths:** Only `INV_*`, `Spell_*`, `Ability_*` prefixes are guaranteed in 3.3.5a. `Achievement_*` icons may render as purple squares. Test any other icon prefix in-game before shipping it.
- **Inline texture sizes:** 20x20 for headers, 16x16 for items. Below 16px, icons are invisible on parchment.

### Standard Script Template
```lua
-- script-name.lua
-- Description of what it does.

local EVENT_LOGIN   = 3
local EVENT_LOGOUT  = 4
local EVENT_CHAT    = 18
local EVENT_COMMAND = 42

-- State
local state = {}

-- Helpers
local function log(fmt, ...)
    print(("[script-name] " .. fmt):format(...))
end

-- Events
RegisterPlayerEvent(EVENT_LOGIN, function(_, player)
    -- init
end)

RegisterPlayerEvent(EVENT_COMMAND, function(_, player, command)
    if not player then return end
    local cmd = command:lower()
    if cmd == "mycommand" then
        player:SendBroadcastMessage("|cff00FF00It works!|r")
        return false  -- suppress "unknown command" error
    end
end)

print("[script-name] loaded")
```

### Hot Reload
```bash
# Option 1: FIFO pipe (if worldserver reads from /tmp/ws_input)
echo "reload eluna" > /tmp/ws_input

# Option 2: Remote admin port (if RA enabled in worldserver.conf)
echo "reload eluna" | nc -q1 127.0.0.1 3443

# Option 3: Type in worldserver console directly
# "reload eluna"

# Check for errors after reload:
grep -i "lua\|eluna\|error" bin/Server.log | tail -20
```

### Player Messaging
```lua
player:SendBroadcastMessage("text")    -- yellow system message (chat)
player:SendAreaTriggerMessage("text")  -- center-screen pop-up
player:SendNotification("text")        -- popup notification
player:SendSysMessage("text")          -- in-chat system message

-- Broadcast to ALL online players:
Global.SendWorldMessage("text")

-- Or iterate:
local players = GetPlayersInWorld()
if players then
    for _, p in ipairs(players) do
        p:SendBroadcastMessage("text")
    end
end
```

### WoW Color Codes
```
|cffRRGGBB  — start color (6 hex chars, UPPERCASE)
|r          — reset color

Common colors:
|cffFF0000  — red
|cff00FF00  — green
|cff0070DD  — alliance blue / rare item
|cffFF2020  — horde red
|cffFFD100  — gold/yellow
|cff69CCF0  — light blue
|cffFFFFFF  — white
|cff808080  — gray
|cffFF8000  — orange
|cffA335EE  — epic purple
|cff1EFF00  — uncommon green

Item quality colors (for reference):
|cff9d9d9d  — gray (poor)
|cffFFFFFF  — white (common)
|cff1eff00  — green (uncommon)
|cff0070dd  — blue (rare)
|cffa335ee  — purple (epic)
|cffff8000  — orange (legendary)
|cffe6cc80  — heirloom
```

### Class Icons (Texture Tags)
```lua
-- Format: |Tpath:width:height:xOffset:yOffset|t
local CLASS_ICONS = {
    [1]  = "Interface/Icons/INV_Sword_27",           -- Warrior
    [2]  = "Interface/Icons/INV_Hammer_01",           -- Paladin
    [3]  = "Interface/Icons/INV_Weapon_Bow_07",       -- Hunter
    [4]  = "Interface/Icons/INV_ThrowingKnife_04",    -- Rogue
    [5]  = "Interface/Icons/INV_Staff_30",            -- Priest
    [6]  = "Interface/Icons/INV_Sword_62",            -- Death Knight
    [7]  = "Interface/Icons/INV_Jewelry_Talisman_04", -- Shaman
    [8]  = "Interface/Icons/INV_Staff_13",            -- Mage
    [9]  = "Interface/Icons/INV_Staff_13",            -- Warlock
    [11] = "Interface/Icons/INV_Misc_MonsterClaw_04", -- Druid
}

-- Class colors (6-char hex):
local CLASS_COLORS = {
    [1]="C79C6E", [2]="F58CBA", [3]="ABD473", [4]="FFF569",
    [5]="FFFFFF", [6]="C41F3B", [7]="0070DE", [8]="69CCF0",
    [9]="9482C9", [11]="FF7D0A",
}

-- Usage:
local icon = "|T" .. CLASS_ICONS[player:GetClass()] .. ":12:12:0:-2|t"
```

### Faction Detection (Reliable Method)
```lua
local RACE_FACTION = {
    [1] = "alliance",  [3] = "alliance",  [4] = "alliance",
    [7] = "alliance",  [11] = "alliance",
    [2] = "horde",     [5] = "horde",     [6] = "horde",
    [8] = "horde",     [10] = "horde",
}

local function getFactionColor(player)
    local race = player:GetRace()
    if RACE_FACTION[race] == "alliance" then return "0070DD"
    else return "FF2020" end
end
```

### GM Detection
```lua
player:IsGM()         -- true when .gm on is active (GM mode: invincible, invisible)
player:IsGMChat()     -- true when .gm chat on (shows Blizz badge in chat)
player:IsGMVisible()  -- true when GM is visible to players
player:GetGMRank()    -- returns GM level (0=player, 1=mod, 2=GM, 3=admin)

-- GM Blizz badge (texture tag):
local badge = "|TInterface/ChatFrame/UI-ChatIcon-Blizz:16:16:0:-2|t"
```

### Suppress Original Chat (Event 18)
```lua
RegisterPlayerEvent(18, function(_, player, msg, chatType, lang)
    if chatType ~= 1 then return end  -- only SAY
    -- ... do stuff ...
    return false  -- suppress the original /say output
end)
```

### Handle Dot Commands (Event 42)
```lua
RegisterPlayerEvent(42, function(_, player, command)
    if not player then return end
    local cmd = command:lower()

    if cmd == "mycommand" then
        -- handle it
        return false  -- suppress "unknown command"
    end
    -- .mycommand arg1 arg2 — extract args:
    local args = command:match("^mycommand%s+(.+)")
end)
```

### Combat Check Pattern
```lua
if player:IsInCombat() then
    player:SendNotification("You are in combat!")
    return
end
```

### Level Requirement Pattern
```lua
if player:GetLevel() < requiredLevel then
    player:SendNotification("You must be level " .. requiredLevel .. "!")
    return
end
```

### Z-Coordinate / Ground Snapping

`Player:Teleport()` does **NOT** do automatic ground snapping. TrinityCore's `HandleMoveWorldportAck()` uses the raw Z value directly. If your stored Z is slightly off, players fall through the terrain.

**Same-map ground snap** (works in Eluna single-state): use `player:GetMap():GetHeight(x, y)` — this queries the terrain height on the player's current map:
```lua
if player:GetMapId() == destMap then
    local groundZ = player:GetMap():GetHeight(destX, destY)
    if groundZ and groundZ > -10000 then
        local diff = math.abs(groundZ - destZ)
        if diff < 100 then destZ = groundZ + 2.0 end
    end
end
player:Teleport(destMap, destX, destY, destZ, destO)
```

**Cross-map ground snap**: `GetMapById()` only works in **multi-state** Eluna (registered as `METHOD_REG_WORLD`). In **single-state** mode (most servers), it's unavailable everywhere — even at script load time. For cross-map teleports, you must rely on accurate stored Z values. Use `.gps` ingame to get correct coordinates.

**Pitfall**: Don't cache `GetMapById()` results at load time hoping to use them later — in single-state mode, the call itself fails at load time too (error: "state: 571", "state: 0", etc.).

### Fixing Teleporter Coordinates: Use game_tele

When building or fixing a teleporter NPC, pull coordinates from TrinityCore's `game_tele` table — this is the same data `.tel <name>` uses, with verified Z values that don't clip through terrain.

```bash
# List all available teleport destinations
mysql -u trinity -p'change_me' -h 127.0.0.1 world -N \
  -e "SELECT name, map, position_x, position_y, position_z FROM game_tele ORDER BY name;"

# Search for a specific location
mysql -u trinity -p'change_me' -h 127.0.0.1 world -N \
  -e "SELECT name, map, position_x, position_y, position_z, orientation FROM game_tele WHERE name LIKE '%stormwind%';"
```

**Pitfall**: The `game_tele` table has 1500+ entries. Querying all at once via `terminal()` hits the 50KB stdout cap and truncates output (~1011 rows). Use targeted `WHERE name IN (...)` queries in batches of ~25 names, or `WHERE name LIKE '%term%'` for fuzzy matching. Names use PascalCase with no spaces (e.g., `NorthshireValley`, `TheTempleOfAtalHakkar`, `Zul'Drak`).

**Pitfall**: Some destinations in `game_tele` point to outdoor entrances rather than instance portals (e.g., `TheCullingOfStratholme` is at Caverns of Time on map 1, not inside the dungeon on map 571; `OldScarletMonastery` is on map 44). When updating a teleporter, verify the map ID makes sense for where players should land.

See `references/game-tele-names.md` for the full mapping of common teleporter labels to exact `game_tele` PascalCase names (the trickiest part of this workflow).

### Item Interaction Patterns

```lua
-- Give item to player
player:AddItem(itemId, count)

-- Check if player has item
if player:HasItem(itemId) then ... end

-- Remove item
player:RemoveItem(item, count)

-- Send item by mail (single item)
SendMail("Subject", "Body", player:GetGUIDLow(), 0, nil, 0, 0, 0, itemId, count)
```

### SendMail API (Global Function)

```lua
SendMail(subject, text, receiverGUIDLow, senderGUIDLow, stationary, delay, money, cod, entry1, amount1, entry2, amount2, ...)
```

Parameters:
- `subject` (string): Mail title
- `text` (string): Mail body — use `\n` for line breaks (NOT `||n`!)
- `receiverGUIDLow` (uint32): Receiver's low GUID (`player:GetGUIDLow()`)
- `senderGUIDLow` (uint32, default 0): Sender's low GUID (0 = appears as "Unknown")
- `stationary` (uint32, default nil): Mail stationery type — pass `nil` for default (41). NOT exposed as `MAIL_STATIONERY_DEFAULT` constant!
- `delay` (uint32, default 0): Delivery delay in milliseconds (0 = instant)
- `money` (uint32, default 0): Copper to attach
- `cod` (uint32, default 0): COD copper amount
- Entry/amount pairs: Up to 12 item attachments as alternating entry/amount args

```lua
-- Example: Welcome mail with 1 book + 4 bags (5 item attachments)
SendMail("Welcome!", "Hello!", guid, 0, nil, 0, 0, 0,
    900100, 1,   -- 1x book
    23162, 1,    -- bag 1
    23162, 1,    -- bag 2
    23162, 1,    -- bag 3
    23162, 1)    -- bag 4

-- Example: Mail with gold reward
SendMail("Quest Reward", "Well done!", guid, 0, nil, 0, 50000, 0)  -- 5 gold

-- Example: GM mail (stationery 61)
SendMail("GM Notice", "Your ticket was resolved.", guid, 0, 61, 0, 0, 0)
```

**Pitfall:** `MAIL_STATIONERY_DEFAULT` is not a Lua constant — pass `nil` (see Pitfall #17).
**Pitfall:** Use `\n` for line breaks in mail text, NOT `||n` (see Pitfall #16).
**Pitfall:** New item entries require a full server restart (see Pitfall #18).
**Pitfall:** MAX_MAIL_ITEMS is 12 — you can attach up to 12 different items per mail.

### Custom Readable Book Item (Multi-Page)

Create a custom book that players can right-click to read, with multiple pages.

**1. Create `item_template` entry:**

```sql
INSERT INTO item_template 
(entry, class, subclass, name, displayid, Quality, Flags, BuyCount, BuyPrice, SellPrice,
 InventoryType, AllowableClass, RequiredLevel, maxcount, stackable, bonding,
 description, PageText, PageMaterial, Material, RandomProperty, ItemLimitCategory)
VALUES
(900100, 15, 0, 'My Custom Book', 9319, 1, 1024, 1, 0, 0,
 0, -1, 0, 0, 1, 0,
 'A descriptive subtitle.', 900100, 1, 0, 0, 0);
```

Key fields:
- `class = 15` (Miscellaneous), `subclass = 0` — standard for books/notes
- `Flags = 1024` (0x0400) — marks item as readable (shows "Right Click to Read")
- `PageText` — ID of first `page_text` entry
- `PageMaterial = 1` — paper/parchment texture (0=default, 1=paper, 2=stone, 3=metal, 4=wood, 5=holy)
- `displayid = 9319` — "An Unopened Tome of Advice" model (WotLK 3.3.5a). Use existing display IDs only!
- `bonding = 0` (not bound), `maxcount = 0` (unlimited), `stackable = 1`

**2. Create `page_text` entries (chain via NextPageID):**

```sql
-- Page 1 (first page — PageText points here)
INSERT INTO page_text (ID, Text, NextPageID, VerifiedBuild) VALUES
(900100, 'Page 1 content here.\n\nUse \n for line breaks.', 900101, 0);

-- Page 2
INSERT INTO page_text (ID, Text, NextPageID, VerifiedBuild) VALUES
(900101, 'Page 2 content here.', 900102, 0);

-- Page 3 (last page — NextPageID = 0)
INSERT INTO page_text (ID, Text, NextPageID, VerifiedBuild) VALUES
(900102, 'Page 3 content here.\nThe end.', 0, 0);
```

**3. Send via mail or add directly:**

```lua
-- Via mail (can include other items)
SendMail("You've Got Mail", "See attached!", guid, 0, nil, 0, 0, 0, 900100, 1)

-- Direct add
player:AddItem(900100, 1)
```

**Pitfall:** `page_text.Text` uses `\n` for line breaks, same as mail body.
**Pitfall:** New `item_template` entries require full server restart (see Pitfall #18).
**Pitfall:** If `displayid` doesn't exist in the client, the item shows as a red question mark (see Pitfall #19). Always verify display IDs against items known to work in your expansion.
**Pitfall:** After creating the item, clear client WDB cache (`itemcache.wdb`, `pagetextcache.wdb`) if the client previously cached a version without the item.
-- senderGUIDLow = 0 sends from "Server" / system mail
-- stationary: pass nil for MAIL_STATIONERY_DEFAULT (the constant is NOT exposed to Lua!)
SendMail("Subject", "Body", player:GetGUIDLow(), 0, nil, 0, 0, 0, itemId, count)

-- Multiple items (up to 12 entry/amount pairs):
SendMail("Loot", "Enjoy!", player:GetGUIDLow(), 0, nil, 0, 0, 0,
    23162, 1,   -- item 1
    23162, 1,   -- item 2 (same entry, separate stack for non-stackable items like bags)
    6948, 1)    -- item 3
```

### Money/Copper Patterns
```lua
-- Check copper (10000 = 1 gold)
if player:GetCoinage() >= 50000 then
    player:ModifyMoney(-50000)  -- remove 5g
end

-- Format copper to gold string
local function formatMoney(copper)
    local g = math.floor(copper / 10000)
    local s = math.floor((copper % 10000) / 100)
    local c = copper % 100
    return string.format("|cFFFFD700%dg|r |cffC0C0C0%ds|r |cffCD7F32%dc|r", g, s, c)
end
```

---

## Flight Paths & Riding Skills

### Unlock All Flight Paths for All Characters

Flight path knowledge is stored per-character in the `characters` table, column `taximask` (TEXT). The format is **14 space-separated uint32 values** (448 bits total). Each bit represents a taxi node.

**Existing characters — SQL UPDATE:**
```sql
UPDATE characters SET taximask = '4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 ';
```

**New characters — MySQL BEFORE INSERT trigger:**
```sql
DELIMITER //
CREATE TRIGGER auto_all_flight_paths
BEFORE INSERT ON characters
FOR EACH ROW
BEGIN
    SET NEW.taximask = '4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 ';
END//
DELIMITER ;
```

**No restart required** — taxi mask is loaded from DB on each player login.

**Pitfall:** `taximask` values vary in length between characters. TrinityCore parses them as space-separated uint32s regardless of trailing spaces. Setting bits for non-existent nodes is harmless — TC ignores them.

### Make Riding Skills Free

Riding skill costs are in `world.trainer_spell` where `ReqSkillLine = 762` (Riding). **Not** in `npc_trainer` — riding trainers use DBC-sourced trainer data loaded into `trainer_spell`.

```sql
-- Make all riding/flying skills free at every trainer
UPDATE trainer_spell SET MoneyCost = 0 WHERE ReqSkillLine = 762;
```

**No restart required** — trainer data is read from DB on each interaction.

Key spell IDs (ReqSkillLine = 762):

| SpellID | Skill | Level | Default Cost |
|---------|-------|-------|-------------|
| 33388 | Apprentice Riding (60% ground) | 20 | 40s |
| 33391 | Journeyman Riding (100% ground) | 40 | 50g |
| 34090 | Artisan Riding (150% flying) | 60 | 250g |
| 34091 | Master Riding (310% flying) | 70 | 5000g |
| 54197 | Cold Weather Flying (Northrend) | 77 | 1000g |
| 40120 | Swift Flight Form (Druid) | 71 | 200g |

**Pitfall:** There is NO `Rate.Taxi` or `Rate.Training` config option in TrinityCore 3.3.5a. The only way to make riding free is via the database or C++ patch.

### Make Flight Paths Free (C++ Patch)

Taxi flight costs are calculated in C++ at runtime — no database table stores them. The cost comes from `dest_i->second.price` in `ObjectMgr::GetTaxiPath()`.

**Patch:** In `source/tc/src/server/game/Globals/ObjectMgr.cpp`, find `GetTaxiPath()` and change:
```cpp
cost = dest_i->second.price;
```
to:
```cpp
cost = 0; // Free flight paths
```

**Requires rebuild + server restart.** Use ccache (`-DCMAKE_CXX_COMPILER_LAUNCHER=ccache`) to keep rebuilds fast.

### Spell / Buff Patterns
```lua
-- Cast spell on self
player:CastSpell(player, spellId)

-- Learn spell
player:LearnSpell(spellId)

-- Unlearn spell
player:RemoveSpell(spellId)

-- Common buff spell IDs (WotLK 3.3.5a):
-- 48102 = Stamina buff
-- 48100 = Intellect buff
-- 48073 = Spirit buff
-- 48074 = Kings (all stats)
-- 36880 = Arcane Intellect
-- 42995 = Arcane Brilliance
```

### Mount Patterns
```lua
-- Learn riding skill + mount spell
player:LearnSpell(34090)  -- Artisan Riding (300)
player:LearnSpell(32244)  -- Swift Blue Gryphon (flying mount)

-- Common mount spell IDs:
-- 32244 = Swift Blue Gryphon
-- 32246 = Swift Red Wind Rider
-- 46628 = Swift White Hawkstrider
-- 63796 = Mimiron's Head
-- 71342 = Big Love Rocket
```

---

## Gossip NPC Scripts (Eluna) — Complete Guide

### GossipMenuAddItem API

```lua
Player:GossipMenuAddItem(icon, msg, sender, intid)
Player:GossipMenuAddItem(icon, msg, sender, intid, code)
Player:GossipMenuAddItem(icon, msg, sender, intid, code, popup)
Player:GossipMenuAddItem(icon, msg, sender, intid, code, popup, money)
```

Parameters:
- `icon` (number): 0=bubble, 1=bag, 2=flight, 3=book, 4=wheel, 6=bag-dot, 8=tabard, 9=2swords, 10=dot
- `msg` (string): Menu item text. Supports `|cffRRGGBB` color codes.
- `sender` (number): Passed to OnGossipSelect. Use for category/menu identification.
- `intid` (number): Passed to OnGossipSelect. Use for specific option identification.
- `code` (bool): If true, shows a text input box on click.
- `popup` (string): If non-empty, shows a confirmation popup.
- `money` (number): Required copper (client-side check only).

### GossipSendMenu

```lua
player:GossipSendMenu(npc_text_id, creature)  -- creature gossip
player:GossipSendMenu(npc_text_id, item)      -- item gossip
player:GossipSendMenu(npc_text_id, object, menuId)  -- player gossip (menuId required!)
```

First arg is the `npc_text` database ID (1 = generic greeting). It does NOT need to match NPC_ENTRY.

### GossipComplete — Close After Teleport
```lua
player:Teleport(map, x, y, z, o)
player:GossipComplete()  -- close the gossip window
```

### Best Teleporter Pattern: Dynamic sender/intid

```lua
local NPC_ID = 900000

local T = {
    [1] = { "Horde Cities", "horde",
        {"Orgrimmar", 1, 1503, -4415.5, 22, 0},
        {"Undercity", 0, 1831, 238.5, 61.6, 0},
    },
    [2] = { "Alliance Cities", "alliance",
        {"Stormwind", 0, -8905, 560, 94, 0.62},
        {"Ironforge", 0, -4795, -1117, 499, 0},
    },
    [3] = { "Neutral", "both",
        {"Dalaran", 571, 5826, 470, 659, 1.4, level=68},
    },
}

-- Race-based faction detection (reliable on TrinityCore — GetTeam() returns 469/67, not 0/1!)
local ALLIANCE_RACES = { [1]=true, [3]=true, [4]=true, [7]=true, [11]=true }
local function getPlayerFaction(player)
    return ALLIANCE_RACES[player:GetRace()] and "alliance" or "horde"
end

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    local pf = getPlayerFaction(player)
    for i, v in ipairs(T) do
        if v[2] == "both" or v[2] == pf then
            player:GossipMenuAddItem(0, v[1], i, 0)
        end
    end
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    if sender == 0 then OnHello(event, player, creature); return end  -- Back
    if intid == 0 then  -- Show submenu
        player:GossipClearMenu()
        for i, v in ipairs(T[sender]) do
            if i > 2 then
                player:GossipMenuAddItem(0, v[1], sender, i)
            end
        end
        player:GossipMenuAddItem(0, "Back", 0, 0)
        player:GossipSendMenu(1, creature)
        return
    else
        -- Teleport
        if player:IsInCombat() then
            player:SendNotification("You are in combat!")
            return
        end
        if T[sender][intid].level and player:GetLevel() < T[sender][intid].level then
            player:SendNotification("Level " .. T[sender][intid].level .. " required!")
            return
        end
        local name, map, x, y, z, o = table.unpack(T[sender][intid])
        player:SendBroadcastMessage("|cff00FF00Teleporting to " .. name .. "!|r")
        player:Teleport(map, x, y, z, o)
        -- Don't call GossipComplete after Teleport — player object is invalidated!
    end
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

### Multi-Vendor Gossip Pattern (Official Eluna Example)
```lua
-- Single NPC that opens different vendor menus
local NPC_ID = 900001

local function OnHello(event, player, creature)
    -- NOTE: NPC greeting text goes in npc_text DB table, NOT as GossipMenuAddItem.
    -- Use GossipSendMenu(npc_text_id, creature) to show the DB greeting.
    -- Then add only actionable menu items below.
    player:GossipClearMenu()
    player:GossipMenuAddItem(1, "Reagents Vendor", 0, 1)
    player:GossipMenuAddItem(1, "Gem Vendor", 0, 2)
    player:GossipMenuAddItem(1, "Enchanting Vendor", 0, 3)
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    if intid == 1 then player:SendListInventory(creature)
    elseif intid == 2 then player:SendListInventory(creature)
    elseif intid == 3 then player:SendListInventory(creature)
    end
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

### Buff NPC Pattern
```lua
local NPC_ID = 900002

local BUFFS = {
    {"Kings (All Stats)", 48074},
    {"Stamina", 48102},
    {"Intellect", 48100},
    {"Spirit", 48073},
    {"Arcane Brilliance", 42995},
}

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    for i, b in ipairs(BUFFS) do
        player:GossipMenuAddItem(0, b[1], 0, i)
    end
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    if BUFFS[intid] then
        player:CastSpell(player, BUFFS[intid][2])
    end
    OnHello(event, player, creature)
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

### Heal NPC Pattern
```lua
local function OnHello(event, player, creature)
    player:GossipClearMenu()
    player:GossipMenuAddItem(0, "Heal me", 0, 1)
    player:GossipMenuAddItem(0, "Remove debuffs", 0, 2)
    player:GossipMenuAddItem(0, "Resurrect (if dead)", 0, 3)
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    if intid == 1 then
        player:SetHealth(player:GetMaxHealth())
        player:SetPower(player:GetMaxPower(0), 0)  -- mana
        player:SendNotification("You have been healed!")
    elseif intid == 2 then
        -- Remove all debuffs (dispel)
        for i = 0, 39 do
            local aura = player:GetAura(i)
            if aura and not aura:IsPositive() then
                aura:Remove()
            end
        end
        player:SendNotification("Debuffs removed!")
    elseif intid == 3 then
        if player:IsDead() then
            player:ResurrectPlayer(100)
            player:SendNotification("Resurrected!")
        end
    end
    OnHello(event, player, creature)
end
```

### Trainer NPC Pattern
```lua
-- Profession trainer
local NPC_ID = 900003

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    player:GossipMenuAddItem(0, "Train Blacksmithing", 0, 164)
    player:GossipMenuAddItem(0, "Train Alchemy", 0, 171)
    player:GossipMenuAddItem(0, "Train Mining", 0, 186)
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    -- intid = skill ID
    if player:HasSkill(intid) then
        player:SendNotification("You already know this profession!")
    else
        player:SetSkill(intid, 0, 450, 450)  -- skill, cur, max, permMax
        player:SendNotification("Profession learned!")
    end
    OnHello(event, player, creature)
end
```

---

## Common Script Templates (Community-Proven)

### Welcome Message (Login Announcement)
```lua
RegisterPlayerEvent(3, function(_, player)
    local name = player:GetName()
    local level = player:GetLevel()
    -- Personal welcome
    player:SendBroadcastMessage("|cff69CCF0[Server]|r Welcome, |cffFFD100" .. name .. "|r!")
    -- Server-wide announcement
    Global.SendWorldMessage("|cff69CCF0[Server]|r |cff00FF00" .. name .. "|r (Lv" .. level .. ") has come online!")
end)
```

### Kill Announcer (PvP)
```lua
RegisterPlayerEvent(6, function(_, killer, killed)
    local kName = killer:GetName()
    local vName = killed:GetName()
    local kLevel = killer:GetLevel()
    local vLevel = killed:GetLevel()
    Global.SendWorldMessage("|cffFF0000[PvP]|r |cffFFD100" .. kName .. "|r (Lv" .. kLevel .. ") killed |cffFFD100" .. vName .. "|r (Lv" .. vLevel .. ")!")
end)
```

### Level-Up Announcer
```lua
local MAX_LEVEL = 80

RegisterPlayerEvent(13, function(_, player, oldLevel)
    local newLevel = player:GetLevel()
    local name = player:GetName()

    if newLevel >= MAX_LEVEL then
        Global.SendWorldMessage("|cffFF8000[!]|r |cff00FF00" .. name .. "|r has reached |cffFF8000Level " .. MAX_LEVEL .. "|r! Congratulations!")
    end
end)
```

### Skill Max Announcer
```lua
local MIN_VALUE = 300
local announced = {}

RegisterPlayerEvent(43, function(_, player, skillId, skillValue)
    if not player or not player:IsInWorld() then return end
    local maxVal = player:GetMaxSkillValue(skillId)
    if not maxVal or maxVal < MIN_VALUE or skillValue < maxVal then return end

    local guid = player:GetGUIDLow()
    announced[guid] = announced[guid] or {}
    if announced[guid][skillId] then return end
    announced[guid][skillId] = true

    Global.SendWorldMessage("|cff69CCF0[Server]|r |cffFFD100" .. player:GetName() .. "|r mastered a skill to " .. maxVal .. "!")
end)

RegisterPlayerEvent(3, function(_, player)
    announced[player:GetGUIDLow()] = nil
end)
-- IMPORTANT: Do NOT return a number from OnSkillChange (event 43)!
```

### World Chat System
```lua
-- .world <msg> for one-shot, .world to toggle mode
-- .world show off/on to opt out of receiving world messages (default: on)
local worldMode = {}
local worldHide = {}  -- players who opted out of seeing world messages
local COLOR_ALLIANCE = "0070DD"
local COLOR_HORDE = "FF2020"
local RACE_FACTION = {
    [1]="alliance", [3]="alliance", [4]="alliance", [7]="alliance", [11]="alliance",
    [2]="horde", [5]="horde", [6]="horde", [8]="horde", [10]="horde",
}

local CLASS_COLORS = {
    [1]="C79C6E", [2]="F58CBA", [3]="ABD473", [4]="FFF569",
    [5]="FFFFFF", [6]="C41F3B", [7]="0070DE", [8]="69CCF0",
    [9]="9482C9", [11]="FF7D0A",
}

RegisterPlayerEvent(18, function(_, player, msg, chatType, lang)
    if chatType ~= 1 then return end
    if not worldMode[player:GetGUIDLow()] then return end

    local name = player:GetName()
    local fc = RACE_FACTION[player:GetRace()] == "alliance" and COLOR_ALLIANCE or COLOR_HORDE
    local cc = CLASS_COLORS[player:GetClass()] or "FFFFFF"
    local line = "|cff69CCF0[World]|r |cff" .. cc .. name .. "|r: " .. msg

    local players = GetPlayersInWorld()
    if players then
        for _, p in ipairs(players) do
            if not worldHide[p:GetGUIDLow()] then
                p:SendBroadcastMessage(line)
            end
        end
    end
    return false
end)

RegisterPlayerEvent(42, function(_, player, command)
    if not player then return end
    local cmd = command:lower()

    -- .world show off/on — check BEFORE catch-all .world <msg> pattern!
    local showArg = cmd:match("^world%s+show%s+(%S+)$") or cmd:match("^w%s+show%s+(%S+)$")
    if showArg then
        if showArg == "off" then
            worldHide[player:GetGUIDLow()] = true
            player:SendBroadcastMessage("|cff69CCF0[World]|r You will |cFFFF0000no longer|r see world messages.")
        elseif showArg == "on" then
            worldHide[player:GetGUIDLow()] = nil
            player:SendBroadcastMessage("|cff69CCF0[World]|r World messages |cff00FF00re-enabled|r.")
        end
        return false
    end

    local singleMsg = command:match("^[Ww]orld%s+(.+)")
    if singleMsg then
        -- ... broadcast logic ...
        return false
    end

    if cmd == "world" or cmd == "w" then
        local guid = player:GetGUIDLow()
        worldMode[guid] = not worldMode[guid]
        if worldMode[guid] then
            player:SendBroadcastMessage("|cff69CCF0[World]|r Enabled. Type .world again to exit.")
        else
            player:SendBroadcastMessage("|cff69CCF0[World]|r Disabled.")
        end
        return false
    end
end)
```

### Transmogrification NPC (Rochet2's Pattern)
```lua
-- Based on ElunaLuaEngine/Scripts/Custom/Transmogrifier.lua
-- Uses player gossip with unique MenuId for per-player state
local NPC_ID = 900004
local MENU_ID = 900004

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    player:GossipMenuAddItem(4, "Transmogrify Equipment", 1, 0)
    player:GossipMenuAddItem(4, "Remove Transmogrification", 2, 0)
    player:GossipSendMenu(1, creature)
end

-- Full transmog requires AIO (Addon IO) for client-side slot selection
-- See: https://github.com/ElunaLuaEngine/Scripts/blob/master/Custom/Transmogrifier.lua
```

### Anti-Cheat Teleport Check
```lua
-- Detect speed hacking / teleport hacking
local lastPos = {}

RegisterPlayerEvent(27, function(_, player, newZone, newArea)
    if not player or player:IsGM() then return end

    local guid = player:GetGUIDLow()
    local x, y, z = player:GetX(), player:GetY(), player:GetZ()
    local now = os.time()

    if lastPos[guid] then
        local dx = x - lastPos[guid].x
        local dy = y - lastPos[guid].y
        local dist = math.sqrt(dx*dx + dy*dy)
        local dt = now - lastPos[guid].t

        if dt > 0 and dist / dt > 50 then  -- 50 yards/sec threshold
            print("[ANTICHEAT] " .. player:GetName() .. " moved " .. string.format("%.0f", dist) .. " yards in " .. dt .. "s")
            -- player:Teleport(lastPos[guid].map, lastPos[guid].x, lastPos[guid].y, lastPos[guid].z, 0)
        end
    end

    lastPos[guid] = { x=x, y=y, z=z, t=now, map=player:GetMapId() }
end)
```

### Duel Reward
```lua
RegisterPlayerEvent(11, function(_, player, winner, type)
    if not winner then return end
    -- type: 0=draw, 1=won, 2=fled
    if type == 1 then
        winner:ModifyMoney(10000)  -- 1 gold reward
        winner:SendBroadcastMessage("|cff00FF00You won the duel! +1 gold|r")
    end
end)
```

### Death Location Saver
```lua
local deathLocations = {}

RegisterPlayerEvent(35, function(_, player)
    -- OnRepop — save death location
    deathLocations[player:GetGUIDLow()] = {
        map = player:GetMapId(),
        x = player:GetX(),
        y = player:GetY(),
        z = player:GetZ(),
    }
end)
```

### Auto-Learn Riding on Level Up
```lua
RegisterPlayerEvent(13, function(_, player, oldLevel)
    local newLevel = player:GetLevel()

    if newLevel >= 20 and oldLevel < 20 then
        player:LearnSpell(33388)   -- Apprentice Riding (60%)
        player:SendNotification("You learned Apprentice Riding!")
    elseif newLevel >= 40 and oldLevel < 40 then
        player:LearnSpell(33391)   -- Journeyman Riding (100%)
        player:SendNotification("You learned Journeyman Riding!")
    elseif newLevel >= 60 and oldLevel < 60 then
        player:LearnSpell(34090)   -- Artisan Riding (150%)
        player:SendNotification("You learned Artisan Riding!")
    elseif newLevel >= 70 and oldLevel < 70 then
        player:LearnSpell(34091)   -- Master Riding (310%)
        player:SendNotification("You learned Master Riding!")
    end
end)
```

### Creating Custom Book Items (Readable Guides, Journals, Tomes)

To create a custom readable book item (multi-page guide, quest journal, etc.):

**1. Create the item in `item_template`:**
```sql
INSERT INTO world.item_template
(entry, class, subclass, name, displayid, Quality, Flags, BuyCount, BuyPrice, SellPrice,
 InventoryType, AllowableClass, RequiredLevel, maxcount, stackable, bonding,
 description, PageText, PageMaterial, Material, RandomProperty, ItemLimitCategory)
VALUES
(900100, 15, 0, 'Guide Title', 13005, 1, 1024, 1, 0, 0,
 0, -1, 0, 0, 1, 0,
 'Description shown in tooltip.', 900100, 1, 0, 0, 0);
```

Key fields:
- `class = 15` (Miscellaneous), `subclass = 0`
- `Flags = 1024` (0x0400) — marks the item as a readable book
- `PageText` — points to the first `page_text.ID`
- `PageMaterial = 1` (parchment/paper look)
- `bonding = 0` (not bound) or `1` (BoP)
- `maxcount = 0` (unlimited) or `1` (unique)
- `displayid` — book appearance model. Good choices: `13005` (Tome of Divinity), `1143` (journal), `9135` (tome), `7138` (small journal)

**2. Create page_text entries (multi-page chain):**
```sql
INSERT INTO world.page_text (ID, Text, NextPageID, VerifiedBuild) VALUES
(900100, 'Page 1 content here.\n\nUse \\n for line breaks.', 900101, 0),
(900101, 'Page 2 content.\n\nNextPageID links to the next page.', 900102, 0),
(900102, 'Final page.\n\nLast page has NextPageID = 0.', 0, 0);
```

Key rules:
- Each page links to the next via `NextPageID` (0 = last page)
- Use `\n` for line breaks in page text (same as mail body)
- `Text` is `longtext` — no practical length limit, but the book UI shows ~800 chars per page
- `VerifiedBuild` can be 0 for custom items

**3. Reload and test:**
```bash
echo "reload item_template" > /tmp/ws_input  # MUST reload items first!
sleep 3
echo "reload eluna" > /tmp/ws_input           # then reload scripts
```

**4. Send the book via mail or add to inventory:**
```lua
-- Via mail attachment
SendMail("Your Guide", "Read this!", player:GetGUIDLow(), 0, nil, 0, 0, 0, 900100, 1)

-- Direct add to inventory
player:AddItem(900100, 1)
```

**Common Display IDs for Books:**
| DisplayID | Appearance | Used By |
|-----------|-----------|---------|
| 13005 | Large tome | Tome of Divinity |
| 1143 | Medium book | Morgan Ladimore, Jitter's Journal |
| 9135 | Small tome | Tome of Thomas Thomson |
| 7138 | Small journal | Grelin Whitebeard's Journal |
| 3426 | Brown book | Berard's Journal, Brazie's Guide |
| 8117 | Cookbook | An Exotic Cookbook |
| 8132 | Scroll-like | The Lay of Ameth'Aran |

---

## NPC Spawn & Database

### Custom NPC Deployment (SQL Pattern)
```sql
-- 1. creature_template — defines the NPC
INSERT INTO world.creature_template
    (Entry, Name, SubName, IconName, ModelId1, gossip_menu_id,
     minlevel, maxlevel, faction, npcflag, scale, unit_class)
VALUES
    (900000, 'NPC Name', 'Subtitle', 'Directions', 26355, 900000,
     80, 80, 35, 3, 1.0, 1);

-- 2. gossip_menu + npc_text — required for gossip to work!
--    MenuID is smallint (max 65535), so if Entry > 65535 use a separate MenuID
INSERT IGNORE INTO world.gossip_menu (MenuID, TextID, VerifiedBuild) VALUES (50000, 900000, 0);
INSERT IGNORE INTO world.npc_text (ID, text0_0, text0_1) VALUES (900000, 'Welcome, traveler!', 'Welcome, traveler!');

-- 3. creature — spawns the NPC in the world
INSERT INTO world.creature
    (guid, id, map, spawnMask, position_x, position_y, position_z, orientation)
VALUES
    (9000000, 900000, 571, 1, 5804.34, 625.82, 647.77, 3.89);
```

### NPC Fields Reference

| Field | Values | Notes |
|-------|--------|-------|
| `npcflag` | 1=GOSSIP, 2=QUEST, 3=BOTH, 16=TRAINER, 128=VENDOR | Combine with OR: `npcflag=129` = gossip+vendor |
| `faction` | 35=neutral friendly, 14=hostile, 11=friendly to players | |
| `gossip_menu_id` | Must be **non-zero** AND ≤ 65535 (smallint limit!) | |
| `ModelId1` | 26355=Ethereal, 4677=Human Male, 16925=Ogre | Use `.npc info ingame` to find IDs |
| `spawnMask` | 1=normal, 2=heroic | |
| `unit_class` | 1=Warrior, 2=Paladin, 3=Hunter, 4=Rogue | Affects HP/mana pool |
| `scale` | 1.0=normal | 2.0 = double size |

### Common Creature Models
```sql
26355  = Ethereal (mystical warper)
4677   = Human Male
16925  = Ogre
```

---

## NPCbot Audit & Equipment Reference

For NPCbot-specific auditing, equipment SQL, and RBAC structure, see:
- `references/npcbot-trickerer-setup.md` — canonical setup, flags_extra, creature_template values
- `references/npcbot-audit-methodology.md` — step-by-step audit, equipment SQL patterns, pitfalls

### Common NPCbot Queries
```sql
-- List all bots with equipment status
SELECT c.entry, ct.name,
  CASE WHEN c.equipMhEx=0 AND c.equipHead=0 THEN 'EMPTY' ELSE 'EQUIPPED' END as status
FROM characters_npcbot c
JOIN world.creature_template ct ON c.entry = ct.entry
WHERE c.entry BETWEEN 70000 AND 71000;

-- Check NPCbot RBAC permissions
SELECT p.id, p.name FROM rbac_permissions p WHERE p.id >= 70000 ORDER BY p.id;
```
21454  = Blood Elf Female
17067  = Skeleton
6382   = Ghost
```

---

## Cross-Core Eluna Compatibility

Eluna (and its fork ALE for AzerothCore) provides a largely unified API across all supported cores — but there are critical differences an AI must know to write portable scripts.

### Event ID Consistency Across Cores

**Player events** have the same numeric IDs across TrinityCore, AzerothCore, and CMaNGOS/MaNGOS (all use the original Eluna numbering from `hooks/Hooks.h`). The event IDs listed in the pitfalls section work on ALL cores.

**Creature events** are similarly consistent:
```
1=ON_ENTER_COMBAT, 2=ON_LEAVE_COMBAT, 3=ON_TARGET_DIED, 4=ON_DIED,
5=ON_SPAWN, 6=ON_REACH_WP, 7=ON_AIUPDATE, 8=ON_RECEIVE_EMOTE,
9=ON_DAMAGE_TAKEN, 10=ON_PRE_COMBAT, 12=ON_OWNER_ATTACKED,
14=ON_HIT_BY_SPELL, 15=ON_SPELL_HIT_TARGET, 19=ON_JUST_SUMMONED_CREATURE,
20=ON_SUMMONED_CREATURE_DESPAWN, 22=ON_SUMMONED, 23=ON_RESET,
24=ON_REACH_HOME, 26=ON_CORPSE_REMOVED, 27=ON_MOVE_IN_LOS,
30=ON_DUMMY_EFFECT, 31=ON_QUEST_ACCEPT, 34=ON_QUEST_REWARD,
35=ON_DIALOG_STATUS, 36=ON_ADD, 37=ON_REMOVE
```

**Gossip events** are universal: Event 1 = `GOSSIP_EVENT_ON_HELLO`, Event 2 = `GOSSIP_EVENT_ON_SELECT`.

**Item events** are universal: Event 1 = `ITEM_EVENT_ON_USE`, Event 2 = `ITEM_EVENT_ON_QUEST`, Event 3 = `ITEM_EVENT_ON_EQUIP`, Event 4 = `ITEM_EVENT_ON_UNEQUIP`.

**Key insight:** If you write an Eluna script for TrinityCore 3.3.5a, it runs unmodified on AzerothCore, CMaNGOS Classic/TBC/WotLK, and the Cata Preservation Project (all with Eluna). The event numbering is part of the Eluna engine, not the core.

### API Availability Differences

While most Eluna methods work everywhere, some are core-specific:

| Method | TrinityCore | AzerothCore | CMaNGOS | Notes |
|--------|-------------|-------------|---------|-------|
| `player:GetTeam()` | ✅ 469/67 | ✅ 469/67 | ⚠️ **0/1** | Different constants! |
| `player:GetGMRank()` | ✅ 0-4 | ✅ 0-4 | ✅ 0-4 | Core-agnostic |
| `WorldDBQuery()` | ✅ | ✅ | ✅ | Cross-core |
| `CharDBExecute()` | ✅ | ✅ | ✅ | Cross-core |
| `SendMail()` | ✅ | ✅ | ✅ | Same API everywhere |
| `player:GetMap():GetHeight()` | ✅ | ✅ | ⚠️ May differ | CMaNGOS terrain format |
| `GetPlayersInWorld()` | ✅ | ✅ | ✅ | Same everywhere |
| `player:CastSpell()` | ✅ | ✅ | ✅ | Same everywhere |
| `player:Teleport()` | ✅ | ✅ | ✅ | Same everywhere |
| `player:GetGuildId()` | ✅ | ✅ | ✅ | Cross-core |
| `player:GetGuildName()` | ✅ | ✅ | ✅ | Cross-core |

### The GetTeam() Problem (Expanded)

This is the most common cross-core portability bug:

| Core | `player:GetTeam()` returns | Why |
|------|---------------------------|-----|
| **TrinityCore** (all branches) | **469** (Alliance) or **67** (Horde) | Faction template ID from `FactionTemplate.dbc` |
| **AzerothCore** | **469** or **67** | Inherits TC behavior |
| **Cata Preservation Project** | **469** or **67** | TC-based |
| **CMaNGOS Classic/TBC/WotLK** | **0** (Alliance) or **1** (Horde) | Returns team index |
| **MaNGOS** (all versions) | **0** or **1** | Original behavior |
| **SkyFire 548** | **469** or **67** | Forked from TC |

**Universal portable solution (works on ALL cores):**
```lua
local ALLIANCE_RACES = { [1]=true, [3]=true, [4]=true, [7]=true, [11]=true }
local function isAlliance(player)
    return ALLIANCE_RACES[player:GetRace()] == true
end
local function getFaction(player)
    return isAlliance(player) and "alliance" or "horde"
end
```

### Eluna vs ALE (AzerothCore Lua Engine)

AzerothCore ships **ALE** (AzerothCore Lua Engine), a fork of Eluna. The API is intentionally compatible — scripts work without changes:

| Aspect | Eluna (TC/CMaNGOS) | ALE (AzerothCore) |
|--------|-------------------|-------------------|
| **Source** | `ElunaLuaEngine/Eluna` | `azerothcore/mod-eluna` |
| **Event IDs** | Same | Same (identical numbering) |
| **API Methods** | Same | Same (identical signatures) |
| **Installation** | Built-in TC fork | `mod-eluna` module |
| **State Mode** | Single-state default | Single-state default |

**Verdict:** Write once, run on both. No compatibility shim needed.

### Expansion-Specific Eluna Hooks

Some events only exist in certain expansions because the underlying C++ hook doesn't exist in older cores:

| Event ID | Name | Available On | Notes |
|----------|------|-------------|-------|
| 44 | `ON_LEARN_SPELL` | TC 3.3.5+ | Missing in some CMaNGOS builds |
| 45 | `ON_ACHIEVEMENT_COMPLETE` | WotLK+ only | Achievements don't exist in Vanilla/TBC |
| 49 | `ON_SEND_MAIL` | TC 3.3.5+ | Missing in some CMaNGOS |
| 54 | `ON_QUEST_STATUS_CHANGED` | TC 3.3.5+ | Not in vanilla CMaNGOS |

**Rule:** Events 1–43 safe for all WotLK+ cores. Events 44+ only on newer TC/AC builds. Vanilla/TBC CMaNGOS may lack events 44+.

### Cross-Expansion Race/Class/Maps IDs

| Expansion | Races | Classes | Continents |
|-----------|-------|---------|-----------|
| **Vanilla 1.12** | 1-8 (no BE/Draenei) | 1-5,7-9,11 (no DK) | EK(0), Kalimdor(1) |
| **TBC 2.4.3** | 1-11 (adds BE,Draenei) | 1-5,7-9,11 (no DK) | +Outland(530) |
| **WotLK 3.3.5** | 1-11 | 1-11 (adds DK) | +Northrend(571) |
| **Cata 4.3.4** | 1-11 (Gnome Hunter, etc.) | 1-11 (new combos) | +Revamped old world, Vashj'ir, Mount Hyjal, Deepholm, Uldum, Twilight Highlands |
| **MoP 5.4.8** | 1-11 + Pandaren(22,24) | 1-11 + Monk(10) | +Pandaria |
| **WoD+** | +Allied Races | +DH(12, from Legion) | +Draenor, Broken Isles, etc. |

**Pitfall:** Race ID 10 = Blood Elf (TBC+), Race ID 22/24 = Pandaren (MoP+). Class ID 6 = Death Knight (WotLK+), Class 10 = Monk (MoP+), Class 12 = Demon Hunter (Legion+). Writing cross-expansion scripts should check these boundaries.

---

## Databases

| Database | Purpose |
|----------|---------|
| `auth` | Accounts, realmlist, bans |
| `characters` | Characters, inventory, quests, guilds |
| `world` | Creatures, quests, items, gameobjects (~190 tables) |

### Connection
```bash
# Application user (Eluna scripts, admin panel, etc.)
mysql -u trinity -p'change_me' -h 127.0.0.1

# Root access (schema changes, backup/restore, admin operations)
# Debian/Ubuntu MariaDB/MySQL root uses socket auth — no password, but needs root
sudo mysql
```

**Pitfall:** `mysql -u root -p'...' world` fails with "Access denied for user 'root'@'localhost'" — MySQL root uses socket authentication on default Debian/Ubuntu installs. Use `sudo mysql` for root-level operations (DB creation, grants, backup imports). The application user (e.g. `trinity`) with its password works for normal queries.

### Common Queries
```sql
-- List online players
SELECT name, level, race, class FROM characters.characters WHERE online = 1;

-- Give gold (copper: 10000 = 1g)
UPDATE characters.characters SET money = 100000 WHERE name = 'PlayerName';

-- Set GM level
UPDATE auth.account SET gmlevel = 3 WHERE id = 1;

-- Find NPC by name
SELECT entry, name, subname FROM world.creature_template WHERE name LIKE '%teleport%';

-- Find item by name
SELECT entry, name, description FROM world.item_template WHERE name LIKE '%sword%';

-- Check creature spawn
SELECT guid, map, position_x, position_y, position_z FROM world.creature WHERE id = 900000;

-- Delete creature spawn
DELETE FROM world.creature WHERE guid = 9000000;

-- Update npc_text greeting
UPDATE world.npc_text SET text0_0 = 'Your greeting here', text0_1 = 'Your greeting here' WHERE ID = 900000;
```

### WotLK Race/Class IDs
```
Races: 1=Human, 2=Orc, 3=Dwarf, 4=NightElf, 5=Undead, 6=Tauren,
       7=Gnome, 8=Troll, 10=BloodElf, 11=Draenei

Classes: 1=Warrior, 2=Paladin, 3=Hunter, 4=Rogue, 5=Priest,
         6=DeathKnight, 7=Shaman, 8=Mage, 9=Warlock, 11=Druid
```

### WotLK Map IDs
```
0   = Eastern Kingdoms
1   = Kalimdor
530 = Outland (TBC)
571 = Northrend (WotLK)
```

### WotLK Skill IDs
```
Professions: 164=Blacksmithing, 165=Leatherworking, 171=Alchemy,
             182=Herbalism, 186=Mining, 197=Tailoring, 202=Engineering,
             333=Enchanting, 393=Skinning, 755=Jewelcrafting, 773=Inscription

Secondary: 129=FirstAid, 185=Cooking, 356=Fishing, 762=Riding
```

---

## GM Commands

```bash
# Via FIFO (if worldserver reads from /tmp/ws_input):
echo "command here" > /tmp/ws_input

# Via RA port:
echo "command here" | nc -q1 127.0.0.1 3443
```

Common commands:
```
.server info                    — server status
.reload eluna                   — reload Lua scripts
.reload config                  — reload worldserver.conf
.character name PlayerName      — character info
.lookup quest <name>            — find quest ID
.lookup item <name>             — find item ID
.npc add <entry>                — spawn NPC
.npc delete                     — delete selected NPC
.npc info                       — info about selected NPC
.gm fly on                     — fly mode
.gm visible off                — invisible
.learn <spellId>                — learn spell
.additem <itemId> <count>       — add item
.teleport <name>                — teleport
.teleport <x> <y> <z> <map>    — teleport to coords
.gps                            — show current position
```

---

## C++ Command Registration (for .help integration)

Eluna scripts cannot add commands to TrinityCore's `.help` output. To register a custom command that shows in `.help`, you need a C++ command script that returns `false` (so Eluna's `OnCommand` hook fires and handles the logic).

### Files to modify:

**1. Create `src/server/scripts/Custom/cs_yourcommand.cpp`:**
```cpp
#include "ScriptMgr.h"
#include "Chat.h"
#include "Player.h"

using namespace Trinity::ChatCommands;

class your_command_commandscript : public CommandScript
{
public:
    your_command_commandscript() : CommandScript("your_command_commandscript") { }

    ChatCommandTable GetCommands() const override
    {
        static ChatCommandTable commandTable =
        {
            { "yourcmd", HandleYourCmdCommand, rbac::RBAC_PERM_COMMAND_GM, Console::Yes },
        };
        return commandTable;
    }

    static bool HandleYourCmdCommand(ChatHandler* handler, char const* args)
    {
        return false;  // Let Eluna OnCommand hook take over
    }
};

void AddSC_your_command_commandscript()
{
    new your_command_commandscript();
}
```

**2. Register in `src/server/scripts/Custom/custom_script_loader.cpp`:**
```cpp
void AddSC_your_command_commandscript();

void AddCustomScripts()
{
    AddSC_your_command_commandscript();
}
```

**3. Rebuild:**
```bash
cd $SERVER_DIR/build
cmake $SERVER_DIR/source/tc
make worldserver -j1 2>&1 | tail -15
```

**Key Pitfalls:**
- Handler MUST return `false` so Eluna's `OnCommand` hook fires
- Eluna receives the full command string including args
- Custom RBAC permission IDs (9000+) may not load from DB — use `rbac::RBAC_PERM_COMMAND_GM`
- Must re-run `cmake <source_dir>` when adding new `.cpp` files
- Stop server before copying binary — "Text file busy" if running
- Use modern handler format `HandleCmd(ChatHandler* handler)` — the `char const* args` format is deprecated and produces warnings
- Binary output path is `build/bin/RelWithDebInfo/bin/worldserver` (NOT `build/src/server/worldserver`)
- Copy binary: `cp build/bin/RelWithDebInfo/bin/worldserver $SERVER_DIR/bin/worldserver`

**`.help` integration requires the `command` DB table** — C++ registers the command structure, but help text comes from `world.command`. See `references/command-table-help-text.md` for the full pattern including subcommand tables and the Eluna delegation pattern.

---

## Community SQL Pack Installation

When installing community SQL packs (Mega SQL Pack, forum releases, repacks), they are almost always written for an older TrinityCore schema. **Direct import will fail** on column name changes, removed columns, and table restructuring.

**Schema migration reference:** `references/trinitycore-schema-migration.md` — complete column rename mapping, removed columns, and conversion rules.

**Automated converter:** `scripts/convert-mega-sql.py` — character-by-character SQL parser that handles column renames, column removal with VALUES adjustment, context-sensitive renames, and INSERT IGNORE conversion.

### Pitfall: creature_template INSERT silently fails with INSERT IGNORE

If the creature_template column count doesn't match after conversion, `INSERT IGNORE` silently drops the row. The gossip_menu, smart_scripts, and conditions all import fine, but the NPC itself doesn't exist. **Always verify creature_template entries exist after import:**
```sql
SELECT entry, name FROM creature_template WHERE entry IN (190000, 190001, ...);
```

### Pitfall: `id` → `OptionID` global rename corrupts smart_scripts

The `gossip_menu_option` table has a column `id` that needs renaming to `OptionID`. But a global find-replace of `id` → `OptionID` corrupts `smart_scripts.id`, `entryorguid`, `modelid1`, etc. **Only rename inside gossip_menu_option INSERT column lists.**

### Pitfall: entry=0 crashes worldserver

Community SQL packs can produce `creature_template` rows with `entry=0` from parser bugs or variable resolution failures. The worldserver aborts on startup with "Creature (Entry: 0) has non-existing faction template (0). ABORTED." **Always check and delete entry=0 after import.**

### Pitfall: scriptname References Non-Existent C++ Scripts (Ghost Scriptnames)

Community SQL packs often set `scriptname` on `item_template` or `creature_template` to custom C++ values (e.g., `internalitemhanler`, `custom_teleporter`, `npc_botmaster`) that were compiled into the pack author's server but **don't exist in your binary**. The item/NPC loads in the DB but does absolutely nothing when used — no error, no feedback, just silence.

**Detection:** After import, check for scriptnames that don't match known TC built-ins:
```sql
-- Find items with custom scriptnames
SELECT entry, name, scriptname FROM item_template
WHERE scriptname != '' AND scriptname NOT LIKE 'item_%'
AND scriptname NOT IN ('spell_item_enchant', 'generic_item_script');

-- Find creatures with custom AI/scriptnames
SELECT entry, name, AIName, scriptname FROM creature_template
WHERE scriptname NOT IN ('', 'SmartAI', 'NullCreatureAI')
AND scriptname NOT LIKE 'boss_%' AND scriptname NOT LIKE 'npc_%';
```

**Fix options (pick one):**
1. **Eluna replacement** — Write a Lua script using `RegisterItemEvent` (for items) or `RegisterCreatureGossipEvent` (for NPCs) to replicate the intended behavior. This is usually the fastest path.
2. **SmartAI** — If the pack includes SmartAI scripts (smart_scripts table rows), set `AIName='SmartAI'` on the creature and clear the `scriptname`. The SmartAI actions handle gossip, teleport, despawn, etc.
3. **C++ compilation** — If you have the source, add the script file and rebuild. Most community packs don't include C++ source.

**Classic symptom:** Item has `scriptname='internalitemhanler'` (typo of "internalitemhandler"), `spellid_1=897` (nonexistent spell), and creature 128 with gossip menus but `unit_flags=2` (NOT_SELECTABLE). Nothing works because the script that was supposed to bridge item → gossip doesn't exist.

### Pitfall: unit_flags=2 (NOT_SELECTABLE) Blocks NPC Interaction

If `creature_template.unit_flags` includes bit 1 (`UNIT_FLAG_NOT_SELECTABLE`, value 2), players cannot click or interact with the NPC. The gossip wheel icon won't appear and `GossipHello` never fires.

**When this matters:** Community packs that pair an item with a creature (item summons creature, creature has the gossip menu) often set `unit_flags=2` because their C++ script bypasses the selection requirement. Without that C++ script, the NPC is invisible to interaction.

**Fix:** Remove the NOT_SELECTABLE flag:
```sql
UPDATE creature_template SET unit_flags = unit_flags & ~2 WHERE entry = 128;
-- Or set to 0 if no other flags are needed:
UPDATE creature_template SET unit_flags = 0 WHERE entry = 128;
```

### Item-Based Teleporter via Eluna (When C++ Handler Missing)

When a community pack's item teleporter relies on a missing C++ script, replace it with an Eluna Lua script that summons the gossip creature on item use. See `references/item-teleporter-eluna-pattern.md` for the full template.

**Pattern:**
```lua
-- Item use → summon creature with gossip → SmartAI handles teleports → creature despawns
RegisterItemEvent(ITEM_ENTRY, 1, function(event, player, item, target)
    local x, y, z, o = player:GetLocation()
    local creature = player:SpawnCreature(CREATURE_ID, x + 2, y, z, o, 3, DESPAWN_MS)
    if creature then
        creature:SetScale(0.25)  -- small, portable
        creature:SetFaction(player:GetFaction())
    end
    return false  -- don't consume item
end)
```

**Requirements:**
- Creature must have `gossip_menu_id` set and `npcflag` including 1 (GOSSIP)
- Creature must NOT have `unit_flags & 2` (NOT_SELECTABLE) — players need to click it
- SmartAI or Eluna creature gossip events handle the actual teleport logic
- `SpawnCreature` 3rd arg = `3` (TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT), despawn time in ms

### Pitfall: Creature spawn GUIDs may conflict

Community packs that specify explicit creature GUIDs (e.g., `15120745`) can conflict with your existing GUIDs. The auto-increment approach (omitting guid from INSERT) is safer. If the pack uses `REPLACE INTO creature (guid, id, ...)`, convert to `INSERT IGNORE INTO creature (id, ...)` and remove guid from column list and VALUES.

---

## Script Repository & Community Resources

**Full community scripts & mods database:** `references/community-scripts-and-mods.md` — 50+ scripts organized by category (NPCBots, PvP, loot, guilds, events, QoL, fun servers, GM admin addons) with source URLs and install instructions.

### Quick Picks — Most Popular

| Category | Script | Type | Source |
|----------|--------|------|--------|
| **Solo Play** | NPCBots (trickerer) | C++ patch | github.com/trickerer/Trinity-Bots |
| **Transmog** | Transmogrifier.lua | Eluna | ElunaLuaEngine/Scripts |
| **QoL Loot** | AOE Loot (mass loot) | Eluna | github.com/laasker/lua_aoe_loot |
| **PvP** | 1v1 Arena | Module | github.com/azerothcore/mod-1v1-arena |
| **PvP** | Cross-Faction BGs | Module | github.com/azerothcore/mod-cfbg |
| **Economy** | Black Market AH | Eluna+AIO | github.com/Youpeoples/Black-Market-Auction-House |
| **Guild** | Guild Warz (territory PvP) | Eluna | github.com/BlackWolfsDen |
| **Fun** | Classless System | Eluna | github.com/SmokeRover/DWrath-ELUNA-3.3.5a |
| **Progression** | Prestige System | Eluna | GitHub `eluna-lua-engine` topic |
| **Progression** | Hardcore/Ironman Mode | Eluna | GitHub `eluna-lua-engine` topic |
| **GM Admin** | GM Genie (chocochaos) | Client Addon | github.com/chocochaos/GMGenie |
| **GM Admin** | TrinityAdmin (uipoet) | Client Addon | github.com/uipoet/TrinityAdmin |
| **All-in-One** | Mega SQL Pack | SQL | github.com/timothystewart6/trinity-core-mega-sql-pack (22/37 import on new TC — see `references/community-sql-pack-schema-compat.md`) |
| **Base DBs** | Per-core world/auth DB sources (TDB 335.25xx monthly, AC auto-updates, CMaNGOS InstallFullDB.sh, TCPP+UDB-434, SkyFire repo DB) | SQL | `references/core-and-database-catalog.md` |

### NPCBots — In-Depth

See `references/community-scripts-and-mods.md` § "NPCBots" for full details:
- 10 standard classes + 9 WC3 hero classes (Blademaster, Dreadlord, etc.)
- Commands: `.npcbot spawn/lookup/remove/role/spec/order`
- Works in dungeons, raids, PvP
- Performance: ~30-50 MB per new grid, 5-9 bots per player comfortable
- Eluna compatible via pre-combined repos (merge conflicts possible if building separately)
- Companion mod: Autobalance_for_NPCBots scales dungeon difficulty

### Official Repos
| Repository | Description |
|---|---|
| [ElunaLuaEngine/Scripts](https://github.com/ElunaLuaEngine/Scripts) | **Official** example scripts (best quality, includes dynamic teleporter) |
| [ElunaLuaEngine/Eluna](https://github.com/ElunaLuaEngine/Eluna) | Engine source, docs/USAGE.md |
| [ElunaLuaEngine/ElunaTrinityWotlk](https://github.com/ElunaLuaEngine/ElunaTrinityWotlk) | Eluna merged with Trinity 3.3.5 |
| [azerothcore/mod-eluna](https://github.com/azerothcore/mod-eluna) | Eluna as first-class AzerothCore module (preferred AC install) |
| [mod-playerbots/mod-playerbots](https://github.com/mod-playerbots/mod-playerbots) | AzerothCore player-like bots — headline 2026 module |
| [trickerer/Trinity-Bots](https://github.com/trickerer/Trinity-Bots) | NPCBots TC/AC 3.3.5 (+ pre-merged `AzerothCore-wotlk-with-NPCBots`) |
| [vmangos/core](https://github.com/vmangos/core) | Progressive Vanilla core 1.2→1.12 (active) |

### Community Script Packs
| Repository | Description |
|---|---|
| [treetrees/Eluna-Trinity-Scripts-Pack](https://github.com/treetrees/Eluna-Trinity-Scripts-Pack) | Large community pack — teleporters, vendors, enchanter, class vendor, etc. |
| [Isidorsson/Eluna-scripts](https://github.com/Cloticc/Eluna-scripts) | Clean scripts for TrinityCore + AzerothCore |
| [SmokeRover/DWrath-ELUNA-3.3.5a](https://github.com/SmokeRover/DWrath-ELUNA-3.3.5a) | Classless experience, deathstone, beastmaster |
| [StygianTheBest/StygianCore](https://github.com/StygianTheBest/StygianCore) | AzerothCore repack with sample scripts |
| [CW3X/MC2](https://github.com/CW3X/MC2) | MC WotLK 3.3.5a with Lua script support |

### Script Hubs & Tutorials
| Site | Description |
|---|---|
| [rip-wow.com Eluna Scripts Hub](https://rip-wow.com/en/news/9/top-10-free-eluna-scripts-2026) | Free Eluna scripts for beginners (2026) |
| [mmopro.org Lua Scripts](https://www.mmopro.org/lua/) | MMOPro Lua scripts archive |
| [ac-web.org](https://www.ac-web.org/forums/archive/index.php/f-67.html) | AC-Web scripts & patches archive |
| [ownedcore.com](https://www.ownedcore.com/forums/world-of-warcraft/world-of-warcraft-emulator-servers/) | Emulator server releases & scripts |

### Official Documentation
- **Eluna API Docs**: https://elunaluaengine.github.io/
- **Rochet2's Eluna**: https://rochet2.github.io/Eluna.html
- **TrinityCore Wiki**: https://trinitycore.atlassian.net/
- **gossip_menu_option reference**: https://trinitycore.atlassian.net/wiki/spaces/tc/pages/2130188/gossip_menu_option

---

## Community SQL Pack Workflow (moved)

> Backup → per-file import → schema-fix (`references/tc-schema-conversion.md`) → check `creature_template WHERE entry=0` → fix `unit_class=0` → restart worldserver. Full workflow + SQL tooling index: `references/core-and-database-catalog.md`.

---

## Script Deployment Checklist

1. Write script to `$SERVER_DIR/lua_scripts/`
2. Use correct event IDs (from this skill, NOT ElunaDocs.txt)
3. UPPERCASE hex in color codes (6 chars, NOT 8)
4. No nested `|cff` tags
5. Forward slashes in texture paths (NOT backslashes)
6. `GossipSendMenu(npc_text, creature)` — creature object, NOT player
7. Don't return anything from gossip handlers (implicit nil = handled)
8. `return false` from event 18/42 to suppress original behavior
9. `return nil` from skill-change handlers (never return a number!)
10. For new NPCs: restart worldserver after DB insert (reload isn't enough)
11. gossip_menu.MenuID max is 65535 (smallint) — use a separate ID if NPC entry > 65535
12. gossip_menu row MUST exist in DB or gossip won't open (even if creature_template points to it)
13. npc_text must have non-empty text0_0/text0_1 for greeting to show
14. Don't call GossipComplete() after Teleport() — player object is invalidated
15. **Always start from PROJECT ROOT**: `cd $SERVER_DIR && ./bin/worldserver`
16. Verify cwd: `ls -la /proc/$(pgrep -x worldserver)/cwd` → must be project root
17. Hot-reload: `echo "reload eluna" > /tmp/ws_input` or type in console
18. For new items in DB: `reload item_template` BEFORE `reload eluna` — TC caches items at startup
19. Mail body line breaks: use `\n` (newline), NOT `||n` (renders as literal text in mail)
20. `MAIL_STATIONERY_DEFAULT` is NOT a Lua global — pass `nil` for default (41)
21. Check `logs/worldserver.log` for reload output, `Eluna.log` for Lua errors (NOT `bin/Server.log`)
22. New `item_template` rows require full server restart — `reload item_template` does NOT load them
23. Custom item display IDs must exist in client DBC — reuse IDs from existing items in your expansion
24. After changing item display IDs, clear client WDB cache (`itemcache.wdb`) — client caches items permanently
### 26. Logging: Check logs/worldserver.log, NOT bin/Server.log

The worldserver stdout/stderr goes to `logs/worldserver.log` (verify: `readlink /proc/$(pgrep -x worldserver)/fd/1`). The `bin/Server.log` is from OLDER runs and may be stale.

After `reload eluna` via FIFO:
- Load confirmation: `[Eluna]: Loaded and precompiled N scripts` → in `logs/worldserver.log`
- Script `print()` output → in `logs/worldserver.log`
- Lua runtime errors → in `Eluna.log` at project root

```bash
# After reload, check both:
tail -20 $SERVER_DIR/logs/worldserver.log | grep -i "eluna\\|lua\\|loaded\\|error"
tail -5 $SERVER_DIR/Eluna.log
```

### 27. Command Parsing Order — Check Specific Patterns First

When a dot command has subcommands (`.world show off`, `.world <msg>`, `.world`), the **more specific pattern must be checked before the catch-all**. Otherwise the catch-all regex matches first and treats the subcommand as a message.

```lua
-- BAD: .world show off matches (.+) and broadcasts "show off" as a world message
local singleMsg = command:match("^[Ww]orld%s+(.+)")
if singleMsg then broadcastToAll(player, singleMsg); return false end

-- GOOD: check specific subcommand first
local showArg = cmd:match("^world%s+show%s+(%S+)$")
if showArg then handleShow(showArg); return false end
local singleMsg = command:match("^[Ww]orld%s+(.+)")
if singleMsg then broadcastToAll(player, singleMsg); return false end
**Rule:** Specific → less specific → bare command. Always.

### 28. DBC Field Positions Do NOT Match C++ Struct Layout

The DBC binary field order is NOT the same as the C++ struct member order. This is a constant trap for anyone writing DBC parsers or patches.

**Pitfall examples (WotLK 3.3.5a Spell.dbc, 234 fields):**
- `AttributesEx4` is at field 8 in the DBC binary (NOT where the struct suggests)
- `EffectApplyAuraName1` is at field 95 in the DBC (NOT field 52)
- TC's `SpellEntryfmt` format string has 235 chars but the DBC has 234 — use `CustomSpellEntryfmt` (234) for custom forks

**Fix:** Always verify field positions by cross-referencing known spell values. Compare a mount spell with a damage spell side-by-side in the raw DBC.

### 29. Race and Class IDs Change by Expansion

Scripts referencing race or class IDs must check which expansion the server targets:

| Race ID | Race | Since | Notes |
|---------|------|-------|-------|
| 22 | Pandaren (Alliance) | MoP 5.0+ | Does not exist on WotLK |
| 24 | Pandaren (Horde) | MoP 5.0+ | Does not exist on WotLK |
| 27-34 | Allied Races | Legion 7.0+ | Not on WotLK/Cata/MoP |

| Class ID | Class | Since |
|----------|-------|-------|
| 6 | Death Knight | WotLK 3.0+ |
| 10 | Monk | MoP 5.0+ |
| 12 | Demon Hunter | Legion 7.0+ |
| 13 | Evoker | Dragonflight 10.0+ |

**Cross-expansion safe:** Races 1-8 in all expansions. Classes 1-5, 7-9, 11 (Druid) in all expansions.

### 30. Auth Verifier Changes by Expansion

The account verifier format in `auth.account` varies:

| Expansion | Hash | Verifier Column | Byte Order |
|-----------|------|-----------------|------------|
| Vanilla-MoP (1.12-5.4) | SHA-1 | BINARY(40) | Little-endian (TC default) |
| WoD-Legion 7.2 | SHA-1 | BINARY(40) | Little-endian |
| Legion 7.3+ | SHA-256 | BINARY(64) | Little-endian |

**Pitfall:** Python's `int.to_bytes(length, 'big')` produces big-endian by default, but TrinityCore's `BigNumber::ToByteArray()` defaults to little-endian. A Python verifier script that does not use `'little'` produces byte-reversed results.

### 31. realmlist Table Columns Differ by Version

The `realmlist` table column set changes between branches. Queries copied from a retail guide fail silently on 3.3.5a:

| Column | 3.3.5a | 4.x-5.x | TC Master (retail) |
|--------|--------|---------|-------------------|
| `Region` | Not present | Not present | Added |
| `Battlegroup` | Not present | Not present | Added |
| `address` | VARCHAR(32) | VARCHAR(255) | VARCHAR(255) |

**Fix:** Always `DESCRIBE realmlist;` before writing queries. Never use `SELECT *` across branches.

### 32. item_template vs item_sparse (Retail Schema Shift)

On retail/master TC branches, the traditional `item_template` table is replaced by a hotfixes-based system:

| Branch | Item Data Source |
|--------|-----------------|
| 3.3.5a-5.x | `item_template` in world DB |
| TC Master (retail) | `item_sparse` in hotfixes DB + `hotfix_data` |

**Pitfall:** Custom item creation on retail TC must go through the hotfixes system. The old `item_template` table may not exist or may be empty.

## Core & Database Script Catalog (Sep 2026)

Per-core stacks + full script/DB catalog: `references/core-and-database-catalog.md` (verified 2026-09-04):
- **TrinityCore** — master=Midnight 12.1.0.69497, cata_classic=4.4.2.60895, 3.3.5 active (Aug 2026); TDB 335.25xx monthly; MySQL 8.0 for master.
- **AzerothCore** — most active WotLK core; mod-playerbots headline 2026; mod-eluna first-class; world DB auto-updates at boot.
- **CMaNGOS** — classic/tbc/wotlk active (Sep 2026); realmd/mangos DB names; InstallFullDB.sh.
- **vMaNGOS** — progressive Vanilla 1.2→1.12, active.
- **TCPP 4.3.4** — only maintained Cata core; **no Eluna** (C++/SmartAI only); GRUNT auth; DB = repo base + UDB-434/mangosthree packs.
- **SkyFire 548** — maintenance mode; only MoP 5.4.8 option.
- Catalog: ready-to-run Eluna scripts (official+community), AC modules, C++ patches (NPCBots/SoloLFG/DK-skip), per-core base-DB sources, bundled tools (`convert-mega-sql.py`, `add_item_to_dbc.py`, `create_mpq.c`), version cheat sheet.

## Code Examples Reference Index

| Reference file | Contents |
|---|---|
| `references/flight-paths-and-riding.md` | Taxi masks, unlock-all-FPs trigger, riding spell IDs, free riding via `trainer_spell` (NOT `npc_trainer`) |
| `references/wow-item-icons-web-integration.md` | Wowhead tooltip API + zamimg CDN, SQLite icon cache, 3D model viewer |
| `references/sql-examples.md` | Template schemas, loot/vendor/spawn SQL, character/auth/RBAC queries |
| `references/eluna-advanced-scripts.md` | Multi-page teleporter, text-input gossip, buff/heal/trainer NPCs, announcers, DB-from-Lua, timers, runtime spawns, event ID table |
| `references/cpp-scripts.md` | CommandScript w/ RBAC, BossAI, all PlayerScript hooks, Spell/Aura/GO/Instance scripts, prepared statements |

---

## Example Script Set (from a live 3.3.5a realm)

| Script | Description | Events Used |
|--------|-------------|-------------|
| `npc-teleporter.lua` | NPC teleporter (v6) — 14 categories, 150+ destinations, inline texture icons, paginated menus (PAGE_SIZE=9), level gates with green/red coloring, faction filtering, combat check, npc_text greeting, no GossipComplete after Teleport, clean gossip design (no descriptions eating menu slots, I_DOT for all items) | Creature Gossip 1,2 |
| `world-chat.lua` | .world channel with faction colors, level, class icons. `.world show off/on` to opt out of receiving messages (default: on). | Player 3,4,18,42 |
| `skill_max_broadcast.lua` | Auto-max skills on level up, broadcast mastery | Player 3,13,43 |
| `welcome-mail.lua` | First-login welcome mail with guide book (900100) + 4x 36-slot bags (23162). Uses SendMail global + item_template/page_text chain. | Player 30 |
| `levelup-notify.lua` | Level-up announcements, milestone messages | Player 13 |
| `pocket-portal.lua` | Item-based teleporter (999999) → creature 128 gossip — full Eluna implementation with faction-filtered cities, duration control (30s–permanent), 70+ destinations across 9 categories, level gates, timer-based auto-despawn via creature:RegisterEvent | Item 1, Creature Gossip 1,2, Creature 4 |
