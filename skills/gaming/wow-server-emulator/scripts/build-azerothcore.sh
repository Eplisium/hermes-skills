#!/usr/bin/env bash
# build-azerothcore.sh - Automated AzerothCore build script
# Usage: ./build-azerothcore.sh [--install PREFIX] [--branch BRANCH]

set -e

SOURCE_DIR="${SOURCE_DIR:-$HOME/src/azerothcore-wotlk}"
INSTALL_PREFIX="${INSTALL_PREFIX:-/opt/azerothcore}"
BUILD_DIR="${SOURCE_DIR}/build"
BRANCH="${BRANCH:-master}"

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --install)
            INSTALL_PREFIX="$2"
            shift 2
            ;;
        --branch)
            BRANCH="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

echo "Building AzerothCore from $SOURCE_DIR (branch: $BRANCH)"
echo "Install prefix: $INSTALL_PREFIX"

# Clone or update source
if [[ ! -d "$SOURCE_DIR" ]]; then
    git clone https://github.com/azerothcore/azerothcore-wotlk.git --branch "$BRANCH" --depth 1 "$SOURCE_DIR"
else
    cd "$SOURCE_DIR"
    git fetch origin
    git reset --hard "origin/$BRANCH"
fi

cd "$SOURCE_DIR"

# Create build directory
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

# Configure
cmake .. \
    -DCMAKE_INSTALL_PREFIX="$INSTALL_PREFIX" \
    -DTOOLS=0 \
    -DSCRIPTS=dynamic \
    -DWITH_WARNINGS=0

# Build
make -j$(nproc)

# Install
make install

echo "Build complete! Binaries installed to $INSTALL_PREFIX/bin"