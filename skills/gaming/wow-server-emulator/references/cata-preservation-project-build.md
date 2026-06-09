# Cataclysm Preservation Project — Local Build Notes

## Project Location

```
/home/rue/cata-trinitycore/
```

Size: ~6.2 GB (source + build artifacts)

## Source

- **Fork:** [The-Cataclysm-Preservation-Project/TrinityCore](https://github.com/The-Cataclysm-Preservation-Project/TrinityCore)
- **Branch:** `master` (4.3.4 original Cataclysm)
- **Latest commit checked:** `9156f66 Core/Spells: cancel player casts on movement (#469)`

## Build Status (as of 2026-06-02)

| Component | Status | Path |
|-----------|--------|------|
| authserver | ✅ Built | `build/src/server/authserver/authserver` (876KB ELF) |
| libgame.so | ✅ Built | `build/src/server/game/libgame.so` (shared library) |
| worldserver | ❌ Not built | `build/src/server/worldserver/` exists (CMakeFiles + Makefile) but no binary |

**Build was interrupted** after compiling authserver and libgame.so. worldserver still needs to be compiled.

## Resume Build

```bash
cd /home/rue/cata-trinitycore/build
make -j$(nproc)
```

## Build Dependencies (Ubuntu/Debian)

```bash
sudo apt install build-essential cmake git libmysqlclient-dev libssl-dev libboost-all-dev
```

## Key Differences from Mainline TrinityCore

- **4.3.4 original Cataclysm** — not 4.4.2 Cataclysm Classic
- Community-maintained with Cata-specific fixes and improvements
- Uses same TDB database format as mainline TrinityCore
- Same CMake build system

## Next Steps After Build Completes

1. Set up MySQL databases (auth, characters, world)
2. Import TDB or use auto-updater
3. Extract DBC/Maps from 4.3.4 client (build 15595)
4. Configure `worldserver.conf` and `authserver.conf`
5. Patch client `realmlist.wtf` to point to server

## Client Version Required

- **4.3.4** (build 15595) — original Cataclysm client
- NOT 4.4.2 Cataclysm Classic client (different build)
