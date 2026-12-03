# TrinityCore Schema Conversion Guide

Convert SQL files from older TrinityCore revisions to the current schema. Community packs (Mega SQL Pack, AC-Web scripts, etc.) are typically written for TDB ~335.52 (2016-2018 era) and will fail on newer TC builds.

---

## Table-by-Table Column Mappings

### creature_template (59 cols in current TC)

**Removed columns** (no longer exist):
| Old Column | Notes |
|---|---|
| `InhabitType` | Removed from table; creatures inherit from creature_template_addon or default |
| `mindmg` / `maxdmg` | Damage is now calculated from `DamageModifier` + level |
| `dmg_multiplier` | Renamed to `DamageModifier` |
| `trainer_type` | Trainers use `trainer_spell` table now |
| `trainer_class` / `trainer_race` | Same — trainer system reworked |
| `attackpower` / `minrangedmg` / `maxrangedmg` / `rangedattackpower` | Removed |
| `resistance1`–`resistance6` | Removed |
| `spell1`–`spell8` | Removed (use `creature_template_spell` table) |
| `questItem1`–`questItem6` | Removed (use `creature_questitem` table) |

**Renamed columns:**
| Old Name | New Name |
|---|---|
| `Health_mod` / `Health_Mod` | `HealthModifier` |
| `Mana_mod` / `Mana_Mod` | `ManaModifier` |
| `Armor_mod` / `Armor_Mod` | `ArmorModifier` |
| `dmg_multiplier` | `DamageModifier` |
| `HoverHeight` | `HoverHeight` (same, but check casing) |
| `InhabitType` | **REMOVED** — do not include |

**Conversion approach:** Parse the INSERT column list, remove invalid columns by position, then remove the corresponding values from each tuple. A character-by-character parser is required — regex `\([^)]*\)` breaks on quoted strings containing `)`.

### creature (22 cols in current TC)

| Change | Details |
|---|---|
| `spawndist` | Renamed to `wander_distance` |
| `zoneId` / `areaId` | **New columns** — insert `0, 0` after `map` field (position 3) |
| `modelid` | Still exists (note: no `1` suffix, unlike `creature_template.modelid1`) |

Old: `guid, id, map, spawnMask, phaseMask, modelid, ...` (20 cols)
New: `guid, id, map, zoneId, areaId, spawnMask, phaseMask, modelid, ...` (22 cols)

**Conversion:** Insert `0, 0` after the 3rd value (map) in each tuple.

### gossip_menu (3 cols)

| Old | New |
|---|---|
| `entry` | `MenuID` (smallint unsigned, max 65535!) |
| `text_id` | `TextID` |
| — | `VerifiedBuild` (new, default 0) |

**Conversion:** Rename columns, add `VerifiedBuild=0` to each VALUES tuple.

**Pitfall:** `MenuID` is `smallint(5) unsigned` — max 65535. If NPC entry > 65535, use a separate MenuID ≤ 65535 and link via `creature_template.gossip_menu_id`.

### gossip_menu_option (14 cols)

| Old | New |
|---|---|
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
| — | `OptionBroadcastTextID` (new, default 0) |
| — | `BoxBroadcastTextID` (new, default 0) |
| — | `VerifiedBuild` (new, default 0) |

**Critical pitfall:** The `id` → `OptionID` rename MUST be context-sensitive. Only rename `id` when it appears in a `gossip_menu_option` context (INSERT column list, SELECT/WHERE referencing that table). Renaming `id` globally corrupts `smart_scripts.id`, `creature_text.id`, and other tables.

**Conversion approach:**
1. Rename columns only in gossip_menu_option INSERT column lists
2. For SELECT/WHERE/ORDER BY, only rename when the FROM clause references gossip_menu_option
3. Add 3 default values (0, 0, 0) to each tuple for the new columns

### creature_text (13 cols)

| Old | New |
|---|---|
| `entry` | `CreatureID` |
| `groupid` | `GroupID` |
| `id` | `ID` (stays same) |
| `text` | `Text` |
| `type` | `Type` |
| `language` | `Language` |
| `probability` | `Probability` |
| `emote` | `Emote` |
| `duration` | `Duration` |
| `sound` | `Sound` |
| — | `BroadcastTextId` (new, default 0) |
| — | `TextRange` (new, default 0) |
| — | `comment` (new, default '') |

**Conversion:** Rename `entry` → `CreatureID`, `groupid` → `GroupID`. Add 3 defaults to each tuple.

### quest_template (105 cols)

**Renamed columns:**
| Old | New |
|---|---|
| `Method` | `QuestType` |
| `Level` | `QuestLevel` |
| `Title` | `LogTitle` |
| `Objectives` | `LogDescription` |
| `Details` | `QuestDescription` |
| `EndText` | `AreaDescription` |
| `RewardMoneyMaxLevel` | `RewardBonusMoney` |
| `RewardTitleId` | `RewardTitle` |
| `RewardItemId1`–`4` | `RewardItem1`–`4` |
| `RewardItemCount1`–`4` | `RewardAmount1`–`4` |
| `RewardChoiceItemCount1`–`6` | `RewardChoiceItemQuantity1`–`6` |

**Removed columns:** `SpecialFlags`, `RequiredClasses` (use `AllowableRaces`), `OfferRewardText`, `RequestItemsText`, `CompletedText`

**Duplicate column trap:** Some old packs have `RequiredSourceItemId1`–`4` AND `RequiredItemId1`–`4` in the same INSERT. After renaming, you get duplicate column names. Remove the duplicates (keep one set).

### npc_text (90 cols)

| Old | New |
|---|---|
| `em0_0` | `Emote0_0` |
| `em0_1` | `Emote0_1` |
| `em1_0` | `Emote1_0` |
| etc. | (same pattern for all emote fields) |

### npc_trainer

**Table does not exist** in current TC. The trainer system was reworked:
- Old: `npc_trainer(id, spell, spellcost, reqskill, reqskillvalue, reqlevel)`
- New: `trainer_spell` table with different schema

**Conversion:** DELETE and INSERT statements for `npc_trainer` must be skipped or commented out. Trainer data comes from DBC + `trainer_spell` table.

### item_template (139 cols)

| Old | New |
|---|---|
| `WDBVerified` | `VerifiedBuild` |
| — | `SoundOverrideSubclass` (new, default -1) |
| — | `StatsCount` (new, auto-calculated) |
| — | `FlagsExtra` (new, default 0) |
| — | `flagsCustom` (new, default 0) |

### creature_template_addon

Check column names — `entry`, `path_id`, `mount`, `bytes1`, `bytes2`, `emote`, `auras` should still exist. Verify against your schema before importing.

### gameobject_template

Column count varies significantly between TC versions. Verify column list against your schema. Use `SHOW COLUMNS FROM gameobject_template` before importing.

---

## Conversion Strategy

### Character-by-Character Parser

Regex-based SQL parsing fails on:
- Multi-line VALUES with quoted strings containing `)`
- Nested parentheses in expressions
- Escaped quotes (`\"` or `''`)

**Required parser:** A character-by-character parser that tracks:
- `in_q` (bool) — currently inside a quoted string
- `qc` (char) — the quote character (`"` or `'`)
- Proper handling of `\\` escape sequences

```python
def parse_items(s, start):
    """Parse comma-separated items from s starting at position start.
    Stops at matching ) respecting quotes. Returns (items_list, end_position)."""
    items = []
    current = ''
    in_q = False
    qc = None
    i = start
    while i < len(s):
        ch = s[i]
        if in_q:
            current += ch
            if ch == '\\' and i + 1 < len(s):
                i += 1
                current += s[i]
            elif ch == qc:
                in_q = False
        elif ch in ('"', "'"):
            in_q = True
            qc = ch
            current += ch
        elif ch == ',':
            items.append(current.strip())
            current = ''
        elif ch == ')':
            if current.strip():
                items.append(current.strip())
            return items, i
        else:
            current += ch
        i += 1
    if current.strip():
        items.append(current.strip())
    return items, i
```

### Single-Pass Conversion

For each file:
1. Read from ORIGINAL source (not previously converted)
2. For each table with schema changes, scan for INSERT/REPLACE INTO statements
3. Parse column list, apply renames, identify columns to remove
4. Parse all value tuples, remove values at removed column positions
5. Rebuild INSERT IGNORE INTO with corrected columns and values
6. Apply non-INSERT fixes (WHERE clauses, SELECT, etc.) as text replacements

### Common Fixes (Non-INSERT)

These can be applied as simple text replacements:
- `REPLACE INTO` → `INSERT IGNORE INTO` (for all tables)
- `spawndist` → `wander_distance` (in creature context)
- `WDBVerified` → `VerifiedBuild` (in item_template context)
- `em0_0` → `Emote0_0` etc. (in npc_text context)
- `gossip_menu WHERE entry` → `WHERE MenuID`

### Pitfalls

1. **Never rename `id` globally** — only in gossip_menu_option context. `smart_scripts`, `creature_text`, and other tables have their own `id` columns.

2. **When removing columns, ALWAYS remove corresponding values** — removing a column name from the INSERT without removing its value from each tuple causes "Column count doesn't match" errors.

3. **`REPLACE INTO creature` with explicit GUIDs** — old packs specify creature GUIDs. If they conflict with existing GUIDs, use `INSERT IGNORE INTO` without guid column (auto-increment).

4. **`smart_scripts VALUES` without column list** — old packs often use `INSERT INTO smart_scripts VALUES (...)` without specifying columns. The table has 30 columns; if tuples have fewer, add default values for missing columns at the end (typically `target_o=0, comment=''`).

5. **`gossip_menu.MenuID` max 65535** — if NPC entry > 65535, use a separate MenuID ≤ 65535.

6. **Server crash from `entry=0`** — after importing community SQL, always check for `creature_template WHERE entry = 0` and delete it. Invalid entries with entry=0 crash the worldserver on startup.

7. **`unit_class=0`** — creature_template entries with `unit_class=0` generate warnings. Fix: `UPDATE creature_template SET unit_class=1 WHERE unit_class=0`.

8. **Client-side files** — some packs include `Item.dbc` and `Patch-F.MPQ` for custom item display IDs. Only needed if items show as red `?` icons.
