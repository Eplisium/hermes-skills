# Flight Paths & Riding — Database Reference

## Taxi Mask (Flight Path Discovery)

**Table:** `characters.characters` → `taximask` column (TEXT, NOT NULL)

The taximask is a bitmask stored as **space-separated decimal uint32 values** (not a BLOB). Each bit represents whether the character has discovered that taxi node.

### Format

```
<uint32_0> <uint32_1> ... <uint32_13>
```

- 14 × uint32 values = 448 bits total
- Bit N is set: `values[N/32] & (1 << (N % 32))`
- WotLK 3.3.5a has ~380-395 taxi nodes — 448 bits covers them all
- Setting bits for non-existent nodes is harmless (TC ignores them)

### Example (existing character with some flight paths)

```
2 0 0 8 0 0 1048576 0 0 0 0 0 0 0
```

### Unlock ALL flight paths

```sql
UPDATE characters SET taximask = '4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 ';
```

`4294967295` = `0xFFFFFFFF` = all 32 bits set.

### Auto-unlock for new characters (MySQL trigger)

```sql
DELIMITER //
CREATE TRIGGER auto_all_flight_paths
BEFORE INSERT ON characters
FOR EACH ROW
BEGIN
    SET NEW.taximask = '4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 4294967295 ';
END//
DELIMITER ;
```

Uses BEFORE INSERT (not AFTER) so the value is set before the row is written — avoids an extra UPDATE.

**Requires relog** — TrinityCore loads taximask from DB when the player logs in. Online players won't see changes until they relog.

**Pitfall:** No Eluna API exposes `SetTaxiMask()` or equivalent. Database + trigger is the only reliable approach.

---

## Riding & Flying Skills

**Table:** `world.trainer_spell` (NOT `npc_trainer` — that table doesn't exist in TC 3.3.5a)

TrinityCore 3.3.5a loads trainer data from `trainer_spell` in the world database. The `npc_trainer` table is used by AzerothCore/CMaNGOS but NOT TrinityCore.

### Riding Skill Line

`ReqSkillLine = 762` = Riding (all ranks)

### All Riding/Flying Spells

| SpellID | Name | Default Cost | ReqLevel | ReqSkillRank |
|---------|------|-------------|----------|-------------|
| 33388 | Apprentice Riding (60% ground) | 40s | 20 | 0 |
| 33391 | Journeyman Riding (100% ground) | 50g | 40 | 75 |
| 34090 | Artisan Riding (150% flying) | 250g | 60 | 150 |
| 34091 | Master Riding (310% flying) | 5000g | 70 | 225 |
| 40120 | Swift Flight Form (Druid) | 200g | 71 | 300 |
| 54197 | Cold Weather Flying (Northrend) | 1000g | 77 | 225 |

### Make All Riding/Flying Free

```sql
UPDATE trainer_spell SET MoneyCost = 0 WHERE ReqSkillLine = 762;
```

**No restart required** — trainer data is read from the database live on each NPC interaction.

### Trainer IDs (TrainerId column)

Different TrainerIds correspond to different NPC trainer entries in `creature_default_trainer`. Multiple TrainerIds can have the same spells (different NPCs teach the same skills). Key TrainerIds for riding:

- TrainerId 36 = Dalaran flying trainer (has Cold Weather Flying + all ranks)
- TrainerIds 35, 37-46 = Various regional riding trainers (Apprentice + Journeyman only)
- TrainerId 33 = Druid trainer (Swift Flight Form)

---

## Key Differences: TrinityCore vs AzerothCore

| Feature | TrinityCore 3.3.5a | AzerothCore |
|---------|-------------------|-------------|
| Trainer data table | `trainer_spell` | `npc_trainer` |
| Taxi mask storage | TEXT (space-separated uint32s) | Similar but verify |
| `npc_trainer` table | Does NOT exist | Primary trainer table |
