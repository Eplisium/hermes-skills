# Item-Based Teleporter via Eluna (Replacing Missing C++ Handlers)

## Problem

Community SQL packs (Mega SQL Pack, repacks) often define an item with a custom `scriptname` (e.g., `internalitemhanler`) that was supposed to be compiled into the server as a C++ `ItemScript`. Without that C++ code, the item does nothing when used.

The typical pack structure:
1. **item_template** — has `scriptname='internalitemhanler'`, `spellid_1=897` (nonexistent spell)
2. **creature_template** — entry 128, `gossip_menu_id=50000`, `unit_flags=2` (NOT_SELECTABLE), `AIName='SmartAI'`
3. **gossip_menu** + **gossip_menu_option** — menus 50000-50008 with teleport destinations
4. **smart_scripts** — event_type=62 (GOSSIP_SELECT), action_type=62 (SMART_ACTION_TELEPORT)
5. **conditions** — faction filtering (469=Alliance, 67=Horde) and level requirements

The C++ script was supposed to open gossip menu 50000 directly on the player when the item was used. Without it, none of the SmartAI/gossip/condition chain fires.

## Solution: Eluna Lua Script

Replace the missing C++ handler with an Eluna `RegisterItemEvent` that summons the gossip creature:

```lua
-- pocket-portal.lua
-- Item Entry: 999999 (Pocket Portal) → Creature: 128 (Pocket Teleporter)

local ITEM_ENTRY   = 999999
local CREATURE_ID  = 128
local DESPAWN_MS   = 15000  -- 15 seconds

local function OnItemUse(event, player, item, target)
    -- Don't spawn if one is already nearby
    local existing = player:GetNearestCreature(30, CREATURE_ID)
    if existing then
        player:SendBroadcastMessage("|cFFFFD700[Portal]|r A portal is already open nearby!")
        return false
    end

    local x, y, z, o = player:GetLocation()
    local creature = player:SpawnCreature(CREATURE_ID, x + 2, y, z, o, 3, DESPAWN_MS)
    if creature then
        creature:SetScale(0.25)
        creature:SetFaction(player:GetFaction())
        player:SendBroadcastMessage("|cFFFFD700[Portal]|r Portal opened! Click the Teleporter to travel.")
    end
    return false  -- don't consume item
end

RegisterItemEvent(ITEM_ENTRY, 1, OnItemUse)  -- 1 = ON_ITEM_USE
print("[PocketPortal] Loaded. Item: " .. ITEM_ENTRY .. " → Creature: " .. CREATURE_ID)
```

## Required DB Fixes

Before the Lua script works, the creature must be interactable:

```sql
-- Remove NOT_SELECTABLE flag, ensure npcflag includes GOSSIP (1)
UPDATE creature_template SET unit_flags = 0, npcflag = 3 WHERE entry = 128;
```

Verify the gossip chain exists:
```sql
-- gossip_menu entries
SELECT * FROM gossip_menu WHERE MenuID BETWEEN 50000 AND 50008;
-- gossip_menu_option entries
SELECT MenuID, OptionID, OptionText FROM gossip_menu_option WHERE MenuID BETWEEN 50000 AND 50008 LIMIT 20;
-- smart_scripts teleport actions
SELECT id, event_type, action_type, comment FROM smart_scripts WHERE entryorguid = 128 AND action_type = 62;
-- conditions (faction + level filters)
SELECT COUNT(*) FROM conditions WHERE SourceTypeOrReferenceId = 15 AND SourceGroup BETWEEN 50000 AND 50008;
```

## Key Details

- **SpawnCreature 3rd argument (spawnType):** `3` = `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` — despawns after timer OR when combat ends
- **SetFaction:** Match the player's faction so the creature is friendly to the summoner
- **SetScale(0.25):** Makes it a small "pocket-sized" NPC — the original pack used scale=0.25
- **Return false:** Don't consume the item (it's a permanent teleporter)
- **GetNearestCreature(30, entry):** Prevents spamming multiple creatures if the player clicks fast
- **SmartAI handles everything else:** The gossip select events (event_type=62) trigger teleport actions (action_type=62) with coordinates stored in action_param1-4 (map, x, y, z)
- **Conditions do faction filtering:** `ConditionTypeOrReference=6` (CONDITION_TEAM) with `ConditionValue1=469` (Alliance) or `67` (Horde)
- **Creature auto-despawn:** smart_scripts entry 140 (`event_type=25` = ON_RESET, `action_type=41` = SMART_ACTION_DESPAWN, timer 10000ms) handles cleanup

## Debugging

If the creature spawns but gossip doesn't open:
1. Check `npcflag` includes 1 (GOSSIP): `SELECT npcflag FROM creature_template WHERE entry=128;`
2. Check `gossip_menu_id` is non-zero: `SELECT gossip_menu_id FROM creature_template WHERE entry=128;`
3. Check the gossip_menu row exists: `SELECT * FROM gossip_menu WHERE MenuID=<gossip_menu_id>;`
4. Check npc_text has content: `SELECT ID, text0_0 FROM npc_text WHERE ID=<text_id>;`
5. Check Eluna.log for errors: `tail -5 $SERVER_DIR/Eluna.log`

If the creature doesn't spawn:
1. Check the item exists: `SELECT entry, name, scriptname FROM item_template WHERE entry=999999;`
2. Check `scriptname` is empty (remove the old broken C++ scriptname)
3. Check worldserver.log for Eluna load: `grep -i pocket $SERVER_DIR/logs/worldserver.log`
