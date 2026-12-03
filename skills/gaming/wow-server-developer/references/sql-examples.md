# TrinityCore 3.3.5a — Comprehensive SQL Code Examples

**Databases:** `auth`, `characters`, `world`
**Connection:** `mysql -u trinity -p'change_me' -h 127.0.0.1`

---

## 1. DATABASE SCHEMA EXAMPLES

### creature_template — NPC definitions

```sql
-- Every spawned creature is an instance of a template in this table
-- Key fields: entry (unique ID), name, subname, minlevel, maxlevel,
-- faction, npcflag, speed_walk, speed_run, unit_class, type,
-- gossip_menu_id, equipment_id, ScriptName, AIName

-- Example: Create a custom NPC vendor
SET @Entry := 600000;
SET @ModelID := 27436;
SET @Name := 'Epic Vendor';
SET @Subname := 'Gear & More';
SET @NPCFLAG := 4224;  -- 128=vendor + 4096=repair

DELETE FROM `creature_template` WHERE `entry` = @Entry;
INSERT INTO `creature_template` (`entry`, `difficulty_entry_1`, `difficulty_entry_2`,
  `difficulty_entry_3`, `KillCredit1`, `KillCredit2`, `modelid1`, `modelid2`,
  `modelid3`, `modelid4`, `name`, `subname`, `IconName`, `gossip_menu_id`,
  `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`,
  `scale`, `rank`, `dmgschool`, `DamageSchool`, `BaseAttackTime`, `RangeAttackTime`,
  `BaseVariance`, `RangeVariance`, `unit_class`, `unit_flags`, `unit_flags2`,
  `dynamicflags`, `family`, `type`, `type_flags`, `lootid`, `pickpocketloot`,
  `skinloot`, `PetSpellDataId`, `VehicleId`, `mingold`, `maxgold`, `AIName`,
  `MovementType`, `HoverHeight`, `HealthModifier`, `ManaModifier`, `ArmorModifier`,
  `ExperienceModifier`, `RacialLeader`, `movementId`, `RegenHealth`,
  `mechanic_immune_mask`, `spell_school_immune_mask`, `flags_extra`,
  `ScriptName`, `VerifiedBuild`)
VALUES
(@Entry, 0, 0, 0, 0, 0, @ModelID, 0, 0, 0, @Name, @Subname, NULL, 0,
 80, 80, 0, 35, @NPCFLAG, 1, 1.14286, 1, 0, 0, 0, 2000, 2000,
 1, 1, 1, 0, 0, 0, 0, 7, 0, 0, 0, 0, 0, 0, 0, 0, '', 0, 1, 1, 1, 1, 1, 0, 0, 1, 0, 0, 0, '', 12340);
```

### item_template — Item definitions

```sql
-- Key fields: entry, class (0=consumable, 2=weapon, 4=armor), subclass,
-- name, displayid, Quality (0=gray, 1=white, 2=green, 3=blue, 4=purple, 5=orange),
-- bonding, RequiredLevel, buyprice, sellprice,
-- InventoryType (1=head, 3=shoulders, 5=chest, 6=waist, 7=legs, 8=feet,
--   9=wrist, 10=hands, 13=one-hand, 15=ranged, 16=back, 17=two-hand),
-- stat_type1, stat_value1, dmg_min1, dmg_max1, delay, spellid_1...

-- Search epic one-hand swords at max level
SELECT entry, name, Quality, ItemLevel, RequiredLevel
FROM `item_template`
WHERE class = 2        -- Weapon
  AND subclass = 7     -- One-Hand Swords
  AND Quality >= 4     -- Epic quality
  AND RequiredLevel <= 80
ORDER BY ItemLevel DESC;

-- Find all epic gems
SELECT entry, name, ItemLevel, RequiredLevel
FROM `item_template`
WHERE class = 3        -- Gem
  AND Quality = 4      -- Epic
ORDER BY ItemLevel DESC;

-- Find all items with a specific spell on use
SELECT entry, name, spellid_1, spelltrigger_1
FROM `item_template`
WHERE spellid_1 = 48161  -- Power Word: Fortitude
ORDER BY entry;
```

### quest_template — Quest definitions

```sql
-- Key fields: ID, Title, MinLevel, QuestLevel, RequiredLevel,
-- QuestFlags, SpecialFlags, PrevQuestId, NextQuestId,
-- SrcItemId, SrcItemCount, ReqItemId1-4, ReqItemCount1-4,
-- ReqCreatureOrGOId1-4, ReqCreatureOrGOCount1-4,
-- RewItemId1-4, RewItemCount1-4, RewSpell, RewMoneyMaxLevel

-- Find all quests in a specific level range for Horde
SELECT ID, Title, MinLevel, QuestLevel
FROM `quest_template` qt
WHERE qt.MinLevel >= 68 AND qt.MinLevel <= 72
ORDER BY qt.MinLevel;
```

### gameobject_template — Gameobject definitions

```sql
-- Key fields: entry, type (0=door, 1=button, 2=questgiver, 3=chest,
--   10=goober, 19=mailbox), displayId, name, IconName,
--   data0-data23 (type-specific data)

-- Find all mailboxes
SELECT entry, name, type FROM `gameobject_template` WHERE type = 19;

-- Find all questgiver gameobjects
SELECT entry, name, type FROM `gameobject_template` WHERE type = 2;
```

### gossip_menu_option — NPC dialogue options

```sql
-- Key fields: menu_id, id, option_icon, option_text, OptionBroadcastTextID,
-- option_id, npc_option_npcflag, action_menu_id, action_poi_id,
-- action_script_id, box_coded, box_money, box_text, BoxBroadcastTextID

-- Example: Karazhan NPC gossips (from TrinityCore GitHub)
DELETE FROM `gossip_menu_option` WHERE `menu_id` IN (7143, 8172);
INSERT INTO `gossip_menu_option` (`menu_id`,`id`,`option_icon`,`option_text`,
  `OptionBroadcastTextID`,`option_id`,`npc_option_npcflag`,`action_menu_id`)
VALUES
(7143, 0, 0, 'Help you with what situation?', 18420, 1, 1, 8172),
(8172, 0, 0, 'Big ones?', 18421, 1, 1, 8171);

-- Link gossip menus to NPCs
UPDATE `gossip_menu_option` SET `action_menu_id`=8167 WHERE `menu_id`=7139 AND `id`=0;
UPDATE `creature_template` SET `gossip_menu_id`=7139 WHERE `entry`=17007;
```

---

## 2. COMPLEX JOIN QUERIES

### Find all items sold by a specific vendor with names

```sql
SELECT
    ct.entry AS NPC_Entry, ct.name AS NPC_Name,
    it.entry AS Item_Entry, it.name AS Item_Name,
    it.Quality, it.ItemLevel, it.BuyPrice,
    nv.ExtendedCost
FROM `npc_vendor` nv
INNER JOIN `creature_template` ct ON nv.entry = ct.entry
INNER JOIN `item_template` it ON nv.item = it.entry
WHERE nv.entry = 600000
ORDER BY it.Quality DESC, it.ItemLevel DESC;
```

### Find which NPCs drop a specific item (loot sources)

```sql
SELECT
    ct.entry, ct.name,
    clt.ChanceOrQuestChance, clt.mincountOrRef, clt.maxcount
FROM `creature_loot_template` clt
INNER JOIN `creature_template` ct ON clt.entry = ct.entry
WHERE clt.item = 34012
ORDER BY clt.ChanceOrQuestChance DESC;
```

### Compare vendor inventories across multiple NPCs

```sql
SET @CreatureEntry1 = 1234;
SET @CreatureEntry2 = 5678;

SELECT
    ct.entry AS CreatureEntry, ct.name AS CreatureName,
    it.entry AS ItemEntry, it.name AS ItemName,
    nv.ExtendedCost
FROM `npc_vendor` nv
INNER JOIN `creature_template` ct ON nv.entry = ct.entry
INNER JOIN `item_template` it ON nv.item = it.entry
WHERE nv.entry IN (@CreatureEntry1, @CreatureEntry2)
ORDER BY ct.entry ASC, it.entry ASC;
```

### View reference loot template with item names

```sql
SET @RLTENTRY := 34012;

SELECT
    rlt.item, it.name, it.Quality, it.ItemLevel,
    rlt.ChanceOrQuestChance, rlt.groupid,
    rlt.mincountOrRef, rlt.maxcount
FROM `reference_loot_template` rlt
INNER JOIN `item_template` it ON rlt.item = it.entry
WHERE rlt.entry = @RLTENTRY
ORDER BY rlt.groupid, rlt.ChanceOrQuestChance DESC;
```

### Find all quests requiring a specific item

```sql
SELECT ID, Title, MinLevel, QuestLevel,
    RequiredItemId1, RequiredItemId2, RequiredItemId3, RequiredItemId4
FROM `quest_template`
WHERE RequiredItemId1 = 2589
   OR RequiredItemId2 = 2589
   OR RequiredItemId3 = 2589
   OR RequiredItemId4 = 2589;
```

### Find all quests rewarding a specific item

```sql
SELECT ID, Title, MinLevel, QuestLevel,
    RewardItemId1, RewardItemId2, RewardItemId3, RewardItemId4
FROM `quest_template`
WHERE RewardItemId1 = 44732
   OR RewardItemId2 = 44732
   OR RewardItemId3 = 44732
   OR RewardItemId4 = 44732;
```

### Find creatures that are quest objectives (kill credit)

```sql
SELECT ID, Title, MinLevel
FROM `quest_template`
WHERE RequiredNpcOrGo1 = 19307
   OR RequiredNpcOrGo2 = 19307
   OR RequiredNpcOrGo3 = 19307
   OR RequiredNpcOrGo4 = 19307;
```

---

## 3. COMMON UPDATE/INSERT PATTERNS

### Add loot to a creature

```sql
DELETE FROM `creature_loot_template` WHERE `item` = 25406;
INSERT INTO `creature_loot_template`
  (`entry`, `item`, `ChanceOrQuestChance`, `lootmode`, `groupid`,
   `mincountOrRef`, `maxcount`, `lootcondition`, `condition_value1`, `condition_value2`)
VALUES
  (19546, 25406, 24, 1, 0, 1, 1, 0, 0, 0);
```

### Full boss loot setup (Ingvar the Plunderer - Normal)

```sql
DELETE FROM `creature_loot_template` WHERE `entry` = 23954;
DELETE FROM `reference_loot_template` WHERE `entry` IN (14002, 14003);

INSERT INTO `creature_loot_template`
  (`entry`, `item`, `ChanceOrQuestChance`, `groupid`, `mincountOrRef`, `maxcount`,
   `lootcondition`, `condition_value1`, `condition_value2`)
VALUES
(23954, 35576, 0,  1, 1,       1, 0, 0, 0),  -- Ingvar's Monolithic Cleaver
(23954, 35577, 0,  1, 1,       1, 0, 0, 0),  -- Holistic Patchwork Breeches
(23954, 35578, 0,  1, 1,       1, 0, 0, 0),  -- Overlaid Chain Spaulders
(23954, 14002, 100, 0, -14002, 1, 0, 0, 0),  -- referenced quest item
(23954, 33470, 4,  0, 1,       7, 0, 0, 0),  -- Frostweave Cloth
(23954, 43228, 100, 0, 1,      1, 0, 0, 0);  -- Stone Keeper's Shard
```

### Spawn a creature in the world

```sql
-- Valid guid range for 3.3.5: 1-250000
DELETE FROM `creature` WHERE `guid` = 91235 AND `id` = 19307;
INSERT INTO `creature`
  (`guid`, `id`, `map`, `zoneId`, `areaId`, `spawnMask`, `phaseMask`,
   `modelid`, `equipment_id`, `position_x`, `position_y`, `position_z`,
   `orientation`, `spawntimesecs`, `wander_distance`, `currentwaypoint`,
   `curhealth`, `curmana`, `MovementType`, `npcflag`, `unit_flags`,
   `dynamicflags`, `ScriptName`, `VerifiedBuild`)
VALUES
  (91235, 19307, 571, 0, 0, 3, 1, 0, 0,
   5804.34, 625.82, 647.77, 3.89,
   7200, 5, 0, 30004, 0, 1, 0, 0, 0, '', 0);
```

### Make NPC sell all items of a specific ilvl/type (bulk vendor)

```sql
SET @Entry := 60046;
INSERT INTO `npc_vendor` (`entry`, `slot`, `item`, `maxcount`, `incrtime`, `ExtendedCost`)
SELECT @Entry, 0, entry, 0, 0, 0
FROM `item_template`
WHERE ItemLevel = 219
  AND InventoryType = 1    -- Head
  AND class = 4            -- Armor
  AND subclass = 1;        -- Cloth
```

### Copy item display from one item to another

```sql
SET @myItem := 96000;
SET @copyItem := 'Hearthstone';

UPDATE `item_template`
SET displayid = (SELECT displayid FROM `item_template` WHERE name LIKE @copyItem)
WHERE entry = @myItem;
```

### Remove all trainer spell costs (fun server)
```sql
UPDATE `npc_trainer` SET `spellcost` = 0;
UPDATE `item_template` SET `buycost` = 0;
```

### Unlock all flight paths for all characters
```sql
-- taximask is 14 space-separated uint32s (448 bits). All-ones = all nodes unlocked.
UPDATE characters SET taximask = '4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 ';

-- Trigger for new characters (BEFORE INSERT so TC's initial INSERT picks it up)
DELIMITER //
CREATE TRIGGER auto_all_flight_paths BEFORE INSERT ON characters FOR EACH ROW
BEGIN
    SET NEW.taximask = '4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 ';
END//
DELIMITER ;
```

### Make riding skills free
```sql
-- trainer_spell stores riding costs. ReqSkillLine 762 = Riding.
-- SpellIDs: 33388=Apprentice(20), 33391=Journeyman(40), 34090=Artisan(60),
--           34091=Master(70), 54197=ColdWeather(77), 40120=SwiftFlightForm(Druid,71)
UPDATE trainer_spell SET MoneyCost = 0 WHERE ReqSkillLine = 762;
```

### Set universal starting location

```sql
SET @map := 0;           -- Eastern Kingdoms
SET @zone := 12;         -- Elwynn Forest
SET @pos_x := -8949.95;
SET @pos_y := -132.493;
SET @pos_z := 83.5312;
SET @orient := 0;

UPDATE `playercreateinfo`
SET map = @map, zone = @zone,
    position_x = @pos_x, position_y = @pos_y,
    position_z = @pos_z, orientation = @orient
WHERE race >= 1 AND race <= 11;
```

### Play sound on quest accept

```sql
SET @Sound := 1234;
SET @Start := 5555;
SET @Quest := 25;

INSERT INTO `quest_start_scripts` (`id`, `delay`, `command`, `datalong`, `datalong2`, `dataint`, `x`, `y`, `z`, `o`)
VALUES (@Start, 1, 16, @Sound, 1, 0, 0, 0, 0, 0);

UPDATE `quest_template` SET `startscript` = @Start WHERE `ID` = @Quest;
```

### Disable a spell in a specific zone

```sql
SET @spellID := 1234;
SET @zoneID := 5555;

INSERT INTO `disables` (`sourceType`, `entry`, `flags`, `params_0`, `params_1`, `comment`)
VALUES (3, @spellID, 49, 0, @zoneID, 'Spell disabled in zone');
```

---

## 4. CHARACTER DATABASE QUERIES

### Find all items in a character's inventory

```sql
SELECT
    ci.guid AS char_guid, c.name AS char_name,
    ci.slot, ci.bag,
    ii.itemEntry AS item_id, it.name AS item_name, it.Quality
FROM `character_inventory` ci
INNER JOIN `item_instance` ii ON ci.item = ii.guid
INNER JOIN `item_template` it ON ii.itemEntry = it.entry
INNER JOIN `characters` c ON ci.guid = c.guid
WHERE c.name = 'PlayerName'
ORDER BY ci.slot;
```

### Find equipped epic items for a character

```sql
SELECT
    c.name, it.name AS item_name, it.Quality, it.ItemLevel, ci.slot
FROM `character_inventory` ci
JOIN `characters` c ON ci.guid = c.guid
JOIN `item_instance` ii ON ci.item = ii.guid
JOIN `item_template` it ON ii.itemEntry = it.entry
WHERE c.name = 'PlayerName'
  AND ci.slot < 19           -- Equipped slots (0-18)
  AND it.Quality >= 4        -- Epic
ORDER BY ci.slot;
```

### Character mail with items

```sql
SELECT
    cm.id AS mail_id, cm.sender, cm.receiver,
    cm.subject, cm.body, cm.money, cm.cod, cm.has_items,
    mi.item_guid, it.name AS attached_item
FROM `character_mail` cm
LEFT JOIN `mail_items` mi ON cm.id = mi.mail_id
LEFT JOIN `item_instance` ii ON mi.item_guid = ii.guid
LEFT JOIN `item_template` it ON ii.itemEntry = it.entry
WHERE cm.receiver = (SELECT guid FROM `characters` WHERE name = 'PlayerName')
ORDER BY cm.deliver_time DESC;
```

### Guild roster

```sql
SELECT
    g.name AS guild_name, g.leaderguid,
    c.name AS member_name, gm.rank,
    gm.pnote AS public_note, gm.offnote AS officer_note
FROM `guild` g
JOIN `guild_member` gm ON g.guildid = gm.guildid
JOIN `characters` c ON gm.guid = c.guid
WHERE g.name = 'GuildName'
ORDER BY gm.rank, c.name;
```

### Guild bank contents

```sql
SELECT
    g.name AS guild_name, gbi.TabId, gbi.SlotId,
    ii.itemEntry, it.name AS item_name, it.Quality
FROM `guild_bank_item` gbi
JOIN `guild` g ON gbi.guildid = g.guildid
JOIN `item_instance` ii ON gbi.item_guid = ii.guid
JOIN `item_template` it ON ii.itemEntry = it.entry
WHERE g.guildid = 1
ORDER BY gbi.TabId, gbi.SlotId;
```

### Character quest log

```sql
SELECT
    c.name, cq.quest AS quest_id, qt.Title, cq.status, cq.timer
FROM `character_queststatus` cq
JOIN `characters` c ON cq.guid = c.guid
JOIN `quest_template` qt ON cq.quest = qt.ID
WHERE c.name = 'PlayerName'
  AND cq.status = 1  -- In progress
ORDER BY qt.MinLevel;
```

### Orphaned inventory items (data integrity check)

```sql
-- Items in inventory without item_instance
SELECT ci.item AS item_guid, ci.guid AS char_guid
FROM `character_inventory` ci
WHERE ci.item NOT IN (SELECT guid FROM `item_instance`);

-- Mismatched owners
SELECT
    item.guid AS item_guid, item.itemEntry AS item,
    item.owner_guid AS item_owner, slot.guid AS slot_owner
FROM `item_instance` item
INNER JOIN `character_inventory` slot ON item.guid = slot.item
WHERE slot.guid <> item.owner_guid;
```

---

## 5. AUTH DATABASE QUERIES

### Account management

```sql
SELECT
    a.id, a.username, a.email, a.expansion,
    aa.gmlevel, a.last_ip
FROM `account` a
LEFT JOIN `account_access` aa ON a.id = aa.id
ORDER BY a.id;
```

### Ban an account

```sql
INSERT INTO `account_banned` (`id`, `bandate`, `unbandate`, `bannedby`, `banreason`, `active`)
VALUES (1, UNIX_TIMESTAMP(), UNIX_TIMESTAMP() + 86400, 'Admin', 'Cheating', 1);
-- unbandate = bandate means permanent ban
```

### Check active bans

```sql
SELECT
    a.username, ab.bandate,
    FROM_UNIXTIME(ab.bandate) AS ban_date,
    FROM_UNIXTIME(ab.unbandate) AS unban_date,
    ab.bannedby, ab.banreason,
    CASE WHEN ab.bandate = ab.unbandate THEN 'PERMANENT' ELSE 'TEMPORARY' END AS ban_type
FROM `account_banned` ab
JOIN `account` a ON ab.id = a.id
WHERE ab.active = 1;
```

### IP bans

```sql
-- Ban an IP
INSERT INTO `ip_banned` (`ip`, `bandate`, `unbandate`, `bannedby`, `banreason`)
VALUES ('203.0.113.50', UNIX_TIMESTAMP(), UNIX_TIMESTAMP() + 604800, 'Admin', 'Repeated violations');

-- View active IP bans
SELECT ip, FROM_UNIXTIME(bandate) AS banned, FROM_UNIXTIME(unbandate) AS expires,
       bannedby, banreason
FROM `ip_banned`
WHERE unbandate > UNIX_TIMESTAMP();
```

### RBAC Permissions

```sql
-- Grant GM level (simple method)
INSERT INTO `account_access` (`id`, `gmlevel`, `RealmID`)
VALUES (1, 3, -1);  -- GM level 3 on all realms (-1)

-- View all GM accounts
SELECT a.id, a.username, aa.gmlevel, aa.RealmID
FROM `account_access` aa
JOIN `account` a ON aa.id = a.id
WHERE aa.gmlevel > 0;

-- Grant specific permission
INSERT INTO `rbac_account_permissions` (`accountId`, `permissionId`, `granted`, `realmId`)
VALUES (1, 192, 1, -1);

-- View all permissions for an account
SELECT
    a.username, rap.permissionId,
    rp.name AS permission_name, rap.granted, rap.realmId
FROM `rbac_account_permissions` rap
JOIN `account` a ON rap.accountId = a.id
JOIN `rbac_permissions` rp ON rap.permissionId = rp.id
WHERE rap.accountId = 1;
```

### Realm information

```sql
SELECT
    r.id, r.name, r.address, r.port, r.population,
    rc.numchars AS character_count
FROM `realmlist` r
LEFT JOIN `realmcharacters` rc ON r.id = rc.realmid;
```

---

## 6. ANALYTICS & DEBUGGING

### Server population statistics

```sql
-- Characters per level distribution
SELECT level, COUNT(*) AS count FROM `characters` GROUP BY level ORDER BY level;

-- Characters per race
SELECT
    CASE race
        WHEN 1 THEN 'Human' WHEN 2 THEN 'Orc' WHEN 3 THEN 'Dwarf'
        WHEN 4 THEN 'Night Elf' WHEN 5 THEN 'Undead' WHEN 6 THEN 'Tauren'
        WHEN 7 THEN 'Gnome' WHEN 8 THEN 'Troll'
        WHEN 10 THEN 'Blood Elf' WHEN 11 THEN 'Draenei'
    END AS race_name, COUNT(*) AS count
FROM `characters` GROUP BY race ORDER BY count DESC;

-- Characters per class
SELECT
    CASE class
        WHEN 1 THEN 'Warrior' WHEN 2 THEN 'Paladin' WHEN 3 THEN 'Hunter'
        WHEN 4 THEN 'Rogue' WHEN 5 THEN 'Priest' WHEN 6 THEN 'Death Knight'
        WHEN 7 THEN 'Shaman' WHEN 8 THEN 'Mage'
        WHEN 9 THEN 'Warlock' WHEN 11 THEN 'Druid'
    END AS class_name, COUNT(*) AS count
FROM `characters` GROUP BY class ORDER BY count DESC;
```

### Find character by name with full details

```sql
SELECT
    c.guid, c.name, c.race, c.class, c.level,
    c.money / 10000 AS gold, c.online,
    g.name AS guild_name, aa.gmlevel,
    FROM_UNIXTIME(c.logout_time) AS last_logout
FROM `characters` c
LEFT JOIN `guild_member` gm ON c.guid = gm.guid
LEFT JOIN `guild` g ON gm.guildid = g.guildid
LEFT JOIN `account_access` aa ON c.account = aa.id
WHERE c.name LIKE '%SearchTerm%';
```

### Debug: NPC with missing gossip

```sql
SELECT ct.entry, ct.name, ct.gossip_menu_id
FROM `creature_template` ct
WHERE ct.gossip_menu_id > 0
  AND ct.gossip_menu_id NOT IN (SELECT DISTINCT entry FROM `gossip_menu`)
LIMIT 50;
```

### Debug: Creatures with missing loot templates

```sql
SELECT ct.entry, ct.name, ct.lootid
FROM `creature_template` ct
WHERE ct.lootid > 0
  AND ct.lootid NOT IN (SELECT DISTINCT entry FROM `creature_loot_template`)
LIMIT 50;
```

### Database cleanup

```sql
-- Expired IP bans
DELETE FROM `ip_banned`
WHERE unbandate <> bandate AND unbandate <= UNIX_TIMESTAMP();

-- Deactivate expired account bans
UPDATE `account_banned` SET `active` = 0
WHERE unbandate <> bandate AND unbandate <= UNIX_TIMESTAMP();

-- Offline characters not logged in for 90+ days
SELECT guid, name, level, FROM_UNIXTIME(logout_time) AS last_seen
FROM `characters`
WHERE online = 0
  AND logout_time < UNIX_TIMESTAMP() - (90 * 86400)
ORDER BY logout_time ASC;
```

---

## 7. SmartAI PATTERNS

### NPC with SmartAI gossip interaction

```sql
UPDATE `creature_template` SET `AIName` = 'SmartAI' WHERE `entry` = 10445;

DELETE FROM `smart_scripts` WHERE `entryorguid` = 10445 AND `source_type` = 0;
INSERT INTO `smart_scripts` (`entryorguid`, `source_type`, `id`, `link`,
  `event_type`, `event_phase_mask`, `event_chance`, `event_flags`,
  `event_param1`, `event_param2`, `event_param3`, `event_param4`,
  `action_type`, `action_param1`, `action_param2`, `action_param3`,
  `action_param4`, `action_param5`, `action_param6`,
  `target_type`, `target_param1`, `target_param2`, `target_param3`,
  `target_x`, `target_y`, `target_z`, `target_o`, `comment`)
VALUES
(10445, 0, 0, 0, 11, 0, 100, 0, 0, 0, 0, 0,
 1, 0, 0, 0, 0, 0, 0,
 1, 0, 0, 0, 0, 0, 0, 0, 'NPC - On Spawn - Say Line 0');
```

### Pickpocketing loot

```sql
DELETE FROM `pickpocketing_loot_template` WHERE `entry` = 6846;
INSERT INTO `pickpocketing_loot_template`
  (`entry`, `item`, `ChanceOrRef`, `QuestChanceOrGroup`,
   `mincount`, `maxcount`, `freeforall`, `lootcondition`,
   `condition_value1`, `condition_value2`)
VALUES
  (6846, 7675, 0, 100, 1, 1, 0, 0, 0, 0);
```

---

## SQL GUIDELINES (from TrinityCore)

- **Prefer UPDATE over DELETE+INSERT** — only changes what's needed
- **Don't use database name prefix** — use `creature` not `world`.`creature`
- **Don't quote numbers** — use `91235` not `'91235'`
- **Valid guid ranges (3.3.5):** creature 1-250000, gameobject 1-200000
- **gossip_menu.MenuID:** smallint max 65535 — use separate ID if NPC entry > 65535
- **npc_text:** text0_0/text0_1 must be non-empty for greeting to show
