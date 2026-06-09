# FindMySQL.cmake shim for MariaDB (Debian/Ubuntu)

MariaDB doesn't ship a `MySQLConfig.cmake` (the modern CMake find module), so `find_package(MySQL COMPONENTS lib)` fails with:

```
CMake Error at dep/mysql/CMakeLists.txt:22 (target_link_libraries):
  The link interface of target "mysql" contains:
    MySQL::MySQL
  but the target was not found.
```

even when `libmariadb-dev` is installed. Triggered on every TC / AzerothCore / MaNGOS / CMaNGOS build on distros that default to MariaDB (Ubuntu 22.04+, Debian, Mint, PopOS, etc.).

## Fix

Drop this file in your build dir and pass `-DCMAKE_MODULE_PATH=<path>` to CMake. It calls `mariadb_config` (provided by `libmariadb-dev`) to get the include path and library, then creates the `MySQL::MySQL` imported target manually.

**File: `<build_dir>/FindMySQL.cmake`**
```cmake
# FindMySQL.cmake shim for MariaDB on Debian/Ubuntu
# MariaDB doesn't ship a MySQLConfig.cmake, so we provide the imported target manually.

if(NOT MYSQL_FOUND)
  find_program(MARIADB_CONFIG mariadb_config
    HINTS /usr/bin /usr/local/bin
    DOC "Path to mariadb_config")

  if(NOT MARIADB_CONFIG)
    message(FATAL_ERROR "mariadb_config not found. Install libmariadb-dev.")
  endif()

  execute_process(
    COMMAND ${MARIADB_CONFIG} --include
    OUTPUT_VARIABLE MYSQL_INCLUDE_DIRS
    OUTPUT_STRIP_TRAILING_WHITESPACE)
  execute_process(
    COMMAND ${MARIADB_CONFIG} --libs
    OUTPUT_VARIABLE MYSQL_LIBRARIES
    OUTPUT_STRIP_TRAILING_WHITESPACE)
  execute_process(
    COMMAND ${MARIADB_CONFIG} --version
    OUTPUT_VARIABLE MYSQL_VERSION_STRING
    OUTPUT_STRIP_TRAILING_WHITESPACE)

  # Normalize: -I/usr/include/mariadb -> /usr/include/mariadb ; -lmariadb -> /usr/lib/.../libmariadb.so
  string(REPLACE "-I" "" MYSQL_INCLUDE_DIRS_CLEAN "${MYSQL_INCLUDE_DIRS}")
  separate_arguments(MYSQL_INCLUDE_DIRS_CLEAN UNIX_COMMAND "${MYSQL_INCLUDE_DIRS_CLEAN}")
  string(REPLACE "-L" "" MYSQL_LIB_DIRS_RAW "${MYSQL_LIBRARIES}")
  separate_arguments(MYSQL_LIB_DIRS_RAW UNIX_COMMAND "${MYSQL_LIB_DIRS_RAW}")

  # Detect libmariadb.so path
  find_library(MYSQL_LIBRARY NAMES mariadb
    HINTS ${MYSQL_LIB_DIRS_RAW}
    REQUIRED)

  set(MYSQL_INCLUDE_DIRS ${MYSQL_INCLUDE_DIRS_CLEAN})
  set(MYSQL_LIBRARIES ${MYSQL_LIBRARY})
  set(MYSQL_FOUND TRUE)
  set(MYSQL_FLAVOR "MariaDB")

  if(NOT TARGET MySQL::MySQL)
    add_library(MySQL::MySQL UNKNOWN IMPORTED)
    set_target_properties(MySQL::MySQL PROPERTIES
      IMPORTED_LOCATION "${MYSQL_LIBRARY}"
      INTERFACE_INCLUDE_DIRECTORIES "${MYSQL_INCLUDE_DIRS}")
  endif()

  message(STATUS "Found MariaDB (${MYSQL_VERSION_STRING}): ${MYSQL_LIBRARY}")
  message(STATUS "MariaDB include: ${MYSQL_INCLUDE_DIRS}")
endif()
```

## CMake Invocation

```bash
cmake /path/to/source \
  -DCMAKE_INSTALL_PREFIX=/path/to/install \
  -DCMAKE_MODULE_PATH=/path/to/build \
  -DTOOLS=1 -DWITH_WARNINGS=0 \
  -DSCRIPTS=static -DUSE_COREPCH=1 -DUSE_SCRIPTPCH=1
```

Look for `-- Found MariaDB (...)` in the configure output to confirm the shim fired.

## MariaDB Version Check Fails (Separate Issue)

After build, worldserver may refuse to start with:
```
[ERROR] MariaDB version check failed. Your server: 10.11.x  Required: >= 5.7.0
```

This is a known TC bug — MariaDB reports protocol version 5.5.5 in the handshake. Fix: patch `src/server/database/Database/DatabaseWorkerPool.cpp` to lower `MIN_MYSQL_SERVER_VERSION` from `50700u` to `50500u`. See `cata-fun-realm` skill's `references/mariadb-version-fix.md` if you hit this.
