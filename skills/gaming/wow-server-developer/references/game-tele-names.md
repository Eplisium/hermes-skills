# game_tele Name Quick Reference

Finding the right `game_tele` name for a destination is the hardest part — names are PascalCase, no spaces, and sometimes differ from zone names. This reference maps common teleporter labels to their exact `game_tele` names.

## Common Name Gotchas

| Teleporter Label | game_tele Name | Notes |
|---|---|---|
| Ironforge | `TheGreatForge` | Not "Ironforge" — that doesn't exist |
| The Exodar | `TheExodar` | Has "The" prefix |
| Howling Fjord | `Valgarde` | Entry point city, not zone name |
| Dragonblight | `WyrmrestTemple` | Hub, not zone name |
| Grizzly Hills | `AmberpineLodge` | Alliance hub |
| Zul'Drak | `Zul'Drak` | Has apostrophe — use LIKE query |
| Icecrown (zone) | `Icecrown` | Works directly |
| Argent Tournament | `ArgentTournament` | |
| Blade's Edge Mountains | `BladesEdgeMountains` | No apostrophe |
| Shadowmoon Valley | `ShadowmoonVillage` | Village, not valley |
| Hinterlands | `TheHinterlands` | Has "The" prefix |
| Loch Modan | `TheLoch` | |
| Un'Goro Crater | `UnGoroCrater` | No apostrophe |
| Ahn'kahet | `AhnKahet` | No apostrophe |
| Drak'Tharon Keep | `DrakTharonKeep` | No apostrophe |
| Forge of Souls | `TheFrozenHalls` | Area name, not dungeon name |
| Scarlet Monastery | `OldScarletMonastery` | Map 44 (outdoor entrance) |
| Dire Maul | `DireMaulEast` | One wing; also `DireMaulNorth`, `DireMaulWest` |
| Magisters' Terrace | `MagistersTerrace` | No apostrophe |
| Gruul's Lair | `GruulsLair` | No apostrophe |
| Magtheridon's Lair | `MagtheridonsLair` | No apostrophe |
| Onyxia's Lair | `OnyxiasLair` | No apostrophe |
| Tempest Keep (raid) | `TheEye` | TheEye is TK raid interior |
| Ruins of Lordaeron | `RuinsOfLordaeron` | PvP arena area |
| Nagrand Arena | `TheRingOfTrials` | |
| Blade's Edge Arena | `CircleOfBloodArena` | |

## Not in game_tele (keep manual coordinates)

These BG/PvP destinations don't exist in `game_tele`:
- Dalaran Sewers
- Strand of the Ancients
- Isle of Conquest

## Querying Apostrophe Names

```bash
# Use LIKE for names with apostrophes
mysql ... -e "SELECT name, map, position_x, position_y, position_z FROM game_tele WHERE name LIKE 'Zul%Drak';"
```
