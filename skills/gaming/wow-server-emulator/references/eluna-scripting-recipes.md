# Eluna Scripting Recipes (TrinityCore 3.3.5a + Eluna)

Patterns, gotchas, and copy-pasteable code for the Eluna Lua engine shipped
with TrinityCore/AzerothCore/MaNGOS. Companion to the
`wow-server-emulator` umbrella skill (see pitfall #39 and #40 in `SKILL.md`).

Tested on the ValkyrieWoW 3.3.5a TC + Eluna instance
(`/home/rue/wow-servers/valkyriewow/`). The same patterns work on any
core that has Eluna linked in.

---

## 1. File layout & hot-reload

```
# Where the script goes
<worldserver CWD>/lua_scripts/<your_script>.lua

# How Eluna finds it (worldserver.conf)
Eluna.Enabled         = true
Eluna.ScriptPath      = "lua_scripts"          # relative to worldserver CWD
Eluna.ScriptReloader  = false                  # ← file changes do NOT auto-load
Eluna.ReloadCommand   = true                   # ← allows .reload eluna
```

**Default path = `<SERVER_ROOT>/lua_scripts/`** when the launch script does
`cd $SERVER_ROOT && nohup ./bin/worldserver ...` (the common pattern).
**Not** `<SERVER_ROOT>/bin/lua_scripts/` — that dir exists from the build
but Eluna doesn't read it. See pitfall #40.

**Hot-reload (no restart):**

```bash
# Direct: write the reload command to the worldserver FIFO
echo '.reload eluna' > /tmp/ws_input
```

Or in the worldserver console: `.reload eluna`. Eluna recompiles all
`.lua` files in the script path. Verify the load with:

```bash
tail -50 logs/worldserver.log | grep -E 'Loaded and precompiled|searching'
# Expected:
# [Eluna]: Searching for scripts in `lua_scripts`
# [Eluna]: Loaded and precompiled 1 scripts in N ms
```

**Cold restart (when hot-reload isn't enough):**

```bash
bash ~/.hermes/skills/gaming/valkyrie-wotlk-server/scripts/start-server.sh
# or whatever start script your realm uses
```

---

## 2. Player event IDs (WotLK 3.3.5a)

`RegisterPlayerEvent(<id>, handler)` takes an integer. These are the IDs
from `Eluna/hooks/Hooks.h` `PLAYER_EVENTS_LIST` macro. **None of the
`PLAYER_EVENT_ON_*` names are exposed as Lua globals — you must use the
integer.**

| ID | Name | Handler signature |
|----|------|-------------------|
| 1  | `ON_CHARACTER_CREATE`       | `(event, player)` |
| 2  | `ON_CHARACTER_DELETE`       | `(event, player)` |
| 3  | `ON_LOGIN`                  | `(event, player)` |
| 4  | `ON_LOGOUT`                 | `(event, player)` |
| 5  | `ON_SPELL_CAST`             | `(event, player, spell, skipCheck)` |
| 6  | `ON_KILL_PLAYER`            | `(event, killer, killed)` |
| 7  | `ON_KILL_CREATURE`          | `(event, killer, killed)` |
| 8  | `ON_KILLED_BY_CREATURE`     | `(event, killer, killed)` |
| 9  | `ON_DUEL_REQUEST`           | `(event, target, challenger)` |
| 10 | `ON_DUEL_START`             | `(event, player1, player2)` |
| 11 | `ON_DUEL_END`               | `(event, winner, loser, type)` |
| 12 | `ON_GIVE_XP`                | `(event, player, amount, victim)` — **mutable**: return value = new XP |
| 13 | `ON_LEVEL_CHANGE`           | `(event, player, oldLevel)` — new level is `oldLevel+1` |
| 14 | `ON_MONEY_CHANGE`           | `(event, player, amount)` — **mutable** |
| 15 | `ON_REPUTATION_CHANGE`      | `(event, player, factionId, standing, delta)` |
| 16 | `ON_TALENTS_CHANGE`         | `(event, player, points)` |
| 17 | `ON_TALENTS_RESET`          | `(event, player, noCost)` |
| 18 | `ON_CHAT`                   | `(event, player, msg, type, lang)` |
| 19 | `ON_WHISPER`                | `(event, player, msg, type, lang, receiver)` |
| 20 | `ON_GROUP_CHAT`             | `(event, player, msg, type, lang, group)` |
| 21 | `ON_GUILD_CHAT`             | `(event, player, msg, type, lang, guild)` |
| 22 | `ON_CHANNEL_CHAT`           | `(event, player, msg, type, lang, channel)` |
| 23 | `ON_EMOTE`                  | `(event, player, emote)` |
| 24 | `ON_TEXT_EMOTE`             | `(event, player, text, emote, guid)` |
| 25 | `ON_SAVE`                   | `(event, player)` |
| 26 | `ON_BIND_TO_INSTANCE`       | `(event, player, map, difficulty)` |
| 27 | `ON_UPDATE_ZONE`            | `(event, player, newZone, newArea)` |
| 28 | `ON_MAP_CHANGE`             | `(event, player, map)` |
| 29 | `ON_EQUIP`                  | `(event, player, item, bag, slot)` |
| 30 | `ON_FIRST_LOGIN`            | `(event, player)` |
| 31 | `ON_CAN_USE_ITEM`           | `(event, player, itemEntry)` |
| 32 | `ON_LOOT_ITEM`              | `(event, player, item, count)` |
| 33 | `ON_ENTER_COMBAT`           | `(event, player, enemy)` |
| 34 | `ON_LEAVE_COMBAT`           | `(event, player)` |
| 35 | `ON_REPOP`                  | `(event, player)` |
| 36 | `ON_RESURRECT`              | `(event, player)` |
| 37 | `ON_LOOT_MONEY`             | `(event, player, amount)` |
| 38 | `ON_QUEST_ABANDON`          | `(event, player, questId)` |
| 39 | `ON_LEARN_TALENTS`          | `(event, player, talentId, talentRank, spellId)` |
| 40 | `ON_ENVIRONMENTAL_DEATH`    | `(event, player, damageType)` |
| 41 | `ON_TRADE_ACCEPT`           | `(event, player, target)` |
| 42 | `ON_COMMAND`                | `(event, player, command)` |
| 43 | `ON_SKILL_CHANGE`           | `(event, player, skillId, skillValue)` — **mutable** |
| 44 | `ON_LEARN_SPELL`            | `(event, player, spellId)` |
| 45 | `ON_ACHIEVEMENT_COMPLETE`   | `(event, player, achievement)` |
| 46 | `ON_DISCOVER_AREA`          | `(event, player, area)` |
| 47 | `ON_UPDATE_AREA`            | `(event, player, area)` |
| 48 | `ON_TRADE_INIT`             | `(event, player, target)` |
| 49 | `ON_SEND_MAIL`              | `(event, player, mail, mailTemplateId, target)` |
| 54 | `ON_QUEST_STATUS_CHANGED`   | `(event, player, questId, status)` |

**Mutable hooks** (return value replaces the field): `ON_GIVE_XP` (12),
`ON_MONEY_CHANGE` (14), `ON_SKILL_CHANGE` (43), and a few others. **Always
return `nil`** from these unless you intend to override the change. C++
source: `hooks/PlayerHooks.cpp` `OnSkillChange`/`OnGiveXP` use
`int valueIndex = lua_gettop(L) - 1; ... ReplaceArgument(value, valueIndex);`.

---

## 3. API cheat sheet (the calls you'll actually use)

### Broadcasting & messaging

```lua
-- Server-wide broadcast (processed by client chat pipeline → color codes work)
Global.SendWorldMessage("|cffFFD100[Server]|r Hello, realm!")

-- Broadcast to one faction only (0 = Horde, 1 = Alliance)
Global.SendWorldMessage("|cffFF0000War!|r", 0)

-- To a specific player only (chat box, no center-screen popup)
player:SendBroadcastMessage("|cff69ccf0Personal note here.|r")

-- Center-screen alert (the big yellow text)
player:SendAreaTriggerMessage("|cffFFD100Quest completed!|r")

-- Whisper (player-to-player style; works even if target is offline-friendly)
player:SendWhisper("psst", targetPlayer)
```

### Players

```lua
local name = player:GetName()
local guid = player:GetGUIDLow()                  -- 32-bit low GUID (use as table key)
local level = player:GetLevel()
local faction = player:GetTeam()                  -- 0=horde, 1=alliance, -1=neutral
local class = player:GetClass()                   -- 1=warrior, 2=paladin, ...

-- Skills
local v = player:GetSkillValue(skillId)           -- current (incl. bonuses)
local m = player:GetMaxSkillValue(skillId)        -- cap for this character
local pm = player:GetPureMaxSkillValue(skillId)   -- cap without bonuses
local has = player:HasSkill(skillId)              -- bool

-- Learn / advance (GM-side)
player:LearnSkill(skillId, 1)                     -- 1-step learning recipe
player:AdvanceSkill(skillId, stepCount)           -- bump by N (maxes out automatically)

-- Quests / spells
player:AddQuest(questId)
player:CompleteQuest(questId)
player:LearnSpell(spellId)
```

### Locations

```lua
local mapId = player:GetMapId()
local x, y, z = player:GetX(), player:GetY(), player:GetZ()
local zone = player:GetZoneId()
local area = player:GetAreaId()
```

### World / GM

```lua
Global.SendWorldMessage(text)                     -- server-wide chat broadcast
Global.SendWorldMessage(text, team)               -- team-specific

local map = GetMapById(mapId)                     -- returns Map object (rare use)

-- Server commands (run from a script as if typed in the worldserver console)
-- Use sparingly — these are power-tool level.
```

### Iteration helpers

```lua
-- Iterate online players
local players = GetPlayersInWorld()               -- table
for _, p in ipairs(players) do
    p:SendBroadcastMessage("hi " .. p:GetName())
end

-- By name
local target = GetPlayerByName("SomeGuy")
if target then target:SendBroadcastMessage("yo") end
```

### Color codes (client-side, work in `SendWorldMessage`)

```lua
"|cffFFD100gold|r"       -- gold
"|cff69ccf0sky blue|r"   -- class-ish blue
"|cffFF66CCpink|r"       -- love
"|cffA335EEepic purple|r" -- epic item
"|cffFF0000horde red|r"  -- horde
"|cff0078FFalliance blue|r" -- alliance
"|r"                     -- reset
"|3"                     -- smiley heart (smilie code, renders as <3 in some clients)
"<3"                     -- literal text heart, always renders as text
```

---

## 4. Working example: skill-max broadcast

A complete, copy-pasteable script that fires a love-themed world broadcast
whenever a player maxes a profession or secondary skill. Drop it at
`<SERVER_ROOT>/lua_scripts/skill_max_broadcast.lua` and `.reload eluna`.

```lua
--[[
    skill_max_broadcast.lua
    Broadcasts a server-wide message when a player maxes a profession
    or secondary skill. Filters out weapon-skill ticks via a min-max
    threshold (375 catches all professions, skips weapons at 400 cap).
]]

local CONFIG = {
    enabled      = true,
    min_max_value = 375,            -- see SKILL_NAMES below
    MSG  = "|cff69ccf0[ValkyrieWoW]|r |cffFFD100%s|r has reached |cffFF66CCmax %d|r in |cffFFD100%s|r — please love! <3",
    SELF = "|cffFF66CCYou have mastered %s (%d) — the realm is proud of you, please love! <3",
}

-- WotLK 3.3.5a SkillLine.dbc IDs (primary profs cap at 450, secondaries 450,
-- riding 300, weapons 400). Unknown IDs fall back to "Skill #<id>".
local SKILL_NAMES = {
    [164] = "Blacksmithing",   [165] = "Leatherworking",
    [171] = "Alchemy",         [182] = "Herbalism",
    [186] = "Mining",          [197] = "Tailoring",
    [202] = "Engineering",     [333] = "Enchanting",
    [393] = "Skinning",        [755] = "Jewelcrafting",
    [773] = "Inscription",
    [129] = "First Aid",       [185] = "Cooking",   [356] = "Fishing",
    [762] = "Riding",
    [43]  = "Swords",          [44]  = "Axes",      [45]  = "Bows",
    [46]  = "Guns",            [47]  = "Maces",     [55]  = "Two-Handed Swords",
    [136] = "Staves",          [160] = "Two-Handed Maces",
    [162] = "Unarmed",         [172] = "Two-Handed Axes",
    [173] = "Daggers",         [176] = "Thrown",
    [226] = "Crossbows",       [229] = "Crossbows",
    [204] = "Defense",         [266] = "Defense",
    [436] = "Defense",         [453] = "Defense",
    [293] = "Plate Mail",      [413] = "Mail",
    [414] = "Leather Armor",   [415] = "Cloth Armor",
    [433] = "Shield",
}

local announced = {}  -- [guid][skillId] = true  (de-dupes per server lifetime)

local function skillName(id) return SKILL_NAMES[id] or ("Skill #" .. id) end

local function OnSkillChange(event, player, skillId, skillValue)
    if not CONFIG.enabled or not player or not player:IsInWorld() then return end

    local maxVal = player:GetMaxSkillValue(skillId)
    if not maxVal or maxVal < CONFIG.min_max_value then return end
    if skillValue < maxVal then return end                -- not capped yet

    local guid = player:GetGUIDLow()
    announced[guid] = announced[guid] or {}
    if announced[guid][skillId] then return end          -- already announced

    announced[guid][skillId] = true
    local name = player:GetName()

    Global.SendWorldMessage(CONFIG.MSG:format(name, maxVal, skillName(skillId)))
    if player:IsInWorld() then
        player:SendBroadcastMessage(CONFIG.SELF:format(skillName(skillId), maxVal))
    end
end

local function OnLogin(event, player)
    if player then announced[player:GetGUIDLow()] = nil end
end

-- Hardcoded event IDs from Eluna/hooks/Hooks.h PLAYER_EVENTS_LIST
RegisterPlayerEvent(43, OnSkillChange)   -- PLAYER_EVENT_ON_SKILL_CHANGE
RegisterPlayerEvent( 3, OnLogin)         -- PLAYER_EVENT_ON_LOGIN
```

A canonical copy lives at
`/home/rue/wow-servers/valkyriewow/lua_scripts/skill_max_broadcast.lua`
(production) and `templates/skill-max-broadcast.lua` (this skill's
copy-paste template).

---

## 5. Common gotchas

- **Don't return a number from `ON_SKILL_CHANGE` / `ON_GIVE_XP` / `ON_MONEY_CHANGE`** — the
  C++ side uses the return value to *replace* the field. Return `nil` (or
  nothing) and you're a passive observer. Return `5` and you've just
  set the player's skill/XP/money to 5. Source: see pitfall #39.
- **Event ID 14 is `ON_MONEY_CHANGE`, not skill change.** Skill change is 43.
- **`player:GetMaxSkillValue(skillId)` returns 0 for unknown skillIds** — guard
  against this or you'll get a `skillValue < maxVal` short-circuit that
  never fires.
- **Scripts reload globally** — `.reload eluna` recompiles every `.lua` in the
  script path. If you have a broken script anywhere in there, the entire
  reload fails. Move broken WIP to a `.lua.off` filename.
- **Script state persists across events but NOT across reloads** — `local` tables
  like `announced` survive between events (good) but get reset on `.reload eluna`
  (also good for testing, but means an already-announced skill will re-announce
  after every reload). The script above clears the player's cache on login
  to handle GM skill resets.
- **The `print()` output goes to `worldserver.log`** (or `Eluna.log` if
  configured), not stdout. Use it for debug; the user sees it in the server log.
- **Print at file-bottom confirms load** — add `print("[myscript] loaded")` at
  the end of every script. After `.reload eluna`, search the log for it to
  confirm compilation succeeded.

---

## 6. Eluna State Restrictions — `GetMapById` and World-State-Only Globals

Eluna registers global functions with state restrictions. Some functions are
`METHOD_REG_WORLD` (only available during script load time) while others are
`METHOD_REG_ALL` (available everywhere). The two states are:

| State | ID | When it runs | Available globals |
|-------|----|-------------|-------------------|
| **World** | 0 | Script load time, `.reload eluna` | Everything including `GetMapById` |
| **Player** | 1 | Gossip handlers, event callbacks, any player interaction | Most globals, but NOT `GetMapById` |

**The most commonly hit restriction is `GetMapById`.** It's needed for
teleporter ground-snap logic (`Map:GetHeight(x, y)`) which almost always
runs inside a gossip handler (Player state). The error:

```
attempt to call method 'GetMapById' that does not exist for state: 1
```

### The Fix: Cache at Load Time

When the script file is first loaded (or `.reload eluna` runs), execution
is in World state. Any `local` variable set at file scope persists for the
server's lifetime. Cache `Map` objects then, use them later:

```lua
-- At script top level (World state)
local mapCache = {}
local MAP_IDS = { [0]=true, [1]=true, [530]=true, [571]=true }
for mapId in pairs(MAP_IDS) do
    local m = GetMapById(mapId)
    if m then mapCache[mapId] = m end
end

-- Inside any handler (Player state)
local map = mapCache[destMap]
if map then
    local groundZ = map:GetHeight(destX, destY)
    if groundZ and groundZ > -10000 then
        local diff = math.abs(groundZ - destZ)
        if diff < 100 then destZ = groundZ + 2.0 end
    end
end
player:Teleport(destMap, destX, destY, destZ, destO)
```

### Rules

- **Only cache continent maps** (0, 1, 530, 571) — instance maps are
  created/destroyed per group; caching stale references is worse than no snap.
- **`Map:GetHeight(x, y)` works in Player state** — it's a method on the Map
  object, not a global function, so state restrictions don't apply.
- **Fall through gracefully** — if `mapCache[destMap]` is nil, just use stored Z.
- **This pattern generalizes** — any World-state-only global that returns a
  persistent object can be cached at load time for Player-state use.

---

## 7. Where to find the Eluna source (for new event IDs / API)

```bash
# The Eluna repo (LuaEngine dir is a git submodule in TC forks)
git clone --depth 1 https://github.com/ElunaLuaEngine/Eluna.git /tmp/eluna

# Player event IDs
grep -E 'PLAYER_EVENT_ON_[A-Z_]+' /tmp/eluna/hooks/Hooks.h

# Player method signatures
ls /tmp/eluna/methods/TrinityCore/PlayerMethods.h
head -200 /tmp/eluna/methods/TrinityCore/PlayerMethods.h

# Live API docs
# https://elunaluaengine.github.io/Player/index.html
# https://elunaluaengine.github.io/Global/SendWorldMessage.html
```

The Eluna docs site (elunaluaengine.github.io) has a search bar — type
the method name and you get the signature, parameter types, and a short
description. Faster than grepping the source.
