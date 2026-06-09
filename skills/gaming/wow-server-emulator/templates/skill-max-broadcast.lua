--[[
    skill-max-broadcast.lua  —  TEMPLATE

    Drop into:  <worldserver CWD>/lua_scripts/skill-max-broadcast.lua
    Activate:   `echo '.reload eluna' > /tmp/ws_input`  (or restart worldserver)

    Fires a server-wide broadcast whenever a player maxes a profession
    or secondary skill. Filters out weapon-skill ticks by setting
    `min_max_value = 375` (weapon skills cap at 400 but most players
    don't grind past their natural weapon level, and the filter is the
    easy knob if you want weapons in or out).

    See `references/eluna-scripting-recipes.md` for the full Eluna
    API cheat sheet, Player event ID table, and gotchas.
]]

----------------------------------------------------------------------
-- CONFIG — edit to taste
----------------------------------------------------------------------

local CONFIG = {
    enabled       = true,
    min_max_value = 375,   -- skip weapon skills (cap 400) and languages (cap 300)
                           -- 450 = catch only true professions/secondaries

    -- Server-wide broadcast. %s = player name, %d = skill cap, %s = skill name.
    -- |cffXXXXXX...|r is a WoW color code; |3 is a smiley-heart smilie.
    MSG  = "|cff69ccf0[ValkyrieWoW]|r |cffFFD100%s|r has reached |cffFF66CCmax %d|r in |cffFFD100%s|r — please love! <3",

    -- Personal note to the player whose skill just maxed.
    SELF = "|cffFF66CCYou have mastered %s (%d) — please love! <3",
}

----------------------------------------------------------------------
-- WotLK 3.3.5a SkillLine.dbc ID → name
-- Add your own server-specific skills here.
----------------------------------------------------------------------

local SKILL_NAMES = {
    -- Primary professions (cap 450)
    [164] = "Blacksmithing",   [165] = "Leatherworking",
    [171] = "Alchemy",         [182] = "Herbalism",
    [186] = "Mining",          [197] = "Tailoring",
    [202] = "Engineering",     [333] = "Enchanting",
    [393] = "Skinning",        [755] = "Jewelcrafting",
    [773] = "Inscription",

    -- Secondary skills (cap 450 in 3.3.5a)
    [129] = "First Aid",       [185] = "Cooking",    [356] = "Fishing",

    -- Riding (cap 300 for 310% flying speed in 3.3.5a)
    [762] = "Riding",

    -- Weapons (cap 400 — caught by min_max_value filter by default)
    [43] = "Swords",           [44] = "Axes",        [45] = "Bows",
    [46] = "Guns",             [47] = "Maces",       [55] = "Two-Handed Swords",
    [136] = "Staves",          [160] = "Two-Handed Maces",
    [162] = "Unarmed",         [172] = "Two-Handed Axes",
    [173] = "Daggers",         [176] = "Thrown",
    [226] = "Crossbows",       [229] = "Crossbows",

    -- Defense
    [204] = "Defense",  [266] = "Defense",  [436] = "Defense",  [453] = "Defense",

    -- Armor proficiencies
    [293] = "Plate Mail", [413] = "Mail", [414] = "Leather Armor",
    [415] = "Cloth Armor", [433] = "Shield",
}

----------------------------------------------------------------------
-- State + helpers
----------------------------------------------------------------------

local announced = {}   -- [guidLow][skillId] = true (de-dupes per server lifetime)

local function skillName(id) return SKILL_NAMES[id] or ("Skill #" .. tostring(id)) end

----------------------------------------------------------------------
-- Hooks
----------------------------------------------------------------------

-- PLAYER_EVENT_ON_SKILL_CHANGE (id 43) — DO NOT return a number; the
-- C++ side uses the return value as the new skillValue.  Always
-- return nil from this handler.
local function OnSkillChange(event, player, skillId, skillValue)
    if not CONFIG.enabled or not player or not player:IsInWorld() then return end

    local maxVal = player:GetMaxSkillValue(skillId)
    if not maxVal or maxVal < CONFIG.min_max_value then return end
    if skillValue < maxVal then return end

    local guid = player:GetGUIDLow()
    announced[guid] = announced[guid] or {}
    if announced[guid][skillId] then return end
    announced[guid][skillId] = true

    local name = player:GetName()
    local sName = skillName(skillId)

    Global.SendWorldMessage(CONFIG.MSG:format(name, maxVal, sName))
    if player:IsInWorld() then
        player:SendBroadcastMessage(CONFIG.SELF:format(sName, maxVal))
    end
end

-- PLAYER_EVENT_ON_LOGIN (id 3) — clear this character's announce cache
-- so a GM skill-reset re-broadcasts.
local function OnLogin(event, player)
    if player then announced[player:GetGUIDLow()] = nil end
end

----------------------------------------------------------------------
-- Register (hardcoded IDs from Eluna/hooks/Hooks.h PLAYER_EVENTS_LIST)
----------------------------------------------------------------------

RegisterPlayerEvent(43, OnSkillChange)   -- PLAYER_EVENT_ON_SKILL_CHANGE
RegisterPlayerEvent( 3, OnLogin)         -- PLAYER_EVENT_ON_LOGIN

print("[skill-max-broadcast] loaded — broadcast on skill max")
