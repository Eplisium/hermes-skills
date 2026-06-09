# TrinityCore 3.3.5a — Stripped/Modified Client Startup Crash Fix

## Symptom

Worldserver starts, applies all SQL updates successfully, then exits with:

```
Map file './maps/0004331.map' does not exist!
Please place MAP-files (*.map) in the appropriate directory (./maps/),
or correct the DataDir setting in your worldserver.conf file.
Unable to load critical files - server shutting down !!!
```

(or similar — the offending map ID varies: `0004031.map`, `0004231.map`, etc.)

## Cause

`World.cpp` (~line 1631) hard-codes a `MapManager::ExistMapAndVMap` check on 8
racial starting zones:

```cpp
if (!MapManager::ExistMapAndVMap(0, -6240.32f, 331.033f)
    || !MapManager::ExistMapAndVMap(0, -8949.95f, -132.493f)
    || !MapManager::ExistMapAndVMap(1, -618.518f, -4251.67f)
    || !MapManager::ExistMapAndVMap(0, 1676.35f, 1677.45f)
    || !MapManager::ExistMapAndVMap(1, 10311.3f, 832.463f)
    || !MapManager::ExistMapAndVMap(1, -2917.58f, -257.98f)
    || (m_int_configs[CONFIG_EXPANSION] && (
        !MapManager::ExistMapAndVMap(530, 10349.6f, -6357.29f) ||
        !MapManager::ExistMapAndVMap(530, -3961.64f, -13931.2f))))
{
    TC_LOG_FATAL("server.loading", "Unable to load critical files - server shutting down !!!");
    exit(1);
}
```

Modified clients (ChromieCraft, some repacks, custom clients) ship without
unused map tiles. The check finds a missing tile in a racial starting area,
fails one of the `ExistMapAndVMap` calls, and `exit(1)`s the whole server.

## Fix — patch the check to warn instead of crash

Replace the block in `src/server/game/World/World.cpp` with:

```cpp
    ///- Check the existence of the map files for all races' startup areas.
    ///   Patch: warn instead of crash on missing map tiles.
    ///   Modified clients (ChromieCraft, etc.) strip unused map data.
    bool missingCriticalMap = false;
    if (!MapManager::ExistMapAndVMap(0, -6240.32f, 331.033f))    missingCriticalMap = true;
    if (!MapManager::ExistMapAndVMap(0, -8949.95f, -132.493f))   missingCriticalMap = true;
    if (!MapManager::ExistMapAndVMap(1, -618.518f, -4251.67f))   missingCriticalMap = true;
    if (!MapManager::ExistMapAndVMap(0, 1676.35f, 1677.45f))     missingCriticalMap = true;
    if (!MapManager::ExistMapAndVMap(1, 10311.3f, 832.463f))     missingCriticalMap = true;
    if (!MapManager::ExistMapAndVMap(1, -2917.58f, -257.98f))    missingCriticalMap = true;
    if (m_int_configs[CONFIG_EXPANSION] &&
        (!MapManager::ExistMapAndVMap(530, 10349.6f, -6357.29f) ||
         !MapManager::ExistMapAndVMap(530, -3961.64f, -13931.2f)))
        missingCriticalMap = true;

    if (missingCriticalMap)
    {
        TC_LOG_WARN("server.loading", "Some map tiles for starting zones are missing in this client. Server will continue, but characters created in those zones may have issues. This is expected with ChromieCraft or other modified clients.");
    }
```

Then rebuild just the worldserver target:

```bash
cd <build-dir>
make worldserver -j$(nproc) && make install
```

(~30 seconds for an incremental rebuild.)

## Expected behavior after fix

- Worldserver starts successfully with `TC> ` prompt.
- Characters created in zones backed by stripped tiles will fail to load
  (server returns "Map 0 could not be created"). Recommend creating characters
  in zones whose tiles are intact (try a capital city: Stormwind / Orgrimmar).
- All other content (questing, instances with intact tiles, battlegrounds,
  auction house, mail) works normally.
- The check fires only once at startup; missing tiles for content zones
  encountered later are warned but do not crash the server.

## Which clients trigger this

Confirmed:
- ChromieCraft 3.3.5a repack (modified, ships without unused tiles)

Likely:
- Any custom client that has been trimmed (most repacks are fine; only the
  few with custom DBC/tile modifications)
- Warmane-like clients with custom data

Not triggered by:
- Vanilla 3.3.5a clients (e.g. from a clean `Wow.exe` install)
- Standard TDB-matched clients

## Quick diagnostic

```bash
# From a MySQL shell on the world DB, check what maps are referenced:
SELECT 'creature' tbl, COUNT(*) refs FROM creature WHERE map=4331
UNION ALL SELECT 'gameobject', COUNT(*) FROM gameobject WHERE map=4331
UNION ALL SELECT 'instance_template', COUNT(*) FROM instance_template WHERE map=4331;
```

If zero references in DB, the missing map tile is purely cosmetic in TDB
(likely a Map.dbc entry pointing at an unused zone) — safe to apply the patch.

If non-zero, the tile is required for content — extract a complete client
instead, or use the official 3.3.5a client.

## Reverting

The patch only changes a single block in `World.cpp`. To revert, replace the
patched block with the original from upstream TrinityCore 3.3.5 (commit
`c161133` as of June 2026) and rebuild.
