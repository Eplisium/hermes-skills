# FindMySQL.cmake — MariaDB shim for `find_package(MySQL COMPONENTS lib)`
#
# MariaDB's `libmariadb-dev` (Debian/Ubuntu) provides `mariadb_config` but no
# CMake package config, so `find_package(MySQL)` fails to find `MySQL::MySQL`.
# Drop this file in your build directory and pass it to cmake:
#
#   cmake <src> -DCMAKE_MODULE_PATH=<build-dir> ...
#
# Tested with: TrinityCore 3.3.5a, Ubuntu 24.04, libmariadb-dev 10.11.14.
# Works for any C++ project that needs MySQL/MariaDB headers + library on a
# MariaDB-only Debian/Ubuntu host (AzerothCore, MaNGOS, SkyFire, custom).

if(NOT MYSQL_FOUND)
  find_program(MARIADB_CONFIG mariadb_config
    HINTS /usr/bin /usr/local/bin
    DOC "Path to mariadb_config")

  if(NOT MARIADB_CONFIG)
    message(FATAL_ERROR "mariadb_config not found. Install libmariadb-dev (Debian/Ubuntu) or libmysqlclient-dev.")
  endif()

  execute_process(
    COMMAND ${MARIADB_CONFIG} --include
    OUTPUT_VARIABLE MYSQL_INCLUDE_DIRS_RAW
    OUTPUT_STRIP_TRAILING_WHITESPACE)
  execute_process(
    COMMAND ${MARIADB_CONFIG} --libs
    OUTPUT_VARIABLE MYSQL_LIBRARIES_RAW
    OUTPUT_STRIP_TRAILING_WHITESPACE)
  execute_process(
    COMMAND ${MARIADB_CONFIG} --version
    OUTPUT_VARIABLE MYSQL_VERSION_STRING
    OUTPUT_STRIP_TRAILING_WHITESPACE)

  # Normalize: -I/foo -I/bar -> /foo;/bar  ;  -L/foo -lmariadb -> /foo;...;mariadb
  string(REPLACE "-I" "" MYSQL_INCLUDE_DIRS_RAW "${MYSQL_INCLUDE_DIRS_RAW}")
  separate_arguments(MYSQL_INCLUDE_DIRS_RAW UNIX_COMMAND "${MYSQL_INCLUDE_DIRS_RAW}")
  string(REPLACE "-L" "" MYSQL_LIB_DIRS_RAW "${MYSQL_LIBRARIES_RAW}")
  separate_arguments(MYSQL_LIB_DIRS_RAW UNIX_COMMAND "${MYSQL_LIB_DIRS_RAW}")

  find_library(MYSQL_LIBRARY NAMES mariadb
    HINTS ${MYSQL_LIB_DIRS_RAW}
    REQUIRED)

  set(MYSQL_INCLUDE_DIRS ${MYSQL_INCLUDE_DIRS_RAW})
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
