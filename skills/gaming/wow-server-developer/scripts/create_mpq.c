/*
 * create_mpq.c — Create an MPQ archive using StormLib
 *
 * Usage: ./create_mpq <output.mpq> "internal_name|filepath" ["internal_name|filepath" ...]
 *
 * The pipe | separates the internal MPQ path from the real filesystem path.
 * Example: ./create_mpq patch-Z.MPQ "DBFilesClient\Item.dbc|/tmp/Item.dbc"
 *
 * Compile (on WSL/Ubuntu):
 *   1. Build StormLib: git clone https://github.com/ladislav-zezula/StormLib.git
 *      cd StormLib && mkdir build && cd build && cmake .. && make -j$(nproc) && make install  # as root
 *   2. Compile: gcc -o create_mpq create_mpq.c -lstorm -lpthread -lz -lbz2 -lstdc++
 *
 * Creates MPQ v1 archives compatible with WoW 3.3.5a client.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "StormLib.h"

int main(int argc, char *argv[]) {
    HANDLE hMpq = NULL;
    int ret = 1;

    if (argc < 3) {
        fprintf(stderr, "Usage: %s <output.mpq> \"internal_name|filepath\" ...\n", argv[0]);
        return 1;
    }

    const char *mpq_path = argv[1];

    printf("Creating MPQ archive: %s\n", mpq_path);

    if (!SFileCreateArchive(mpq_path, MPQ_CREATE_ARCHIVE_V1, 64, &hMpq)) {
        fprintf(stderr, "Failed to create MPQ archive: error %d\n", SErrGetLastError());
        return 1;
    }

    for (int i = 2; i < argc; i++) {
        const char *arg = argv[i];

        // Split on '|': internal_name|file_path
        char *sep = strchr(arg, '|');
        if (!sep) {
            fprintf(stderr, "Argument must be 'internal_name|filepath': %s\n", arg);
            goto cleanup;
        }

        // Temporarily split
        size_t name_len = sep - arg;
        char *internal_name = strndup(arg, name_len);
        const char *file_path = sep + 1;

        printf("  Adding: %s -> %s\n", file_path, internal_name);

        if (!SFileAddFile(hMpq, file_path, internal_name, MPQ_FILE_COMPRESS)) {
            fprintf(stderr, "  Failed to add %s: error %d\n", file_path, SErrGetLastError());
            free(internal_name);
            goto cleanup;
        }

        free(internal_name);
    }

    printf("Compacting archive...\n");
    SFileCompactArchive(hMpq, NULL, 0);

    ret = 0;
    printf("Done! Archive created successfully.\n");

cleanup:
    if (hMpq) SFileCloseArchive(hMpq);
    return ret;
}
