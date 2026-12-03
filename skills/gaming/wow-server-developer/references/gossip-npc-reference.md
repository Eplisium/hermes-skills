# Gossip NPC Reference

## Gossip Menu Icon Constants

Icons for `player:GossipMenuAddItem(icon, text, sender, intid)`.

| ID | Constant Name | Icon | Use Case |
|----|---------------|------|----------|
| 0 | `GOSSIP_ICON_CHAT` | Chat bubble | Generic option, Back, Close |
| 1 | `GOSSIP_ICON_VENDOR` | Shopping bag | Shopping/trade |
| 2 | `GOSSIP_ICON_TRAINER` | Book+star | Training/learning |
| 3 | `GOSSIP_ICON_TAXI` | Flight path | Travel/teleporter destinations |
| 4 | `GOSSIP_ICON_INTERACT_1` | Gears | Primary interaction |
| 5 | `GOSSIP_ICON_INTERACT_2` | Gears | Secondary interaction |
| 6 | `GOSSIP_ICON_MONEY` | Gold coin | Gold/cost-related |
| 7 | `GOSSIP_ICON_TALK` | Speech bubble | Dialogue/lore |
| 8 | `GOSSIP_ICON_BATTLE` | Crossed swords | Combat/PvP/raids |
| 9 | `GOSSIP_ICON_DOT` | Question mark | Information/lore |
| 10 | `GOSSIP_ICON_DOT_2` | Dot | Simple bullet option |

⚠️ **Note:** Taxi is **3**, Trainer is **2** in ElunaTrinityCore. Some docs list them reversed — verify with actual icon rendering.

## Sender Parameter in GossipMenuAddItem

`player:GossipMenuAddItem(icon, text, sender, intid)`:
- `sender` — stored and returned verbatim in OnSelect. Either `0` or `NPC_ENTRY` works. The value is passed through `AddMenuItem` → `GetGossipOptionSender(gossipListId)` → Eluna callback. **Verified in TC source** (MiscHandler.cpp line 216, GossipHooks.cpp line 152).
- `intid` — the action ID returned as the 5th arg in the `OnSelect` callback.

```lua
-- Both work — sender/intid are passed through unchanged:
player:GossipMenuAddItem(I_TAXI, "Teleport!", 0, actionId)
player:GossipMenuAddItem(I_TAXI, "Teleport!", NPC_ENTRY, actionId)
```

## ⚠️ OnSelect MUST Return `true` (NOT `false`)

This is the #1 reason gossip teleporters appear broken. From `GossipHooks.cpp`:

```cpp
auto preventDefault = CallAllFunctionsBool(binding, key, true);
if (!preventDefault) {
    *pPlayer->PlayerTalkClass = original_menu;  // RESTORES THE MENU!
}
```

- `return true` = "I handled it" → menu stays closed, teleport fires, everything works
- `return false` = "I didn't handle it" → Eluna **restores the original menu**, undoing everything

```lua
local function OnSelect(event, player, creature, sender, intid, code)
    if intid == 1 then
        player:GossipComplete()
        player:Teleport(571, 5809, 503, 657, 2.38)
        return true  -- ← CRITICAL: must be true, not false
    end
    return true  -- default also true
end
```

Note: For PlayerEvent 18 (OnChat) and 42 (OnCommand), `return false` means "suppress original behavior" — the semantics are **opposite**.

## GossipSendMenu First Argument

`player:GossipSendMenu(npc_text, creature)`:
- `npc_text` — the `npc_text` database table ID for the greeting text. Use `1` for a generic default greeting. This is NOT the NPC entry.
- `creature` — the creature Object from the event callback. NOT the player, NOT the NPC entry number.

## GossipComplete + Teleport Ordering

GossipComplete sends a close packet to the client; Teleport is server-side. Either order works, **but OnSelect must return `true`** for the teleport to actually fire:

```lua
player:GossipComplete()
player:Teleport(map, x, y, z, o)
return true  -- ← this is what matters, not the order above
```

## Ground-Snapping Teleport Destinations

TC's `TeleportTo` does NOT auto-adjust Z. If your Z is even slightly underground, the player falls through.

**⚠️ `GetMapById()` is World-state only — does NOT work in single-state mode (most TrinityCore servers).** See Pitfall #25 in the main skill for details. The pattern below only works on multi-state Eluna builds. For single-state, use accurate stored Z values from `game_tele` or `.gps` in-game.

```lua
local function teleport(player, dest)
    player:GossipComplete()
    local mapId, x, y, z, o = dest[2], dest[3], dest[4], dest[5], dest[6]

    -- Get real ground height at destination (MULTI-STATE ELUNA ONLY)
    local map = GetMapById(mapId)
    if map then
        local groundZ = map:GetHeight(x, y)
        if groundZ and groundZ > 0 and groundZ < 10000 then
            z = groundZ + 1.0  -- 1 yard above ground
        end
    end

    player:Teleport(mapId, x, y, z, o)
    return true
end
```

**Why the bounds check:** `GetHeight` returns `INVALID_HEIGHT` (~-200000) or `MAX_HEIGHT` (~500000) when no terrain data exists. The `> 0 and < 10000` filter catches real ground Z values for all outdoor zones.

**Note:** `GetMapById(mapId)` returns `nil` if the map has no players on it (not instantiated). In that case, fall back to the stored Z value.

## Menu Text Best Practices

- **Plain text** in `GossipMenuAddItem` — color codes can cause rendering bugs
- **Color in broadcasts** only (`SendBroadcastMessage`)
- Keep menu items short — long text gets truncated in the client

## Flat Action ID Lookup Pattern

Avoid modulo math for routing. Use a prebuilt lookup table:

```lua
local DestLookup = {}
local destinations = {
    { data = AllianceCities, base = 100 },
    { data = HordeCities,    base = 200 },
    { data = Raids,          base = 800 },
}
for _, group in ipairs(destinations) do
    for i, dest in ipairs(group.data) do
        DestLookup[group.base + i] = dest
    end
end

-- In OnSelect handler:
local dest = DestLookup[intid]
if dest then teleport(player, dest) end
```

## NPC Model IDs (Popular)

| ModelId | Creature | Look |
|---------|----------|------|
| 26355 | Ethereal | Mystical warper (recommended for teleporters) |
| 27823 | Naaru | Holy light being |
| 15467 | Spirit Healer | Ghostly NPC |
| 17519 | Bronze Drake | Dragon form |
| 21723 | Darkfallen Star | Dark elf |
| 169 | Invis Man | Invisible |

## Faction Templates

| Faction | Value | Notes |
|---------|-------|-------|
| 35 | Neutral Friendly | Friendly to all players — best for custom NPCs |
| 14 | Neutral Hostile | Will attack players |
| 11 | Alliance Generic | Alliance-only |
| 16 | Horde Generic | Horde-only |

## NPC Flags

| npcflag | Meaning |
|---------|---------|
| 1 | GOSSIP (clickable) |
| 2 | QUEST_GIVER |
| 3 | GOSSIP + QUEST_GIVER |
| 128 | GOSSIP + VENDOR |

## Custom NPC Deployment

Use high Entry IDs (900000+) and GUIDs (9000000+) to avoid conflicts with TC's auto-increment.

Requires FULL server restart after INSERT (TC caches creature_template at startup).

```sql
-- Template
INSERT INTO world.creature_template
    (Entry, Name, SubName, IconName, ModelId1, minlevel, maxlevel, faction, npcflag, scale, unit_class)
VALUES (900000, 'NPC Name', 'Subtitle', 'Directions', 26355, 80, 80, 35, 3, 1.0, 1);

-- Spawn(s)
INSERT INTO world.creature
    (guid, id, map, spawnMask, position_x, position_y, position_z, orientation)
VALUES (9000000, 900000, 571, 1, 5804.34, 625.82, 647.77, 3.89);
```

WotLK Map IDs: 0=EK, 1=Kalimdor, 530=Outland, 571=Northrend