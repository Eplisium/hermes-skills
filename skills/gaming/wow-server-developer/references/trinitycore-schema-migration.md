# TrinityCore SQL Schema Migration Guide

Converting community SQL scripts between TrinityCore schema versions. Community packs (mega SQL packs, forum releases, repacks) are typically written for older TC revisions where column names, table structures, and column counts differ from current builds.

---

## Schema Changes Between TC Versions

### creature_template (biggest breaking change)

| Old Column | New Column | Notes |
|-----------|-----------|-------|
| `Health_mod` | `HealthModifier` | |
| `Mana_mod` | `ManaModifier` | |
| `Armor_mod` | `ArmorModifier` | |
| `dmg_multiplier` | `DamageModifier` | |
| `InhabitType` | **REMOVED** | Was 1=ground, 3=all, 7=fly. Column gone in newer TC |
| `mindmg` | **REMOVED** | Damage is calculated from level/class now |
| `maxdmg` | **REMOVED** | Same as above |
| `trainer_type` | **REMOVED** | npc_trainer replaced by trainer_spell |
| `attackpower` | **REMOVED** | |
| `minrangedmg` | **REMOVED** | |
| `maxrangedmg` | **REMOVED** | |
| `rangedattackpower` | **REMOVED** | |
| `resistance1-6` | **REMOVED** | |
| `spell1-8` | **REMOVED** | |
| `questItem1-6` | **REMOVED** | |

**Current creature_template has 59 columns.** Old packs may use 20-40 columns with different names.

### gossip_menu

| Old | New |
|-----|-----|
| `entry` | `MenuID` (smallint, max 65535) |
| `text_id` | `TextID` |
| *(no equivalent)* | `VerifiedBuild` (add `, 0` to each VALUES row) |

### gossip_menu_option

| Old | New |
|-----|-----|
| `menu_id` | `MenuID` |
| `id` | `OptionID` |
| `option_icon` | `OptionIcon` |
| `option_text` | `OptionText` |
| `option_id` | `OptionType` |
| `npc_option_npcflag` | `OptionNpcFlag` |
| `action_menu_id` | `ActionMenuID` |
| `action_poi_id` | `ActionPoiID` |
| `box_coded` | `BoxCoded` |
| `box_money` | `BoxMoney` |
| `box_text` | `BoxText` |
| *(no equivalent)* | `OptionBroadcastTextID` (add 0) |
| *(no equivalent)* | `BoxBroadcastTextID` (add 0) |
| *(no equivalent)* | `VerifiedBuild` (add 0) |

### creature table

| Old | New |
|-----|-----|
| `spawndist` | `wander_distance` |
| *(no equivalent)* | `zoneId` (add 0 after map) |
| *(no equivalent)* | `areaId` (add 0 after zoneId) |

### creature_text

| Old | New |
|-----|-----|
| `entry` | `CreatureID` |
| `groupid` | `GroupID` |

### npc_text

| Old | New |
|-----|-----|
| `em0_0` | `Emote0_0` |
| `em0_1` | `Emote0_1` |

### quest_template

| Old | New |
|-----|-----|
| `Id` | `ID` |
| `Method` | `QuestType` |
| `Level` | `QuestLevel` |
| `RewardMoneyMaxLevel` | `RewardBonusMoney` |
| `Title` | `LogTitle` |
| `Objectives` | `LogDescription` |
| `Details` | `QuestDescription` |
| `EndText` | `AreaDescription` |
| `RewardTitleId` | `RewardTitle` |
| `RewardItemId1-4` | `RewardItem1-4` |
| `RewardItemCount1-4` | `RewardAmount1-4` |
| `RewardChoiceItemCount1-6` | `RewardChoiceItemQuantity1-6` |
| `SpecialFlags` | **REMOVED** (part of Flags bitmask) |
| `RequiredClasses` | **REMOVED** (use AllowableRaces) |

### npc_trainer → trainer_spell

`npc_trainer` table **does not exist** in newer TC. Training data is in `trainer_spell` (loaded from DBC). Riding skill costs are in `trainer_spell WHERE ReqSkillLine = 762`. Simply DELETE/INSERT IGNORE npc_trainer references — they'll error.

### item_template

| Old | New |
|-----|-----|
| `WDBVerified` | `VerifiedBuild` |

---

## Conversion Rules

### Rule 1: Character-by-character parser, NOT regex

Regex `[^)]+` for column lists fails when quoted strings contain `)`:
```sql
INSERT INTO t (col1, col2) VALUES ('hello)', 'world');  -- regex breaks at ')'
```

Use a character-by-character parser that tracks quote state:
```python
def parse_items(s, start):
    items = []; current = ''; in_q = False; qc = None; i = start
    while i < len(s):
        ch = s[i]
        if in_q:
            current += ch
            if ch == '\\' and i + 1 < len(s): i += 1; current += s[i]
            elif ch == qc: in_q = False
        elif ch in ('"', "'"): in_q = True; qc = ch; current += ch
        elif ch == ',': items.append(current.strip()); current = ''
        elif ch == ')':
            if current.strip(): items.append(current.strip())
            return items, i
        else: current += ch
        i += 1
    return items, i
```

### Rule 2: Context-sensitive renames

`id` → `OptionID` is DANGEROUS as a global rename. It corrupts:
- `smart_scripts.id` (should stay `id`)
- `entryorguid` → `entryorguOptionID`
- `modelid1` → `modelOptionID1`

**Only rename inside explicit gossip_menu_option INSERT column lists.** Use targeted regex on the INSERT statement's column section, not global find-replace.

### Rule 3: When removing columns, remove corresponding VALUES

Removing a column name from the INSERT is not enough — the VALUES tuple still has the old number of values. Must remove values at the same positions.

### Rule 4: INSERT IGNORE over REPLACE INTO

`REPLACE INTO` deletes + inserts (loses auto-increment GUIDs, triggers cascading deletes). `INSERT IGNORE` skips duplicates safely. Always convert.

### Rule 5: Check for entry=0 after import

Community SQL packs sometimes produce `creature_template` rows with `entry=0` (from variable resolution failures or parser bugs). **Entry 0 crashes the worldserver at startup.** Always verify:
```sql
SELECT entry, name, faction FROM creature_template WHERE entry = 0;
DELETE FROM creature_template WHERE entry = 0;
```

### Rule 6: Orphaned data check

If creature_template INSERTs silently fail (INSERT IGNORE + column mismatch = silent skip), you get orphaned gossip_menu, gossip_menu_option, smart_scripts, and conditions rows with no NPC to use them. After import, verify all referenced entries exist:
```sql
SELECT DISTINCT entryorguid FROM smart_scripts 
WHERE entryorguid NOT IN (SELECT entry FROM creature_template)
AND source_type = 0;
```

---

## Post-Import Verification Checklist

1. `SELECT * FROM creature_template WHERE entry = 0` — delete if exists
2. `SELECT * FROM creature_template WHERE unit_class = 0` — fix to 1 (warrior)
3. Check all new creature_template entries have valid `gossip_menu_id`, `npcflag`, `AIName`
4. Verify creature spawns exist for each new NPC: `SELECT COUNT(*) FROM creature WHERE id = <entry>`
5. Verify gossip_menu_option has matching smart_scripts for teleport/action gossip options
6. Restart worldserver (not just reload) — new creature_template entries require full restart
7. Check `logs/worldserver.log` for "has invalid" warnings

---

## Quick Reference: Schema Version Detection

```sql
-- Check column count to estimate TC version
SELECT COUNT(*) FROM information_schema.columns 
WHERE table_schema = 'world' AND table_name = 'creature_template';
-- ~40 cols = old TC (2016-era), ~59 cols = newer TC (2024+)
```

---

## SQL File Repair Script Template

```python
# Core pattern for fixing a SQL file
for table, schema in SCHEMAS.items():
    renames = RENAMES.get(table, {})
    # Find INSERT statements for this table
    # Parse columns with parse_items()
    # Apply renames, mark columns for removal
    # Parse VALUES tuples, remove values at same positions
    # Rebuild INSERT IGNORE INTO with fixed columns and values
```

See `scripts/convert-mega-sql.py` for a complete working implementation.
