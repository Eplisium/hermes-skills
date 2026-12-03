# SQL Dump Inspection Without Importing

Quick Python patterns for inspecting WoW database dump (.sql) files without restoring them to a live DB.

## Extract Character List from characters table

```python
import re

with open('characters.sql') as f:
    content = f.read()

m = re.search(r"INSERT INTO `characters` VALUES\s*\n(.+?);", content, re.DOTALL)
if m:
    tuples = re.findall(r"\((\d+),(\d+),'([^']+)',(\d+),(\d+),(\d+),(\d+)", m.group(1))
    races = {1:'Human',2:'Orc',3:'Dwarf',4:'NightElf',5:'Undead',6:'Tauren',7:'Gnome',8:'Troll',10:'BloodElf',11:'Draenei'}
    classes = {1:'Warrior',2:'Paladin',3:'Hunter',4:'Rogue',5:'Priest',6:'DeathKnight',7:'Shaman',8:'Mage',9:'Warlock',11:'Druid'}
    for t in tuples:
        cid, acct, name, race, cls, gender, level = t
        print(f'{name} | Lv{level} {races.get(int(race),race)} {classes.get(int(cls),cls)} | Acct {acct}')
```

## List Tables with Data

```bash
grep -c "^INSERT INTO" file.sql          # total insert statements
grep "^INSERT INTO" file.sql | sed 's/VALUES.*//' | sort  # table names
```

## Check Table Structure

```bash
grep "^CREATE TABLE\|^-- Table structure" file.sql
```

## List All Entries in a Specific Table

```bash
grep "INSERT INTO \`table_name\`" file.sql | head -5
```

## Pitfalls

- Character fields are positional — `characters` table schema: `(id, account, name, race, class, gender, level, ...)`. The regex pattern `(\d+),(\d+),'([^']+)',(\d+),(\d+),(\d+),(\d+)` matches the first 7 fields. Adjust if the core version changes the schema.
- Race/class IDs are enum values — the maps above are for WotLK 3.3.5a. Cata adds Goblin (9) and Worgen (22).
- NPCBot tables (`characters_npcbot*`) only exist on AzerothCore forks with the npcbot module.
- Use `tar -tzvf` to inspect tarball contents before extracting — saves time with large backups.
