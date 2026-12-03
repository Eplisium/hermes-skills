# Community SQL Pack Schema Compatibility

When importing community SQL packs (Mega SQL Pack, AC-Web scripts, repack SQL) into a newer TrinityCore build, **column names and table schemas have changed** between TC revisions. Most packs target TDB ~335.52 (2016-2018 era). Current TrinityCore 3.3.5 runs TDB 335.25101 (2025).

## Column Differences: creature_template

**Removed columns** (present in old packs, NOT in current TC):
- `InhabitType` — creature movement type (1=walk, 2=water, 4=fly, 7=all). Removed from creature_template; behavior inferred from other flags.
- `mindmg`, `maxdmg` — creature auto-attack damage range. Removed; damage now calculated from `DamageModifier` + level.
- `dmg_multiplier` — renamed to `DamageModifier`
- `trainer_type` — removed; trainer functionality uses `trainer_spell` table + `npcflag` bit 16.

**Renamed columns:**
| Old Name | New Name |
|----------|----------|
| `Health_mod` / `Health_Mod` | `HealthModifier` |
| `Mana_mod` / `Mana_Mod` | `ManaModifier` |
| `Armor_mod` / `Armor_Mod` | `ArmorModifier` |
| `dmg_multiplier` | `DamageModifier` |

**New columns** (in current TC, not in old packs — need defaults):
`difficulty_entry_1-3`, `KillCredit1-2`, `modelid2-4`, `exp`, `BaseVariance`, `RangeVariance`, `unit_flags2`, `lootid`, `pickpocketloot`, `skinloot`, `PetSpellDataId`, `VehicleId`, `ExperienceModifier`, `RacialLeader`, `movementId`, `mechanic_immune_mask`, `spell_school_immune_mask`, `StringId`

## Column Differences: creature (spawn table)

| Old Name | New Name |
|----------|----------|
| `spawndist` | `wander_distance` |

Also: `zoneId`, `areaId`, `StringId`, `VerifiedBuild` are new columns.

## Column Differences: gossip_menu

| Old Column | New Column |
|------------|------------|
| `entry` | `MenuID` |
| `text_id` | `TextID` |

New: `VerifiedBuild` (NOT NULL, default 0).

## Column Differences: gossip_menu_option

| Old Column | New Column |
|------------|------------|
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

New: `OptionBroadcastTextID`, `BoxBroadcastTextID`, `VerifiedBuild`.

## Column Differences: creature_text

| Old Column | New Column |
|------------|------------|
| `entry` | `CreatureID` |
| `groupid` | `GroupID` |
| `text` | `Text` |
| `type` | `Type` |
| `language` | `Language` |
| `probability` | `Probability` |

New: `BroadcastTextId`, `TextRange`, `comment`.

## Column Differences: item_template

Old packs may reference `WDBVerified` → now `VerifiedBuild`.
New packs may include `SoundOverrideSubclass`, `StatsCount`, `flagsCustom` that old packs lack.

## Column Differences: quest_template

| Old Column | New Column |
|------------|------------|
| `RewardMoneyMaxLevel` | `RewardBonusMoney` |
| `RewardTitleId` | `RewardTitle` |

Removed: `SpecialFlags` (merged into `Flags`).
Old packs may use `Method`, `RequiredClasses`, `RewardChoiceItemCount1` — all removed or renamed.

## Column Differences: npc_trainer

**Table no longer exists.** Replaced by:
- `trainer_spell` — spell costs and requirements
- `trainer` — trainer NPC definitions
- `creature_default_trainer` — links creatures to trainers

Old packs using `npc_trainer` SQL must be manually converted or skipped.

## npc_vendor

Old packs may include a `sort` column that doesn't exist. Column `verifiedbuild` is now `VerifiedBuild` (capitalized). `extendedcost` → `ExtendedCost`.

## Conversion Strategy

For bulk conversion of community SQL packs:

1. **Replace `REPLACE INTO` with `INSERT IGNORE INTO`** — safer for partial imports, won't overwrite existing data.

2. **Remove invalid columns AND their corresponding VALUES** — removing a column name from the INSERT without removing the value from each row causes "Column count doesn't match value count". This requires per-row parsing.

3. **Use word-boundary regex** — `id` → `OptionID` must NOT corrupt `modelid1`, `guid`, `displayid`, `SoundOverrideSubclass`, etc. Use `(?<![a-zA-Z_])id(?![a-zA-Z_0-9])` or only apply within gossip_menu_option context.

4. **Check lowercase variants** — old packs use `inhabittype`, `health_mod`, `trainer_type` in various cases.

5. **Import in numeric order** — packs often have dependencies between files (e.g., creature_template before creature spawns).

## What Usually Imports Cleanly (No Schema Changes Needed)

- `item_template` (REPLACE INTO with full column list) — usually works
- `npc_text` — usually works
- `npc_vendor` — remove `sort` column if present
- `game_tele` — usually works

## What Usually Fails (Schema Mismatch)

- `creature_template` with `mindmg/maxdmg/InhabitType/trainer_type`
- `gossip_menu` with `entry` instead of `MenuID`
- `gossip_menu_option` with old column names
- `quest_template` with old column names
- `npc_trainer` (table removed)
- `creature_text` with `entry` instead of `CreatureID`

## TrinityCore Mega SQL Pack (timothystewart6)

**Source:** https://github.com/timothystewart6/trinity-core-mega-sql-pack
**37 SQL files** targeting older TC schema. Import results on TDB 335.25101:

- **22/37 import cleanly** (items, simple vendors, spawns)
- **15/37 need schema conversion** (teleporters, trainers, quests, buffer NPCs)

Files that import without modification: 4, 9, 11-18, 21-27, 29, 34-37.
Files needing conversion: 1-3, 5-8, 10, 19-20, 28, 30-33.
