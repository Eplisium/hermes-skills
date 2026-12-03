# TrinityCore 3.3.5a (WotLK) Build Notes — Eluna Fork

Verified build recipe for `ElunaLuaEngine/ElunaTrinityWotlk` on **WSL2 Ubuntu 24.04** (May 2026).

## Source

- **Fork:** [ElunaLuaEngine/ElunaTrinityWotlk](https://github.com/ElunaLuaEngine/ElunaTrinityWotlk)
- **Branch:** `master` (only branch — corresponds to 3.3.5a build 12340)
- **Eluna submodule:** `src/server/game/LuaEngine` → [ElunaLuaEngine/Eluna](https://github.com/ElunaLuaEngine/Eluna)
- **Latest commit checked:** `c161133 Merge TrinityCore 3.3.5 to ElunaTrinityWotlk [skip ci]`

Note: there is also a `master` branch on the unrelated `ElunaLuaEngine/ElunaTrinityCore` repo (master = 11.1.7 retail) — **wrong repo** for 3.3.5a. Use `ElunaTrinityWotlk`.

## Layout (proven working)

```
~/wow-servers/myrealm/
├── source/tc/         # ElunaTrinityWotlk source (with Eluna submodule)
├── build/             # CMake build dir + FindMySQL.cmake shim
├── bin/               # authserver, worldserver, mapextractor, vmap4extractor, vmap4assembler, mmaps_generator, lua_scripts/
├── data/              # dbc/, maps/, vmaps/, mmaps/
├── etc/               # authserver.conf, worldserver.conf
├── logs/              # build.log, authserver.log, worldserver.log, vmap-*.log
├── tdb/               # TDB_full_world_335.25101_2025_10_21.sql
└── Server.log, Auth.log, Eluna.log, GM.log, DBErrors.log  # TC writes these in cwd
```

## Build Recipe

### Dependencies (Ubuntu 24.04)

```bash
# NOTE: default mariadb install on a fresh Ubuntu 24.04 may be broken (mariadb-common
# post-install script fails). If apt fails with "update-alternatives: error: alternative
# path /etc/mysql/mariadb.cnf doesn't exist", purge and reinstall:
sudo apt-get purge -y 'mariadb-*' 'mysql-*'
# move the old state aside (delete it later, once the new install works)
sudo mv /var/lib/mysql /var/lib/mysql.old; sudo mv /etc/mysql /etc/mysql.old
sudo apt-get install -y mariadb-server mariadb-client libmariadb-dev libssl-dev
```

### MariaDB (no CMake config ships!)

`libmariadb-dev` does NOT provide a `MySQLConfig.cmake`, so CMake's `find_package(MySQL)` fails silently with "The link interface of target mysql contains MySQL::MySQL but the target was not found." Fix: drop a shim into your build dir and add `-DCMAKE_MODULE_PATH=<build>`.

```cmake
# build/FindMySQL.cmake
if(NOT MYSQL_FOUND)
  find_program(MARIADB_CONFIG mariadb_config HINTS /usr/bin /usr/local/bin REQUIRED)
  execute_process(COMMAND ${MARIADB_CONFIG} --include OUTPUT_VARIABLE MYSQL_INCLUDE_DIRS OUTPUT_STRIP_TRAILING_WHITESPACE)
  execute_process(COMMAND ${MARIADB_CONFIG} --libs    OUTPUT_VARIABLE MYSQL_LIBRARIES   OUTPUT_STRIP_TRAILING_WHITESPACE)
  execute_process(COMMAND ${MARIADB_CONFIG} --version OUTPUT_VARIABLE MYSQL_VERSION_STRING OUTPUT_STRIP_TRAILING_WHITESPACE)
  string(REPLACE "-I" "" MYSQL_INCLUDE_DIRS_CLEAN "${MYSQL_INCLUDE_DIRS}")
  separate_arguments(MYSQL_INCLUDE_DIRS_CLEAN UNIX_COMMAND "${MYSQL_INCLUDE_DIRS_CLEAN}")
  find_library(MYSQL_LIBRARY NAMES mariadb REQUIRED)
  set(MYSQL_FOUND TRUE)
  if(NOT TARGET MySQL::MySQL)
    add_library(MySQL::MySQL UNKNOWN IMPORTED)
    set_target_properties(MySQL::MySQL PROPERTIES
      IMPORTED_LOCATION "${MYSQL_LIBRARY}"
      INTERFACE_INCLUDE_DIRECTORIES "${MYSQL_INCLUDE_DIRS_CLEAN}")
  endif()
endif()
```

### Clone + Configure

```bash
git clone --depth 1 https://github.com/ElunaLuaEngine/ElunaTrinityWotlk.git tc
cd tc && git submodule update --init --depth 1   # Eluna submodule
mkdir -p ../build && cd ../build
cmake ../tc \
  -DCMAKE_INSTALL_PREFIX=$(pwd)/.. \
  -DCMAKE_MODULE_PATH=$(pwd) \      # picks up FindMySQL.cmake
  -DTOOLS=1 \
  -DWITH_WARNINGS=0 \
  -DSCRIPTS=static \
  -DUSE_COREPCH=1 \
  -DUSE_SCRIPTPCH=1
make -j32 && make install
```

Build time on 32 cores: ~8 minutes (RelWithDebInfo, static scripts, PCH on).

## TDB 335 Import

TDB tags use **no space** in the URL even though release names show `TDB 335.25101`. The asset URL is:

```
https://github.com/TrinityCore/TrinityCore/releases/download/TDB335.25101/TDB_full_world_335.25101_2025_10_21.7z
```

(the `TDB 335.25101` from the GitHub release UI with a space gives 404.) Extract and import:

```bash
7z x TDB_full_world_335.25101_2025_10_21.7z
sudo mysql world < TDB_full_world_335.25101_2025_10_21.sql
```

Worldserver auto-applies any newer SQL updates on first startup.

## Required Source Patches

### 1. Skip missing-map check at worldserver startup (ChromieCraft, etc.)

ChromieCraft and other modified clients have stripped some unused map tiles. TrinityCore hard-crashes at startup with "Unable to load critical files - server shutting down !!!" if a single starting-zone tile is missing (e.g. `./maps/0004331.map`). Patch `src/server/game/World/World.cpp` around line 1631 to **warn instead of exit**.

See `references/world-startup-mappatch.diff` for the exact patch.

### 2. Set `DataDir` in worldserver.conf

Default `DataDir = "."` resolves relative to the worldserver binary's install dir. With our layout it must point to the absolute data dir:

```ini
DataDir = "~/wow-servers/myrealm/data"
```

After this, dbc/maps/vmaps/mmaps all load.

## Client (ChromieCraft) Realmlist

In WSL2, Windows can reach WSL2 services via either:
- `127.0.0.1` (works because WSL2's `localhostForwarding=true` forwards Windows localhost to WSL2 — only when the service binds to `0.0.0.0`)
- The WSL2 eth0 IP (e.g. `172.20.48.10` — changes on WSL restart)

Authserver and worldserver must bind to `0.0.0.0` in their confs for the `127.0.0.1` path to work. Update `Data/enUS/realmlist.wtf` in the client to either. If a launcher keeps overwriting it, set the realmlist in the auth DB `realmlist` table — the server reports that address back to the client during login.

## Extractors Workflow (Two-Step Vmaps)

```bash
# Step 1: extract raw WMO data (~20-30 min against full ChromieCraft client)
cd "/path/to/.../WoW 3.3.5a/ChromieCraft_3.3.5a"
/path/to/bin/mapextractor           # → creates maps/ and dbc/ in cwd
/path/to/bin/vmap4extractor         # → creates Buildings/ (raw WMO data)

# Step 2: assemble raw data into .vmtree/.vmtile files
/path/to/bin/vmap4assembler Buildings vmaps   # → creates vmaps/ dir

# Move everything to server data dir
mv maps dbc vmaps /path/to/data/

# Pathfinding maps (optional but recommended, ~30-60 min on 32 cores)
/path/to/bin/mmaps_generator
```

## Login: SRP6 Account Creation

**This is the gnarliest gotcha.** See `references/srp6-account-creation.md` for full algorithm + a working Python helper, and `scripts/create-tc-account.py` for a one-shot CLI.

Short version: TC uses SHA1 (not SHA256) with N=`894B...9BB7`, AND `BigNumber::ToByteArray<32>()` in `src/common/Cryptography/BigNumber.h:126` defaults to **LITTLE-ENDIAN**. Get either of these wrong and every login attempt silently fails with `[AuthChallenge] account X tried to login with invalid password!` even though the auth handshake completed.

## Verified Working State (May 2026)

- ✅ ElunaTrinityWotlk c161133 compiles clean on Ubuntu 24.04 / GCC 13.3 / Boost 1.83 / OpenSSL 3.0
- ✅ MariaDB 10.11, TDB 335.25101 imported (190 tables, 29,923 creatures, 9,464 quests)
- ✅ Authserver (PID 12928) and worldserver (PID 17344) running, ports 3724 + 8085 listening
- ✅ Realm "MyRealm" registered at 172.20.48.10:8085
- ✅ 5,744 .map files, 247 DBC files, 10,333 vmap files in data/
- ✅ Login works with `admin` / `CHANGEME` (all caps — see SRP6 notes for why)
