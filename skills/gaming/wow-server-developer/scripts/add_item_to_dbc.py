#!/usr/bin/env python3
"""
add_item_to_dbc.py — Add a custom item entry to Item.dbc (WotLK 3.3.5a)

TrinityCore server DBC format (stripped, no field info block):
  Header: "WDBC" (4) + record_count(4) + field_count(4) + record_size(4) + string_block_size(4)
  Records: record_count * record_size bytes
  String block: 1 byte (null terminator)

Item.dbc columns (8 int32 fields per record = 32 bytes):
  0: ID, 1: ItemClass, 2: ItemSubClass, 3: SoundOverride,
  4: Material, 5: DisplayInfoID, 6: InventoryType, 7: SheatheType

Usage:
  python3 add_item_to_dbc.py <input.dbc> <output.dbc> [item_id] [class] [subclass] [displayid] [invtype]

Defaults: item_id=900100, class=15 (Misc), subclass=0, displayid=9319 (Tome), invtype=0

PITFALL: TrinityCore server DBCs have NO field info block (0 bytes between header and records).
         Client DBCs from MPQ archives DO have field info (field_count * 8 bytes).
         This script handles the server format (no field info).
"""

import struct
import sys

DBC_MAGIC = b'WDBC'
HEADER_SIZE = 20  # 4 + 4*4
NUM_FIELDS = 8
RECORD_SIZE = NUM_FIELDS * 4  # 32 bytes

def read_dbc(path):
    with open(path, 'rb') as f:
        magic = f.read(4)
        if magic != DBC_MAGIC:
            raise ValueError(f"Not a DBC file: magic={magic}")
        rc, fc, rs, sbs = struct.unpack('<4I', f.read(16))

        # Read all records
        records = []
        for i in range(rc):
            data = f.read(rs)
            if len(data) < rs:
                raise ValueError(f"Record {i}: only {len(data)} bytes (expected {rs})")
            records.append(list(struct.unpack(f'<{NUM_FIELDS}i', data)))

        # Read remaining (string block + any padding)
        remaining = f.read()

    return rc, fc, rs, sbs, records, remaining

def write_dbc(path, records, remaining):
    rc = len(records)
    with open(path, 'wb') as f:
        # Header
        f.write(DBC_MAGIC)
        f.write(struct.pack('<4I', rc, NUM_FIELDS, RECORD_SIZE, 1))
        # Records
        for r in records:
            f.write(struct.pack(f'<{NUM_FIELDS}i', *r))
        # String block
        f.write(remaining)

def main():
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} <input.dbc> <output.dbc> [item_id] [class] [subclass] [displayid] [invtype]")
        print(f"Defaults: item_id=900100, class=15, subclass=0, displayid=9319, invtype=0")
        sys.exit(1)

    inp, out = sys.argv[1], sys.argv[2]
    item_id = int(sys.argv[3]) if len(sys.argv) > 3 else 900100
    item_class = int(sys.argv[4]) if len(sys.argv) > 4 else 15
    subclass = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    display_id = int(sys.argv[6]) if len(sys.argv) > 6 else 9319
    inv_type = int(sys.argv[7]) if len(sys.argv) > 7 else 0

    print(f"Reading {inp}...")
    rc, fc, rs, sbs, records, remaining = read_dbc(inp)
    print(f"  {rc} records, max entry {records[-1][0]}")

    # Check if entry exists
    exists = any(r[0] == item_id for r in records)
    if exists:
        print(f"  Entry {item_id} already exists — updating")
        for r in records:
            if r[0] == item_id:
                r[1], r[2], r[5], r[6] = item_class, subclass, display_id, inv_type
                break
    else:
        print(f"  Adding entry {item_id} (class={item_class}, sub={subclass}, display={display_id}, inv={inv_type})")
        records.append([item_id, item_class, subclass, -1, -1, display_id, inv_type, 0])
        records.sort(key=lambda r: r[0])

    print(f"Writing {out} ({len(records)} records)...")
    write_dbc(out, records, remaining)

    # Verify
    _, _, _, _, verify, _ = read_dbc(out)
    found = any(r[0] == item_id for r in verify)
    print(f"Verify: entry {item_id} {'FOUND' if found else 'NOT FOUND'}")
    return 0 if found else 1

if __name__ == '__main__':
    sys.exit(main())
