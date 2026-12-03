# Racial Language Spells (WotLK 3.3.5a)

Every character race has a primary language spell. Missing this spell = "You cannot speak that language" in chat channels.

## Quick Lookup

| Race ID | Race | Language Spell ID | Language Name |
|---------|------|-------------------|---------------|
| 1 | Human | 668 | Common |
| 2 | Orc | 669 | Orcish |
| 3 | Dwarf | 672 | Dwarven |
| 4 | Night Elf | 671 | Darnassian |
| 5 | Undead | 17737 | Gutterspeak |
| 6 | Tauren | 669 | Orcish (Horde common) |
| 7 | Gnome | 7340 | Gnomish |
| 8 | Troll | 669 | Orcish (Horde common) |
| 10 | Blood Elf | 7340 | Thalassian |
| 11 | Draenei | 7341 | Draenei |

## Faction Common Languages

- **Alliance** common: Common (668) — Humans, Dwarves, Night Elves, Gnomes, Draenei all understand each other
- **Horde** common: Orcish (669) — Orcs, Trolls, Tauren, Undead, Blood Elves all understand each other

## How Languages Work in WoW

- Language = a **spell** in the spellbook (checked client-side)
- Language = also a **skill** in character_skills (advances to 300)
- `AdvanceAllSkills()` advances the skill VALUE but does NOT grant the SPELL
- Client checks spell, not skill, for chat ability
- `HasSkill()` can return true while the language spell is missing

## Detection

```sql
-- Check if a character has their racial language spell
SELECT cs.guid, c.name, c.race, cs.spell,
  CASE c.race
    WHEN 1 THEN 668 WHEN 2 THEN 669 WHEN 3 THEN 672 WHEN 4 THEN 671
    WHEN 5 THEN 17737 WHEN 6 THEN 669 WHEN 7 THEN 7340 WHEN 8 THEN 669
    WHEN 10 THEN 7340 WHEN 11 THEN 7341
  END as required_spell
FROM characters.character_spell cs
JOIN characters.characters c ON c.guid = cs.guid
WHERE cs.spell IN (668, 669, 671, 672, 7340, 7341, 17737);
```

## Fix Missing Language

```sql
-- Add racial language spell to a specific character
INSERT IGNORE INTO characters.character_spell (guid, spell, active, disabled)
VALUES (GUID_HERE, SPELL_ID_HERE, 1, 0);
```

## Related Pitfalls

See wow-server-developer SKILL.md pitfall #22: "AdvanceAllSkills Doesn't Grant Language SPELLS"
