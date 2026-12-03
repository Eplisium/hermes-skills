# NPCbot Audit Methodology

**Source:** Audit of a live realm (TrinityCore 3.3.5a + NPCbot v5.4.650a)

## Audit Sequence

### 1. Verify creature_template entries
```sql
SELECT entry, name, unit_class, flags_extra, ScriptName
FROM creature_template
WHERE entry BETWEEN 70000 AND 71000
ORDER BY entry;
```
Check: All 19+ class bots exist, ScriptNames match (warrior_bot, paladin_bot, etc.)

### 2. Verify flags_extra matches official SQL
```sql
-- Compare against: source/tc/sql/custom/world/npcbot_2000_00_00_00_creature_template.sql
-- OFFICIAL value: 2383413360 (0x8E100070) for hireable bots
-- OFFICIAL value: 2316304496 (0x8A100070) for pet bots (70501-70545)
SELECT entry, name, flags_extra,
       CONCAT('0x', LPAD(HEX(flags_extra), 8, '0')) as hex_flags
FROM creature_template
WHERE entry BETWEEN 70000 AND 71000;
```

**CRITICAL PITFALL:** Do NOT assume flags_extra is wrong based on hex analysis.
The value 0x8E100070 contains bits that LOOK like DUNGEON_BOSS (0x80000000) but
are actually repurposed "unused" flags that the NPCbot mod defines as
`CREATURE_FLAG_EXTRA_NPCBOT`. Always cross-reference with the official SQL file
before attempting any fix.

Source code verification:
- `CreatureData.h`: defines CREATURE_FLAG_EXTRA_NPCBOT using UNUSED_31|25|26|27
- `bot_ai.cpp:3297`: forces flags at runtime if missing

### 3. Verify RBAC permissions
```sql
SELECT p.id, p.name FROM rbac_permissions p WHERE p.id >= 70000 ORDER BY p.id;
-- Should have 37+ permissions (70001-70037)
```

### 4. Check equipment status
```sql
SELECT entry, owner,
  CASE WHEN equipMhEx=0 AND equipHead=0 THEN 'EMPTY' ELSE 'EQUIPPED' END as status
FROM characters_npcbot
WHERE entry BETWEEN 70000 AND 71000;
```

### 5. Verify spawns
```sql
SELECT c.guid, c.id, ct.name, c.map
FROM creature c
JOIN creature_template ct ON c.id = ct.entry
WHERE ct.entry BETWEEN 70000 AND 71000;
```

### 6. Check config (worldserver.conf)
Key settings to verify:
- `NpcBot.Enable = 1`
- `NpcBot.MaxBots` — reasonable per-bracket limits
- `NpcBot.Cost.Hire` — non-zero to prevent spam
- All `NpcBot.Classes.*.Enable = 1`

---

## Equipment SQL Patterns

### Setting starter gear via SQL
Equipment is stored in `characters_npcbot` table. Columns map to WoW inventory slots:

| Column | Slot | WoW Position |
|--------|------|--------------|
| equipMhEx | Main Hand | INVSLOT_MAIN_HAND |
| equipOhEx | Off Hand | INVSLOT_OFF_HAND |
| equipRhEx | Ranged/Relic | INVSLOT_RANGED |
| equipHead | Head | INVSLOT_HEAD |
| equipShoulders | Shoulders | INVSLOT_SHOULDERS |
| equipChest | Chest | INVSLOT_CHEST |
| equipWaist | Waist | INVSLOT_WAIST |
| equipLegs | Legs | INVSLOT_LEGS |
| equipFeet | Feet | INVSLOT_FEET |
| equipWrist | Wrist | INVSLOT_WRISTS |
| equipHands | Hands | INVSLOT_HANDS |
| equipBack | Cloak | INVSLOT_BACK |
| equipBody | Shirt | INVSLOT_BODY |
| equipFinger1 | Ring 1 | INVSLOT_FINGER1 |
| equipFinger2 | Ring 2 | INVSLOT_FINGER2 |
| equipTrinket1 | Trinket 1 | INVSLOT_TRINKET1 |
| equipTrinket2 | Trinket 2 | INVSLOT_TRINKET2 |
| equipNeck | Necklace | INVSLOT_NECK |

### Armor type by class
| Armor Type | Classes | Subclass ID |
|------------|---------|-------------|
| Cloth (1) | Priest, Mage, Warlock, Archmage, Dreadlord, Necromancer, Sea Witch, Obsidian Destroyer | 1 |
| Leather (2) | Rogue, Druid, Dark Ranger | 2 |
| Mail (3) | Hunter, Shaman | 3 |
| Plate (4) | Warrior, Paladin, Death Knight, Blademaster, Spell Breaker, Crypt Lord | 4 |

### Finding items for equipping bots
```sql
-- Good level 80 epic weapons
SELECT entry, name, Quality, subclass, InventoryType
FROM item_template
WHERE RequiredLevel >= 78 AND RequiredLevel <= 80 AND Quality >= 3 AND bonding = 1
  AND class = 2  -- Weapons
ORDER BY Quality DESC, RequiredLevel DESC LIMIT 20;

-- Good level 80 epic armor by type
SELECT entry, name, Quality, subclass, InventoryType
FROM item_template
WHERE RequiredLevel >= 78 AND RequiredLevel <= 80 AND Quality >= 3 AND bonding = 1
  AND class = 4 AND subclass = 4  -- Plate
ORDER BY Quality DESC LIMIT 10;
```

### Example: Full equipment update
```sql
-- Warrior bot (Llane, entry 70001)
UPDATE characters_npcbot SET
  equipMhEx=50179,  -- Last Word (1H Mace)
  equipOhEx=0,      -- No off-hand
  equipRhEx=0,      -- No relic
  equipHead=48896,  -- Thassarian's Faceguard (Plate)
  equipShoulders=40961,  -- Hateful Gladiator's Ornamented Spaulders
  equipChest=90624,  -- Apocalyptic Scourge Reaver's Legplates
  equipLegs=90624,
  equipFeet=90625,   -- Apocalyptic Grinning Skull Greatboots
  equipHands=48384,  -- Wrynn's Gauntlets of Triumph
  equipBack=39425,   -- Cloak of the Dying
  equipFinger1=47618, -- Firestorm Ring
  equipTrinket1=45313, -- Furnace Stone
  equipNeck=47872    -- Fortitude of the Infernal
WHERE entry=70001;
```

---

## RBAC Permission Structure

| Role | Permission IDs | Commands |
|------|---------------|----------|
| Player (199) | 70001-70037 | .npcbot (gossip), info, hide/unhide, recall, kill, command, distance, sendto, vehicle eject |
| Gamemaster (197) | 70002-70034 | add, remove, spawn, move, delete, lookup, revive, reloadconfig, set faction/owner/spec, debug, toggle flags |
| Administrator (196) | 70032-70036 | dump load/write, createnew |

**Note:** RBAC IDs overlap (e.g., 70002-70009 appear in both Player and GM roles).
The actual permission check uses the highest linked role, so GM supersedes Player.
