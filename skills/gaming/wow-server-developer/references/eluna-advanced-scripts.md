# Eluna Lua — Advanced Script Examples

Comprehensive real-world Eluna scripts for TrinityCore 3.3.5a. Sources: ElunaLuaEngine/Scripts, treetrees/Eluna-Trinity-Scripts-Pack, Isidorsson/Eluna-scripts, SmokeRover/DWrath-ELUNA-3.3.5a.

---

## 1. ADVANCED GOSSIP NPC SCRIPTS

### Multi-Page Teleporter with Submenus

**IMPORTANT**: Always use coordinates from the `game_tele` database table (same data `.tel` uses) — see `references/game-tele-names.md` for the name mapping. The coordinates below are examples only; pull real values with:
```bash
mysql -u trinity -p'change_me' -h 127.0.0.1 world -N \
  -e "SELECT name, map, position_x, position_y, position_z, orientation FROM game_tele WHERE name='Stormwind';"
```

```lua
-- Dynamic teleporter with continent → zone → location navigation
-- Team filtering (Alliance/Horde/Both/GM), colored menu items, combat check
local NPC_ID = 900000

local T = {
    [1] = { "Cities", 2,  -- team: 0=alliance, 1=horde, 2=both
        {"Stormwind", 0, -8905, 560, 94, 0.62},
        {"Orgrimmar", 1, 1503, -4415.5, 22, 0},
        {"Ironforge", 0, -4795, -1117, 499, 0},
        {"Undercity", 0, 1831, 238.5, 61.6, 0},
        {"Darnassus", 1, 9947, 2482, 1316, 0},
        {"Thunder Bluff", 1, -1277, 125, 132, 0},
        {"Exodar", 530, -3965, -11675, -139, 0},
        {"Silvermoon", 530, 9338, -7277, 14, 0},
        {"Shattrath", 530, -1850, 5425, -12, 0},
        {"Dalaran", 571, 5826, 470, 659, 1.4, level=68},
    },
    [2] = { "Leveling Zones", 2,
        {"Elwynn Forest", 0, -8949, -132, 83, 0},
        {"Westfall", 0, -10684, 1033, 32, 0},
        {"Redridge", 0, -9465, -2274, 68, 0},
        {"Duskwood", 0, -10531, -1183, 36, 0},
        {"Stranglethorn", 0, -12418, 235, 31, 0},
        {"Howling Fjord", 571, 1903, -6182, 22, 0},
        {"Borean Tundra", 571, 2920, 4053, 2, 0},
        {"Grizzly Hills", 571, 3729, -4455, 268, 0},
        {"Icecrown", 571, 8458, 963, 547, 0},
    },
    [3] = { "Raids", 2,
        {"Icecrown Citadel", 571, 5797, 2072, 636, 0, level=80},
        {"Ulduar", 571, 9331, -1116, 42, 0, level=80},
        {"Naxxramas", 571, 3668, -1262, 243, 0, level=80},
        {"Onyxia's Lair", 1, -4708, -3727, 54, 0, level=80},
        {"Vault of Archavon", 571, 5481, 2840, 418, 0, level=80},
    },
    [4] = { "Dungeons", 2,
        {"The Nexus", 571, 3783, 6944, 105, 0, level=68},
        {"Utgarde Keep", 571, 1203, -4868, 42, 0, level=68},
        {"Ahn'kahet", 571, 3645, 2042, 2, 0, level=73},
        {"Drak'Tharon", 571, 4451, -2044, 162, 0, level=74},
        {"Halls of Stone", 571, 8921, -985, 1039, 0, level=75},
        {"Pit of Saron", 571, 6691, -175, 241, 0, level=78},
    },
}

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    for i, v in ipairs(T) do
        local team = v[2]
        if team == 2 or team == player:GetTeam() then
            local icon = 10  -- dot
            if i == 3 then icon = 9 end   -- raids = 2 swords
            if i == 4 then icon = 3 end   -- dungeons = book
            player:GossipMenuAddItem(icon, v[1], i, 0)
        end
    end
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    -- Back button
    if sender == 0 then OnHello(event, player, creature); return end

    -- Show submenu
    if intid == 0 then
        player:GossipClearMenu()
        local category = T[sender]
        for i = 3, #category do
            local loc = category[i]
            local levelReq = loc.level or 0
            local color = "FFFFFFFF"
            if player:GetLevel() < levelReq then
                color = "FFFF0000"  -- red if level too low
            end
            player:GossipMenuAddItem(0, "|cff" .. color .. loc[1] .. "|r", sender, i)
        end
        player:GossipMenuAddItem(0, "|cffFF8000[Back]|r", 0, 0)
        player:GossipSendMenu(1, creature)
        return
    end

    -- Teleport
    if player:IsInCombat() then
        player:SendNotification("You are in combat!")
        return
    end

    local loc = T[sender][intid]
    if loc.level and player:GetLevel() < loc.level then
        player:SendNotification("Level " .. loc.level .. " required!")
        return
    end

    local name, map, x, y, z, o = table.unpack(loc)
    player:SendBroadcastMessage("|cff00FF00Teleporting to " .. name .. "!|r")
    player:Teleport(map, x, y, z, o)
    -- Don't call GossipComplete after Teleport!
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

### Text Input Gossip with Gold Cost

```lua
-- Player enters a name in a text box, pays gold to teleport to them
local function OnHello(event, player, creature)
    player:GossipClearMenu()
    player:GossipMenuAddItem(0, "Teleport to player...", 1, 0, true, "Enter player name")
    player:GossipMenuAddItem(0, "Nevermind", 0, 0)
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    if sender == 1 and code then
        local target = GetPlayerByName(code)
        if not target then
            player:SendBroadcastMessage("|cffFF0000Player '" .. code .. "' not found!|r")
            player:GossipComplete()
            return
        end
        if target:GetGUIDLow() == player:GetGUIDLow() then
            player:SendBroadcastMessage("|cffFF0000You can't teleport to yourself!|r")
            player:GossipComplete()
            return
        end
        -- 50 gold cost
        if player:GetCoinage() < 500000 then
            player:SendBroadcastMessage("|cffFF0000You need 50 gold!|r")
            player:GossipComplete()
            return
        end
        player:ModifyMoney(-500000)
        player:Teleport(target:GetMapId(), target:GetX(), target:GetY(), target:GetZ(), target:GetO())
    end
end

RegisterCreatureGossipEvent(900001, 1, OnHello)
RegisterCreatureGossipEvent(900001, 2, OnSelect)
```

### Weather Control Gossip

```lua
local NPC_ID = 900002
local WEATHER = {
    {"Clear Skies", 0, 0},
    {"Rain", 1, 0.75},
    {"Snow", 2, 0.75},
    {"Storm", 3, 0.75},
}

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    for i, w in ipairs(WEATHER) do
        player:GossipMenuAddItem(0, w[1], 1, i)
    end
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    local w = WEATHER[intid]
    if w then
        player:SetWeather(player:GetZoneId(), w[2], w[3])
        player:SendBroadcastMessage("|cff00FF00Weather set to " .. w[1] .. "|r")
    end
    OnHello(event, player, creature)
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

### Multi-Vendor Gossip NPC

```lua
local NPC_ID = 900003

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    player:GossipMenuAddItem(1, "Reagents Vendor", 0, 1)
    player:GossipMenuAddItem(1, "Gem Vendor", 0, 2)
    player:GossipMenuAddItem(1, "Enchanting Vendor", 0, 3)
    player:GossipMenuAddItem(1, "Food & Drink", 0, 4)
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    player:SendListInventory(creature)
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

### Buff NPC with Categories

```lua
local NPC_ID = 900004

local BUFFS = {
    [1] = { -- "Stats"
        {"Kings (All Stats)", 48074},
        {"Mark of the Wild", 48469},
        {"Fortitude (Stamina)", 48102},
        {"Intellect", 48100},
        {"Spirit", 48073},
    },
    [2] = { -- "Combat"
        {"Arcane Brilliance", 42995},
        {"Battle Shout", 47436},
        {"Leader of the Pack", 48420},
        {"Trueshot Aura", 48992},
    },
    [3] = { -- "Utility"
        {"Blessing of Might", 48934},
        {"Blessing of Wisdom", 48938},
        {"Shadow Protection", 48170},
        {"Gift of the Wild", 48470},
    },
}

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    player:GossipMenuAddItem(0, "|cff00FF00Stats Buffs|r", 1, 0)
    player:GossipMenuAddItem(0, "|cffFF8000Combat Buffs|r", 2, 0)
    player:GossipMenuAddItem(0, "|cff0070DDUtility Buffs|r", 3, 0)
    player:GossipMenuAddItem(0, "|cffFF0000Remove All Buffs|r", 99, 0)
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    -- Remove all buffs
    if sender == 99 then
        player:RemoveAura(48074); player:RemoveAura(48469); player:RemoveAura(48102)
        player:RemoveAura(48100); player:RemoveAura(48073); player:RemoveAura(42995)
        player:SendBroadcastMessage("|cffFF0000All buffs removed!|r")
        OnHello(event, player, creature)
        return
    end

    -- Show category
    if intid == 0 then
        player:GossipClearMenu()
        for i, b in ipairs(BUFFS[sender]) do
            player:GossipMenuAddItem(0, b[1], sender, i)
        end
        player:GossipMenuAddItem(0, "|cffFF8000[Back]|r", 0, 0)
        player:GossipSendMenu(1, creature)
        return
    end

    -- Cast buff
    local buff = BUFFS[sender][intid]
    if buff then
        player:CastSpell(player, buff[2])
        player:SendBroadcastMessage("|cff00FF00Applied: " .. buff[1] .. "|r")
    end
    OnHello(event, player, creature)
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

### Heal NPC

```lua
local NPC_ID = 900005

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    player:GossipMenuAddItem(0, "|cff00FF00Full Heal|r", 0, 1)
    player:GossipMenuAddItem(0, "|cff00FF00Full Mana Restore|r", 0, 2)
    player:GossipMenuAddItem(0, "|cffFF8000Remove Debuffs|r", 0, 3)
    player:GossipMenuAddItem(0, "|cff0070DDResurrect (if dead)|r", 0, 4)
    player:GossipMenuAddItem(0, "|cff808080Repair All Gear|r", 0, 5)
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    if intid == 1 then
        player:SetHealth(player:GetMaxHealth())
        player:SendNotification("Health restored!")
    elseif intid == 2 then
        player:SetPower(player:GetMaxPower(0), 0)
        player:SendNotification("Mana restored!")
    elseif intid == 3 then
        for i = 0, 39 do
            local aura = player:GetAura(i)
            if aura and not aura:IsPositive() then
                aura:Remove()
            end
        end
        player:SendNotification("Debuffs removed!")
    elseif intid == 4 then
        if player:IsDead() then
            player:ResurrectPlayer(100)
            player:SendNotification("Resurrected!")
        end
    elseif intid == 5 then
        player:DurabilityRepairAll(0, false)
        player:SendNotification("All gear repaired!")
    end
    OnHello(event, player, creature)
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

### Profession Trainer NPC

```lua
local NPC_ID = 900006

local PROFESSIONS = {
    {"Blacksmithing", 164}, {"Alchemy", 171}, {"Mining", 186},
    {"Herbalism", 182}, {"Leatherworking", 165}, {"Tailoring", 197},
    {"Engineering", 202}, {"Enchanting", 333}, {"Skinning", 393},
    {"Jewelcrafting", 755}, {"Inscription", 773},
    {"Cooking", 185}, {"First Aid", 129}, {"Fishing", 356},
}

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    for i, p in ipairs(PROFESSIONS) do
        local known = ""
        if player:HasSkill(p[2]) then known = " |cff00FF00[Known]|r" end
        player:GossipMenuAddItem(3, p[1] .. known, 0, i)
    end
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    local prof = PROFESSIONS[intid]
    if prof then
        if player:HasSkill(prof[2]) then
            player:SendNotification("You already know " .. prof[1] .. "!")
        else
            player:SetSkill(prof[2], 0, 450, 450)
            player:SendBroadcastMessage("|cff00FF00Learned " .. prof[1] .. " (1-450)!|r")
        end
    end
    OnHello(event, player, creature)
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

### Class Mount Vendor

```lua
local NPC_ID = 900007

local MOUNTS = {
    [1] = {"Ground Mounts", {
        {"Swift Palomino", 23227}, {"Swift Frostsaber", 23221},
        {"Swift Blue Raptor", 23241}, {"Swift White Ram", 23240},
        {"Swift Red Wind Rider", 32246}, {"Swift Blue Gryphon", 32244},
    }},
    [2] = {"Flying Mounts", {
        {"Tawny Wind Rider", 32243}, {"Ebon Gryphon", 32235},
        {"Swift Red Gryphon", 32242}, {"Swift Green Wind Rider", 32296},
        {"Cenarion War Hippogryph", 43927}, {"Netherdrake", 32345},
    }},
    [3] = {"Epic Mounts", {
        {"Mimiron's Head", 63796}, {"Invincible", 72286},
        {"Ashes of Al'ar", 40192}, {"Swift Zulian Tiger", 24252},
        {"Rivendare's Deathcharger", 17481},
    }},
}

local function OnHello(event, player, creature)
    player:GossipClearMenu()
    for i, cat in ipairs(MOUNTS) do
        player:GossipMenuAddItem(9, cat[1], i, 0)
    end
    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    if intid == 0 then
        player:GossipClearMenu()
        for i, mount in ipairs(MOUNTS[sender][2]) do
            local known = ""
            if player:HasSpell(mount[2]) then known = " |cff00FF00[Known]|r" end
            player:GossipMenuAddItem(0, mount[1] .. known, sender, i)
        end
        player:GossipMenuAddItem(0, "|cffFF8000[Back]|r", 0, 0)
        player:GossipSendMenu(1, creature)
        return
    end

    local mount = MOUNTS[sender][2][intid]
    if mount then
        if player:HasSpell(mount[2]) then
            player:SendNotification("You already know " .. mount[1] .. "!")
        else
            player:LearnSpell(mount[2])
            player:SendBroadcastMessage("|cff00FF00Learned: " .. mount[1] .. "!|r")
        end
    end
    OnHello(event, player, creature)
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)
```

---

## 2. CREATURE EVENT SCRIPTS

### Boss with Phase Abilities

```lua
local CREATURE_ID = 900008
local SPELL_FIREBALL = 133
local SPELL_FROSTBOLT = 116
local SPELL_ENRAGE = 26662
local SPELL_AOE_FEAR = 1090

local function OnEnterCombat(event, creature, target)
    creature:SendUnitYell("You dare challenge me?!", 0)
    creature:RegisterEvent(function(eventId, delay, repeats, creature)
        creature:CastSpell(creature:GetVictim(), SPELL_FIREBALL, false)
    end, 3000, 0)  -- every 3 seconds, infinite

    creature:RegisterEvent(function(eventId, delay, repeats, creature)
        creature:CastSpell(creature:GetVictim(), SPELL_FROSTBOLT, false)
    end, 5000, 0)  -- every 5 seconds

    creature:RegisterEvent(function(eventId, delay, repeats, creature)
        if creature:GetHealthPct() < 30 then
            creature:CastSpell(creature, SPELL_ENRAGE, true)
            creature:SendUnitYell("I WILL NOT FALL!", 0)
        end
    end, 1000, 0)  -- check every second

    creature:RegisterEvent(function(eventId, delay, repeats, creature)
        creature:CastSpell(creature, SPELL_AOE_FEAR, true)
    end, 15000, 0)  -- every 15 seconds
end

local function OnLeaveCombat(event, creature)
    creature:RemoveEvents()
    creature:SendUnitYell("Cowards!", 0)
end

local function OnDied(event, creature, killer)
    creature:RemoveEvents()
    if killer then
        creature:SendUnitYell("Impossible... " .. killer:GetName() .. "... you win...", 0)
    end
end

RegisterCreatureEvent(CREATURE_ID, 1, OnEnterCombat)
RegisterCreatureEvent(CREATURE_ID, 2, OnLeaveCombat)
RegisterCreatureEvent(CREATURE_ID, 4, OnDied)
```

### Patrol NPC with Emotes

```lua
local CREATURE_ID = 900009

local function OnSpawn(event, creature)
    creature:RegisterEvent(function(eventId, delay, repeats, creature)
        local emotes = {1, 2, 3, 4, 5, 10, 11, 15, 20, 25}
        local emote = emotes[math.random(#emotes)]
        creature:PerformEmote(emote)
    end, 10000, 0)  -- random emote every 10 seconds
end

local function OnDeath(event, creature, killer)
    creature:RemoveEvents()
end

RegisterCreatureEvent(CREATURE_ID, 5, OnSpawn)  -- 5 = OnSpawn (verified from Hooks.h)
RegisterCreatureEvent(CREATURE_ID, 4, OnDeath)
```

### NPC Yelling on Range Detection

```lua
-- NPC detects players within 40 yards and yells
local CREATURE_ID = 900010
local ACTIVATION_RANGE = 40

local function OnMotion(event, creature, unit)
    if not unit or not unit:IsPlayer() then return end
    local dist = creature:GetDistance(unit)
    if dist <= ACTIVATION_RANGE then
        creature:SendUnitYell("Intruder detected! " .. unit:GetName() .. "!", 0)
        creature:CastSpell(unit, 32744, true)  -- visual effect
        creature:AttackStart(unit)
    end
end

RegisterCreatureEvent(CREATURE_ID, 27, OnMotion)  -- 27 = OnMoveInLOS (verified from Hooks.h)
```

---

## 3. PLAYER EVENT SCRIPTS

### Welcome Message with Stats

```lua
RegisterPlayerEvent(3, function(_, player)
    local name = player:GetName()
    local level = player:GetLevel()
    local class = player:GetClass()
    local playtime = player:GetTotalPlayedTime()

    -- Personal welcome
    player:SendBroadcastMessage("|cff69CCF0[Server]|r Welcome, |cffFFD100" .. name .. "|r!")
    player:SendBroadcastMessage("|cff69CCF0[Server]|r Level " .. level .. " " ..
        ({[1]="Warrior",[2]="Paladin",[3]="Hunter",[4]="Rogue",[5]="Priest",
          [6]="Death Knight",[7]="Shaman",[8]="Mage",[9]="Warlock",[11]="Druid"})[class])

    -- Server-wide announcement
    Global.SendWorldMessage("|cff69CCF0[Server]|r |cff00FF00" .. name ..
        "|r (Lv" .. level .. ") has come online!")

    -- First login reward
    if player:GetTotalPlayedTime() < 60 then  -- less than 1 minute played
        player:AddItem(6948, 1)  -- Hearthstone
        player:SendBroadcastMessage("|cff00FF00[Welcome Gift]|r You received a Hearthstone!")
    end
end)
```

### Kill Announcer with Streaks

```lua
local killStreaks = {}
local STREAK_MESSAGES = {
    [3] = "|cffFF8000%s is on a killing spree! (%d kills)|r",
    [5] = "|cffFF0000%s is UNSTOPPABLE! (%d kills)|r",
    [10] = "|cffA335EE%s is GODLIKE! (%d kills)|r",
    [15] = "|cffFFD100%s is LEGENDARY! (%d kills)|r",
}

RegisterPlayerEvent(6, function(_, killer, killed)
    local kGuid = killer:GetGUIDLow()
    killStreaks[kGuid] = (killStreaks[kGuid] or 0) + 1
    killStreaks[killed:GetGUIDLow()] = 0  -- reset victim's streak

    local streak = killStreaks[kGuid]
    for threshold, msg in pairs(STREAK_MESSAGES) do
        if streak == threshold then
            Global.SendWorldMessage(string.format(msg, killer:GetName(), streak))
        end
    end
end)

-- Reset streak on login
RegisterPlayerEvent(3, function(_, player)
    killStreaks[player:GetGUIDLow()] = 0
end)
```

### Chat Command System (#command style)

```lua
local PREFIX = "#"
local commands = {}

-- Register a command
local function RegisterCommand(name, handler, description)
    commands[name:lower()] = { handler = handler, description = description or "" }
end

-- Usage: RegisterCommand("buffme", function(player, args) ... end, "Buff yourself")
RegisterCommand("buffme", function(player, args)
    if player:GetGMRank() < 1 then
        player:SendNotification("GM only!")
        return
    end
    player:CastSpell(player, 48074)  -- Kings
    player:CastSpell(player, 48102)  -- Fortitude
    player:SendNotification("Buffed!")
end, "Apply GM buffs")

RegisterCommand("heal", function(player, args)
    player:SetHealth(player:GetMaxHealth())
    player:SetPower(player:GetMaxPower(0), 0)
    player:SendNotification("Healed!")
end, "Full heal")

RegisterCommand("repair", function(player, args)
    player:DurabilityRepairAll(0, false)
    player:SendNotification("Repaired!")
end, "Repair all gear")

RegisterCommand("help", function(player, args)
    player:SendBroadcastMessage("|cff69CCF0=== Commands ===|r")
    for name, cmd in pairs(commands) do
        player:SendBroadcastMessage("|cffFFD100" .. PREFIX .. name .. "|r - " .. cmd.description)
    end
end, "Show this help")

-- Main chat handler
RegisterPlayerEvent(18, function(_, player, msg, chatType, lang)
    if not player or chatType ~= 1 then return end  -- only SAY

    local cmdName, args = msg:match("^" .. PREFIX .. "(%S+)%s*(.*)")
    if not cmdName then return end

    cmdName = cmdName:lower()
    local cmd = commands[cmdName]
    if cmd then
        cmd.handler(player, args)
        return false  -- suppress the /say
    end
end)
```

### Zone Change Effects

```lua
-- Apply zone-specific auras
local ZONE_AURAS = {
    [1519] = {48102, 48074},      -- Stormwind: Fortitude + Kings
    [1637] = {48102, 48074},      -- Orgrimmar
    [3430] = {32223},             -- Eversong Woods: Crusader Aura
    [4395] = {48102},             -- Dalaran
}

RegisterPlayerEvent(27, function(_, player, newZone, newArea)
    if not player or player:IsGM() then return end

    local auras = ZONE_AURAS[newZone]
    if auras then
        for _, spellId in ipairs(auras) do
            player:CastSpell(player, spellId, true)
        end
        player:SendBroadcastMessage("|cff69CCF0[Zone]|r Zone buff applied!")
    end
end)
```

---

## 4. ITEM EVENT SCRIPTS

### Item with Cooldown and Effect

```lua
local ITEM_ID = 6948  -- Hearthstone (example: custom effect)

local function OnUse(event, player, item, target)
    -- Check cooldown (5 minutes)
    if player:HasAura(99000) then  -- Custom cooldown aura
        player:SendNotification("Item is on cooldown!")
        return false
    end

    -- Apply effect
    player:CastSpell(player, 8690, true)  -- Hearthstone cast
    player:CastSpell(player, 99000, true) -- Apply cooldown aura
    return false  -- allow normal item use too
end

RegisterItemEvent(ITEM_ID, 2, OnUse)  -- 2 = ON_ITEM_USE
```

### Equip Trigger

```lua
local EQUIP_SPELLS = {
    [ITEM_SWORD] = 12345,
    [ITEM_SHIELD] = 12346,
}

RegisterPlayerEvent(29, function(_, player, item, bag, slot)
    local entry = item:GetEntry()
    local spellId = EQUIP_SPELLS[entry]
    if spellId then
        player:CastSpell(player, spellId, true)
        player:SendBroadcastMessage("|cff00FF00Set bonus activated!|r")
    end
end)
```

---

## 5. DATABASE QUERIES FROM LUA

### Read from Database

```lua
-- Query world database
local result = WorldDBQuery("SELECT entry, name FROM creature_template WHERE entry = 900000")
if result then
    local fields = result:GetRow()
    local entry = fields.entry
    local name = fields.name
    print("NPC: " .. name .. " (entry: " .. entry .. ")")
end

-- Query character database
local result = CharDBQuery("SELECT name, level FROM characters WHERE online = 1")
if result then
    repeat
        local row = result:GetRow()
        print(row.name .. " - Level " .. row.level)
    until not result:NextRow()
end

-- Query auth database
local result = CharDBQuery("SELECT id, username FROM account WHERE id = 1")
```

### Write to Database

```lua
-- Insert data
CharDBExecute("INSERT INTO custom_rewards (guid, reward_id, timestamp) VALUES ({0}, {1}, {2})",
    player:GetGUIDLow(), 100, os.time())

-- Update data
CharDBExecute("UPDATE characters SET money = money + {0} WHERE guid = {1}",
    100000, player:GetGUIDLow())

-- Delete data
CharDBExecute("DELETE FROM custom_rewards WHERE guid = {0}", player:GetGUIDLow())
```

### Async Database Query

```lua
-- Non-blocking query (for large results)
CharDBQueryAsync("SELECT guid, name FROM characters WHERE online = 1",
    function(result, affectedRows)
        if result then
            repeat
                local row = result:GetRow()
                print("Online: " .. row.name)
            until not result:NextRow()
        end
    end)
```

### Persistent Player Data

```lua
-- player:Data() provides per-player key-value storage
-- Survives across sessions

RegisterPlayerEvent(3, function(_, player)
    local guid = player:GetGUIDLow()
    local loginCount = player:Data():Get("login_count") or 0
    loginCount = loginCount + 1
    player:Data():Set("login_count", loginCount)
    player:SendBroadcastMessage("Login #" .. loginCount)
end)
```

---

## 6. TIMERS & SCHEDULED TASKS

### CreateLuaEvent (Global Timer)

```lua
-- Run every 30 seconds (30000ms)
CreateLuaEvent(function()
    local players = GetPlayersInWorld()
    if players then
        for _, p in ipairs(players) do
            p:SendBroadcastMessage("|cff69CCF0[Auto-save]|r Saving...")
        end
    end
    WorldDBExecute("INSERT INTO server_stats (timestamp, online) VALUES ({0}, {1})",
        os.time(), #GetPlayersInWorld())
end, 30000, 0)  -- 0 = repeat forever, N = repeat N times

-- One-shot timer (fire once after 10 seconds)
CreateLuaEvent(function()
    print("One-shot timer fired!")
end, 10000, 1)  -- 1 = fire once

-- Cancel a timer
local timerId = CreateLuaEvent(callback, 5000, 0)
-- later:
RemoveEventById(timerId)
```

### Creature RegisterEvent (Combat Timer)

**CRITICAL**: The callback receives `(eventId, delay, repeats, worldobject)` — NOT `(creature, count)`. The creature is the **4th** argument!

```lua
local function OnEnterCombat(event, creature, target)
    -- Periodic spell every 5 seconds
    creature:RegisterEvent(function(eventId, delay, repeats, creature)
        if creature:GetVictim() then
            creature:CastSpell(creature:GetVictim(), 133, false)  -- Fireball
        end
    end, 5000, 0)  -- 0 = repeat forever

    -- One-time ability after 10 seconds
    creature:RegisterEvent(function(eventId, delay, repeats, creature)
        creature:SendUnitYell("Special attack!", 0)
        creature:CastSpell(creature, 26662, true)  -- Enrage
    end, 10000, 1)  -- 1 = once
end

local function OnLeaveCombat(event, creature)
    creature:RemoveEvents()  -- Cancel ALL timers
end
```

**Timer pitfall**: For `creature:RegisterEvent()` used **outside** combat (e.g., duration timers on summoned creatures), the timer only ticks while the creature is in sight of someone. If no player is nearby, the timer pauses.

---

## 7. PerformIngameSpawn (Runtime Spawning)

```lua
-- Spawn a creature that despawns after 60 seconds
PerformIngameSpawn(1,  -- type: 1=creature, 2=gameobject
    900000,            -- entry
    player:GetMapId(), -- map
    0,                 -- instance ID
    player:GetX(), player:GetY(), player:GetZ(), player:GetO(),
    false,             -- save to DB
    1000,              -- despawn time (ms) — 0 = permanent
    1                  -- count
)

-- Spawn a gameobject
PerformIngameSpawn(2,  -- type: 2=gameobject
    181956,            -- entry
    player:GetMapId(),
    0,
    player:GetX(), player:GetY(), player:GetZ(), player:GetO(),
    false,
    30000,             -- despawn in 30 seconds
    1
)

-- Spawn with specific faction (for hostile NPCs)
local creature = PerformIngameSpawn(1, 900000, player:GetMapId(), 0,
    player:GetX(), player:GetY(), player:GetZ(), player:GetO(),
    false, 60000, 1)
if creature then
    creature:SetFaction(14)  -- Hostile
    creature:AttackStart(player)
end
```

---

## 8. CROSS-SCRIPT COMMUNICATION

### Global Tables

```lua
-- script_a.lua
GlobalSettings = GlobalSettings or {}
GlobalSettings.maxLevel = 80
GlobalSettings.welcomeMsg = "Welcome!"

-- script_b.lua
-- Access from any script
if GlobalSettings then
    print("Max level: " .. GlobalSettings.maxLevel)
end
```

### Player Data Store

```lua
-- Script A: Store data
player:Data():Set("custom_score", 100)
player:Data():Set("custom_title", "Champion")

-- Script B: Read data
local score = player:Data():Get("custom_score") or 0
local title = player:Data():Get("custom_title") or "Adventurer"
```

### Event-Based Communication

```lua
-- Script A: Register custom event
CustomEventId = 1000  -- Pick a unique ID

RegisterPlayerEvent(CustomEventId, function(_, player, ...)
    local data = ...
    -- Handle the event
end)

-- Script B: Fire the event
player:RegisterEvent(function(player, ...)
    -- This fires after the current frame
end, 0, 1)
```

---

## 9. COMPLETE NPC TEMPLATE (All Features)

```lua
local NPC_ID = 900099

-- ==================
-- GOSSIP MENU
-- ==================
local function OnHello(event, player, creature)
    player:GossipClearMenu()

    -- Basic options
    player:GossipMenuAddItem(0, "|cff00FF00Teleport|r", 1, 0)
    player:GossipMenuAddItem(1, "|cff0070DDBuff Me|r", 2, 0)
    player:GossipMenuAddItem(4, "|cffFF8000Professions|r", 3, 0)
    player:GossipMenuAddItem(9, "|cffA335EEMounts|r", 4, 0)

    -- With text input
    player:GossipMenuAddItem(0, "|cffFFFFFFFind Player|r", 10, 0, true, "Enter name")

    -- With confirmation popup
    player:GossipMenuAddItem(0, "|cffFF0000Reset Talents|r", 20, 0, false,
        "Are you sure? This costs 10 gold!", 100000)  -- 10g

    -- With money requirement
    player:GossipMenuAddItem(0, "Teleport to Dalaran (50g)", 11, 0, false, "", 500000)

    -- GM-only option
    if player:GetGMRank() >= 2 then
        player:GossipMenuAddItem(0, "|cffFFD100[GM] Server Info|r", 99, 0)
    end

    player:GossipSendMenu(1, creature)
end

local function OnSelect(event, player, creature, sender, intid, code)
    -- Back button
    if sender == 0 then OnHello(event, player, creature); return end

    -- Teleport submenu
    if sender == 1 then
        player:GossipClearMenu()
        player:GossipMenuAddItem(0, "Stormwind", 101, 0)
        player:GossipMenuAddItem(0, "Orgrimmar", 102, 0)
        player:GossipMenuAddItem(0, "Dalaran", 103, 0)
        player:GossipMenuAddItem(0, "|cffFF8000[Back]|r", 0, 0)
        player:GossipSendMenu(1, creature)
        return
    end

    -- Handle teleport destinations
    local destinations = {
        [101] = {"Stormwind", 0, -8905, 560, 94, 0.62},
        [102] = {"Orgrimmar", 1, 1503, -4415.5, 22, 0},
        [103] = {"Dalaran", 571, 5826, 470, 659, 1.4},
    }
    if destinations[sender] then
        if player:IsInCombat() then
            player:SendNotification("In combat!")
            return
        end
        local dest = destinations[sender]
        player:SendBroadcastMessage("|cff00FF00Teleporting to " .. dest[1] .. "!|r")
        player:Teleport(dest[2], dest[3], dest[4], dest[5], dest[6])
        return
    end

    -- Buffs
    if sender == 2 then
        player:CastSpell(player, 48074); player:CastSpell(player, 48102)
        player:CastSpell(player, 48100); player:CastSpell(player, 48073)
        player:SendNotification("Buffed!")
        OnHello(event, player, creature)
        return
    end

    -- Text input: find player
    if sender == 10 and code then
        local target = GetPlayerByName(code)
        if target then
            player:Teleport(target:GetMapId(), target:GetX(), target:GetY(),
                target:GetZ(), target:GetO())
        else
            player:SendNotification("Player not found!")
        end
        return
    end

    -- Talent reset (with money check)
    if sender == 20 then
        if player:GetCoinage() < 100000 then
            player:SendNotification("Need 10 gold!")
            return
        end
        player:ModifyMoney(-100000)
        player:ResetTalents()
        player:SendBroadcastMessage("|cff00FF00Talents reset!|r")
        OnHello(event, player, creature)
        return
    end

    -- GM info
    if sender == 99 then
        local players = GetPlayersInWorld()
        player:SendBroadcastMessage("|cffFFD100Online: " .. #players .. "|r")
        player:SendBroadcastMessage("|cffFFD100Uptime: " .. GetUptime() .. "s|r")
        player:SendBroadcastMessage("|cffFFD100OS: " .. GetOsTime() .. "|r")
        OnHello(event, player, creature)
        return
    end
end

RegisterCreatureGossipEvent(NPC_ID, 1, OnHello)
RegisterCreatureGossipEvent(NPC_ID, 2, OnSelect)

print("[NPC Template] Loaded for entry " .. NPC_ID)
```

---

## EVENT ID QUICK REFERENCE

### RegisterCreatureEvent (VERIFIED from hooks/Hooks.h)

| ID | Event | Handler Args |
|----|-------|-------------|
| 1 | OnEnterCombat | (event, creature, target) |
| 2 | OnLeaveCombat | (event, creature) |
| 3 | OnTargetDied | (event, creature, victim) |
| 4 | OnDied | (event, creature, killer) |
| 5 | OnSpawn | (event, creature) |
| 6 | OnReachWaypoint | (event, creature, waypointId) |
| 7 | OnAIUpdate | (event, creature, diff) |
| 8 | OnReceiveEmote | (event, creature, player, emoteId) |
| 9 | OnDamageTaken | (event, creature, attacker, damage) |
| 10 | OnPreCombat | (event, creature, target) |
| 12 | OnOwnerAttacked | (event, creature, attacker) |
| 14 | OnHitBySpell | (event, creature, caster, spellId) |
| 15 | OnSpellHitTarget | (event, creature, target, spellId) |
| 19 | OnJustSummonedCreature | (event, creature, summon) |
| 20 | OnSummonedCreatureDespawn | (event, creature, summon) |
| 22 | OnSummoned | (event, creature, summoner) |
| 23 | OnReset | (event, creature) |
| 24 | OnReachHome | (event, creature) |
| 26 | OnCorpseRemoved | (event, creature, respawnDelay) |
| 27 | OnMoveInLOS | (event, creature, unit) |
| 30 | OnDummyEffect | (event, caster, spellId, effIndex, creature) |
| 31 | OnQuestAccept | (event, player, creature, quest) |
| 34 | OnQuestReward | (event, player, creature, quest, opt) |
| 35 | OnDialogStatus | (event, player, creature) |

**⚠️ There is NO ON_DESPAWN creature event in Eluna!** Event 35 is `ON_DIALOG_STATUS`, not despawn. For cleanup on creature removal, use `creature:RegisterEvent()` timers that call `DespawnOrUnsummon()` and handle cleanup in the timer callback, or use event 4 (OnDied) for death cleanup.

### RegisterCreatureGossipEvent
| ID | Event | Handler Args |
|----|-------|-------------|
| 1 | OnGossipHello | (event, player, creature) |
| 2 | OnGossipSelect | (event, player, creature, sender, intid, code) |

### RegisterPlayerEvent
| ID | Event | Handler Args |
|----|-------|-------------|
| 1 | OnCharacterCreate | (event, player) |
| 2 | OnCharacterDelete | (event, player) |
| 3 | OnLogin | (event, player) |
| 4 | OnLogout | (event, player) |
| 5 | OnSpellCast | (event, player, spell, skipCheck) |
| 6 | OnKillPlayer | (event, killer, killed) |
| 7 | OnKillCreature | (event, player, creature) |
| 12 | OnGiveXP | (event, player, amount, victim) |
| 13 | OnLevelChange | (event, player, oldLevel) |
| 14 | OnMoneyChange | (event, player, amount) |
| 18 | OnChat | (event, player, msg, type, lang) |
| 25 | OnSave | (event, player) |
| 27 | OnUpdateZone | (event, player, newZone, newArea) |
| 28 | OnMapChange | (event, player, mapId) |
| 29 | OnEquip | (event, player, item, bag, slot) |
| 30 | OnFirstLogin | (event, player) |
| 42 | OnCommand | (event, player, command) |
| 43 | OnSkillChange | (event, player, skillId, skillValue) — DO NOT return a number! |
| 45 | OnAchievementComplete | (event, player, achievementId) |
