# NPCbot (trickerer/Trinity-Bots) — Canonical Setup Reference

**Source:** trickerer/Trinity-Bots (master branch), v5.4.650a, 04 Jul 2026  
**Applies to:** TrinityCore 3.3.5a and AzerothCore 3.3.5a  
**README:** github.com/trickerer/Trinity-Bots (1075 lines, comprehensive manual)

## Bot Classes (20 Total)

### Standard WoW Classes (10)

| Class ID | Name        | Entry Range    | Count | ScriptName         | BaseAttackTime | unit_class |
|----------|-------------|----------------|-------|--------------------|----------------|------------|
| 1        | Warrior     | 70001-70038    | 38    | warrior_bot        | 3400           | 1          |
| 2        | Paladin     | 70051-70074    | 24    | paladin_bot        | 2300           | 2          |
| 3        | Hunter      | 70101-70139    | 39    | hunter_bot         | 2800           | 2          |
| 4        | Rogue       | 70151-70181    | 31    | rogue_bot          | 1600           | 4          |
| 5        | Priest      | 70201-70240    | 40    | priest_bot         | 3600           | 8          |
| 6        | Death Knight| 70451-70465    | 15    | dk_bot (via extras)| 3300           | 1          |
| 7        | Shaman      | 70251-70268    | 14    | shaman_bot         | 2600           | 2          |
| 8        | Mage        | 70301-70336    | 36    | mage_bot           | 3800           | 8          |
| 9        | Warlock     | 70351-70377    | 27    | warlock_bot        | 3500           | 8          |
| 11       | Druid       | 70401-70418    | 18    | druid_bot          | 2200           | 2          |

### WC3-Inspired Extra Classes (newer, some disabled)

| Class ID | Name                      | Entry Range  | Count | Rank       | Level Bonus | Min Player Lvl |
|----------|---------------------------|--------------|-------|------------|-------------|----------------|
| 12       | Blademaster               | 70551-70552  | 2     | Rare       | +1          | 1 (DISABLED)   |
| 13       | Sphynx/Obsidian Destroyer | 70553-70554  | 2     | Rareelite  | +3          | 60             |
| 14       | Archmage                  | 70555        | 1     | Rare       | +1          | 20             |
| 15       | Dreadlord                 | 70557-70561  | 5     | Rareelite  | +3          | 60             |
| 16       | Spellbreaker              | 70563-70567  | 5     | Rare       | +1          | 20             |
| 17       | Dark Ranger               | 70568-70572  | 5     | Rareelite  | +3          | 40             |
| 18       | Necromancer               | 70575+       | varies| Elite      | +2          | 20             |
| 19       | Naga Sea Witch            | 70580+       | varies| Rareelite  | +3          | 1              |
| 20       | Crypt Lord                | 70585+       | varies| Rareelite  | +3          | 1              |

### Pet Entries (NOT hireable, class=0 race=0 in extras)

| Entry Range | Type              | ScriptName          |
|-------------|-------------------|---------------------|
| 70501-70505 | Warlock pets      | warlock_pet_bot     |
| 70506-70545 | Hunter pets       | hunter_pet_bot      |
| 70573-70574 | Dark Ranger Minion| dark_ranger_pet_bot |

### Botgiver NPC

| Entry | Name    | SubName      | ScriptName         | Rank | Level |
|-------|---------|--------------|--------------------|------|-------|
| 70000 | Lagretta| Bots for hire| script_bot_giver   | Elite(4) | 83 |

**Total:** ~352 creature_template entries, ~312 hireable bots, reserved range 70575-71000

---

## Database Schema

### World DB Tables

#### `creature_template_npcbot_extras`
```sql
CREATE TABLE `creature_template_npcbot_extras` (
  `entry` mediumint(8) unsigned NOT NULL,
  `class` tinyint(3) unsigned NOT NULL DEFAULT '1',
  `race` tinyint(3) unsigned NOT NULL DEFAULT '1',
  PRIMARY KEY (`entry`)
);
```
Maps each bot entry → class + race. **Every bot MUST have an entry here.** Entries with class=0, race=0 are pets.

#### `creature_template_npcbot_appearance`
```sql
CREATE TABLE `creature_template_npcbot_appearance` (
  `entry` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `name*` char(16) DEFAULT 'unk',
  `gender` tinyint(3) unsigned NOT NULL DEFAULT '0',
  `skin` tinyint(3) unsigned NOT NULL DEFAULT '0',
  `face` tinyint(3) unsigned NOT NULL DEFAULT '0',
  `hair` tinyint(3) unsigned NOT NULL DEFAULT '0',
  `haircolor` tinyint(3) unsigned NOT NULL DEFAULT '0',
  `features` tinyint(3) unsigned NOT NULL DEFAULT '0',
  PRIMARY KEY (`entry`)
);
```
Visual appearance. **Without this, bots appear as default Human models.**

#### `creature_template_outfits`
Static display information for bot outfits.

#### `creature_template_npcbot_wander_nodes`
Movement points for the free-roaming bot system.

#### `creature_template_npcbot_disabled_items`
Items that bots cannot equip.

### Characters DB Tables

#### `characters_npcbot`
```sql
CREATE TABLE `characters_npcbot` (
  `entry` int(10) unsigned NOT NULL COMMENT 'creature_template.entry',
  `owner` int(10) unsigned NOT NULL DEFAULT '0' COMMENT 'characters.guid',
  `roles` smallint(5) unsigned NOT NULL COMMENT 'bitmask: tank(1),dps(2),heal(4),ranged(8)',
  `faction` int(10) unsigned NOT NULL DEFAULT '35',
  `equipMhEx` int(10) unsigned NOT NULL DEFAULT '0',
  `equipOhEx` int(10) unsigned NOT NULL DEFAULT '0',
  `equipRhEx` int(10) unsigned NOT NULL DEFAULT '0',
  `equipHead` int(10) unsigned NOT NULL DEFAULT '0',
  `equipShoulders` int(10) unsigned NOT NULL DEFAULT '0',
  `equipChest` int(10) unsigned NOT NULL DEFAULT '0',
  `equipWaist` int(10) unsigned NOT NULL DEFAULT '0',
  `equipLegs` int(10) unsigned NOT NULL DEFAULT '0',
  `equipFeet` int(10) unsigned NOT NULL DEFAULT '0',
  `equipWrist` int(10) unsigned NOT NULL DEFAULT '0',
  `equipHands` int(10) unsigned NOT NULL DEFAULT '0',
  `equipBack` int(10) unsigned NOT NULL DEFAULT '0',
  `equipBody` int(10) unsigned NOT NULL DEFAULT '0',
  `equipFinger1` int(10) unsigned NOT NULL DEFAULT '0',
  `equipFinger2` int(10) unsigned NOT NULL DEFAULT '0',
  `equipTrinket1` int(10) unsigned NOT NULL DEFAULT '0',
  `equipTrinket2` int(10) unsigned NOT NULL DEFAULT '0',
  `equipNeck` int(10) unsigned NOT NULL DEFAULT '0',
  PRIMARY KEY (`entry`)
);
```
**NEVER manually edit this table.** Contains spawned bot data, owners, equipment.

Also: `characters_npcbot_group_member`, `characters_npcbot_transmog`, `characters_npcbot_gear_storage`

---

## Critical creature_template Flags

### flags_extra (MUST include NPCBOT flag)
```
OFFICIAL VALUE: 2383413360 (decimal) = 0x8E100070
This is the value set by the official NPCbot SQL file:
  npcbot_2000_00_00_00_creature_template.sql

Breakdown (from CreatureData.h):
  CREATURE_FLAG_EXTRA_NPCBOT = (CREATURE_FLAG_EXTRA_UNUSED_31 |
    CREATURE_FLAG_EXTRA_UNUSED_25 | CREATURE_FLAG_EXTRA_UNUSED_26 |
    CREATURE_FLAG_EXTRA_UNUSED_27)
  These are "unused" flag bits that the NPCbot mod repurposes as its own
  identifier — NOT the same as DUNGEON_BOSS (0x80000000) despite sharing
  some bit positions.

  At runtime (bot_ai.cpp:3297), the bot AI FORCES these flags:
    ct->flags_extra |= CREATURE_FLAG_EXTRA_NPCBOT;
```

**PITFALL:** Do NOT assume flags_extra is wrong based on hex analysis alone.
The value 0x8E100070 looks suspicious (contains 0x80000000-like bits) but is
CORRECT and INTENDED. Always verify against the official NPCbot SQL file
before attempting any fix. The source code at `bot_ai.cpp:3296-3297` logs a
warning and forces the flags if they're missing.

**Bot pets (70501-70545)** use a different value: `CREATURE_FLAG_EXTRA_NPCBOT_PET`
which is `(UNUSED_31 | UNUSED_25 | UNUSED_27)` — slightly different bits.

### unit_flags2 (MUST include these)
```
Full value: 16432 (decimal)
  0x00000010 = 16   = UNIT_FLAG2_MIRROR_IMAGE (equipment display)
  0x00000020 = 32   = UNIT_FLAG2_INSTANTLY_APPEAR_MODEL
  0x00004000 = 16384 = UNIT_FLAG2_ALLOW_ENEMY_INTERACT (PvP)
```

### type_flags
All bots need `CREATURE_TYPE_FLAG_CAN_ASSIST` (4096) OR'd in:
```sql
UPDATE creature_template SET type_flags = type_flags | 4096 WHERE entry BETWEEN 70001 AND 71000;
```

### Standard bot creature_template values
- `difficulty_entry_1-3` = 0
- `minlevel` = `maxlevel` = 80
- `exp` = 2 (WotLK)
- `faction` = 35 (friendly to all)
- `npcflag` = 1 (Gossip)
- `speed_walk` = 1.1, `speed_run` = 1.1
- `scale` = 1
- `rank` = 0 (normal)
- `RangeAttackTime` = 2000
- `HealthModifier` = 1, `ManaModifier` = 1, `ArmorModifier` = 1
- `RegenHealth` = 0
- `mechanic_immune_mask` = 0 (except Blademaster=1)
- `AIName` = '' (empty)
- `MovementType` = 0
- `VerifiedBuild` = -1

---

## Configuration (worldserver.conf)

```ini
NpcBot.Enable = 1
NpcBot.BaseFollowDistance = 30      # 0-100, affects formation + attack range
NpcBot.XpReduction = 0             # 0-90% XP penalty
NpcBot.Cost = 100000               # Hire cost at lvl 80 (copper)
NpcBot.EquipmentDisplay.Enable = 1
NpcBot.GearBank.Enable = 0         # Unlimited storage (disabled = not exploit)
NpcBot.DismissRage.Enable = 1      # 5-min rage after dismiss
NpcBot.WanderingBots.Continents.Count = 0
NpcBot.WanderingBots.BG.Enable = 0
```

### Hire Cost Formula
- Level 1-10: cost / 5000
- Level 11-20: cost / 100
- Level 21-30: cost / 20
- Level 31-40: cost / 5
- Level 41+: cost / 80 * level
- Rare bots: x2, Elite bots: x5

---

## Default Behavior

1. Bots are NOT spawned by default — GM must `.npcbot spawn <entry>`
2. Only ONE instance of each bot can exist (unlike normal creatures)
3. Bots can only be spawned in world maps (not instances)
4. Default faction = 35 (friendly to all), follows realm PvP rules
5. Bots spawn at level 80 by default
6. Bots do not attack unless provoked, then persist until target is dead
7. On logout: bots return to spawn, become temporarily unowned
8. On dismiss: gear returned to owner, 5-minute rage period

---

## RBAC/Command Permissions

### Command Table Entries (AC-style)
```sql
INSERT IGNORE INTO `command` (`name`) VALUES
('npcbot command follow only'), ('npcbot command nocast'),
('npcbot command nolongcast'), ('npcbot debug guids'),
('npcbot debug model'), ('npcbot debug mount'),
('npcbot debug names'), ('npcbot debug raid'),
('npcbot debug spellvisual'), ('npcbot debug states'),
('npcbot debug wbequips'), ('npcbot debug spells'),
('npcbot gs'), ('npcbot useonbot item'),
('npcbot useonbot spell'), ('npcbot wp add'),
('npcbot wp go'), ('npcbot wp info'),
('npcbot wp links'), ('npcbot wp list'),
('npcbot wp list all'), ('npcbot wp move'),
('npcbot wp setflags'), ('npcbot wp setflags z'),
('npcbot wp setlevels'), ('npcbot wp setlevels z'),
('npcbot wp setlinks'), ('npcbot wp del'),
('npcbot wp setname'), ('npcbot wp spawnall'),
('npcbot log clear');
```

### Permission Levels
- **Player:** `.npcbot` (gossip), `.npcbot command`, `.npcbot info`, `.npcbot hide/unhide`, `.npcbot sendto`, `.npcbot recall`, `.npcbot kill/suicide`, `.npcbot order`, `.npcbot useonbot`, `.npcbot distance`, `.npcbot vehicle eject`
- **GM (1+):** `.npcbot lookup`, `.npcbot list`, `.npcbot add`, `.npcbot remove`, `.npcbot free`, `.npcbot spawn`, `.npcbot move`, `.npcbot delete`, `.npcbot set`, `.npcbot revive`, `.npcbot go`, `.npcbot wp`
- **Admin:** `.npcbot dump`, `.npcbot log`, `.npcbot createnew`

---

## SQL File Execution Order

### TrinityCore base install
1. `auth_npcbot.sql` → auth DB
2. `characters_npcbot.sql` → characters DB
3. `world_npcbot.sql` → world DB

### Manual SQL from Trinity-Bots repo
1. `1_world_bot_appearance.sql` → world DB
2. `2_world_bot_extras.sql` → world DB
3. `3_world_bots.sql` → world DB
4. `4_world_generate_bot_equips.sql` → world DB
5. `5_world_botgiver.sql` → world DB
6. `characters_bots.sql` → characters DB

Then apply updates from `SQL/updates/` chronologically.

---

## Common Issues / Pitfalls

1. **"Seems like there is nobody available right now"** — Botgiver can't find bots. Bots not spawned yet, or missing extras entries, or faction mismatch.

2. **Missing creature_template entries** — Bots appear as default models or crash. Ensure all entries 70000-70574+ exist with correct ScriptNames.

3. **Wrong flags_extra** — MUST include CREATURE_FLAG_EXTRA_NPCBOT (0x04000000). Without it, NPCBot system ignores the creature. Correct value: 68157552.

4. **Wrong unit_flags2** — Must include MIRROR_IMAGE (16) + INSTANT_APPEAR_MODEL (32) + ALLOW_ENEMY_INTERACT (16384). Correct value: 16432.

5. **Missing appearance data** — Bots show as default Human model regardless of race. Need `creature_template_npcbot_appearance` entries for every bot.

6. **Wrong ScriptName** — Each class must have correct script: `warrior_bot`, `paladin_bot`, `hunter_bot`, `rogue_bot`, `priest_bot`, `shaman_bot`, `mage_bot`, `warlock_bot`, `druid_bot`, `sphynx_bot`, `archmage_bot`, `dreadlord_bot`, `spellbreaker_bot`, `dark_ranger_bot`, `necromancer_bot`, `sea_witch_bot`, `crypt_lord_bot`.

7. **Pet entries (70501-70545) are NOT hireable** — They're warlock/hunter pets with `class=0, race=0` in extras, `npcflag=0`, and CREATURE_FLAG_EXTRA_NPCBOT_PET flag.

8. **Reserved gaps between class ranges** (70039-70050, etc.) should NOT have entries.

9. **Deleting bots incorrectly** — Must `.npcbot delete` first, then delete from extras → appearance → equip_template → creature_template (in that order).

10. **Never manually edit characters NPCBot tables** — `characters_npcbot`, `characters_npcbot_group_member`, `characters_npcbot_transmog`, `characters_npcbot_gear_storage`. Corruption = broken bots, bug reports discarded.

---

## Race IDs

| ID | Race       |
|----|------------|
| 1  | Human      |
| 2  | Orc        |
| 3  | Dwarf      |
| 4  | Night Elf  |
| 5  | Undead     |
| 6  | Tauren     |
| 7  | Gnome      |
| 8  | Troll      |
| 10 | Blood Elf  |
| 11 | Draenei    |
