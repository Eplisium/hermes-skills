# Custom Items & the Item.dbc Requirement — Complete Guide

**The #1 cause of the red question mark on custom items in WotLK 3.3.5a.**

---

## The Problem

When you create a custom item in `item_template` with an entry ID that does NOT exist in the client's `Item.dbc` file, the item shows as a **red question mark** icon in-game. This is a CLIENT-SIDE limitation, not a server-side one.

### Additional symptoms (beyond the red ? icon):
- Cannot enchant the item
- Cannot add to action bar
- Cannot right-click to equip from inventory
- Item disappears visually when placed in bank or guild vault (visual bug only)
- If the item is a weapon, spells that require a weapon cannot be used (Sinister Strike, Hamstring, etc.)
- Item may not stack properly

### Why this happens:
1. The WoW 3.3.5a client loads `Item.dbc` from its MPQ archives at startup
2. `Item.dbc` is the authoritative list of which item entry IDs exist in the game
3. When the server sends item data for entry 900100, the client checks its `Item.dbc`
4. If entry 900100 doesn't exist in the client's `Item.dbc`, the client shows a red `?`
5. The server's `item_template` data is ignored for rendering — only the DBC matters

---

## Solution 1: Repurpose Unused Item.dbc Entries (No Client Mod)

The simplest approach. Find item entry IDs that exist in the client's `Item.dbc` but are unused (NPC-only items, test items, deprecated items). Overwrite them in your server's `item_template` with your custom item data.

### How to find unused entries:
1. **Gregarious' SQL table** — TrinityCore forums: `[Guide] The Truth about Custom Items and the Big Red Question Mark`
   - Download `item_dbc_unused.sql` — importable table of all unused Item.dbc entries
2. **Rochet2's list** — pastebin.com/sirbRBJY
3. **Manual query** — Find items in `item_template` with no creature/vendor/quest references:
   ```sql
   -- Items that exist in DB but are never spawned, sold, or referenced
   SELECT it.entry, it.name
   FROM item_template it
   LEFT JOIN creature_loot_template clt ON it.entry = clt.item
   LEFT JOIN npc_vendor nv ON it.entry = nv.item
   LEFT JOIN quest_template qt ON (it.entry = qt.RewardItemId1 OR it.entry = qt.RequiredItemId1)
   WHERE clt.item IS NULL AND nv.item IS NULL AND qt.ID IS NULL
     AND it.entry BETWEEN 100000 AND 200000  -- adjust range
   LIMIT 100;
   ```

### Example: Repurpose entry 60000 (if unused)
```sql
-- Check if entry 60000 is used
SELECT entry, name FROM item_template WHERE entry = 60000;

-- If it returns a result, check if it's actually used anywhere
SELECT 'loot' AS src, COUNT(*) FROM creature_loot_template WHERE item = 60000
UNION ALL
SELECT 'vendor', COUNT(*) FROM npc_vendor WHERE item = 60000
UNION ALL
SELECT 'quest', COUNT(*) FROM quest_template WHERE RewardItemId1 = 60000;

-- If all counts are 0, safe to repurpose:
UPDATE item_template SET 
  name = 'My Custom Item',
  description = 'A powerful custom item.',
  class = 2, subclass = 7, -- One-Hand Sword
  displayid = 13005, -- existing display ID
  Quality = 4, -- Epic
  bonding = 1 -- Bind on Pickup
WHERE entry = 60000;
```

**Pros:** No client modification. Works immediately. No patch distribution.
**Cons:** Limited entries. May conflict with other scripts using the same entries.

---

## Solution 2: Create Custom MPQ Patch (Standard Approach)

The standard method for private servers. Edit the `Item.dbc` to include your custom item entry, then package as an MPQ patch.

### Tools Required:
- **WDBX Editor** — github.com/Koward/WDBXEditor (DBC editor with WotLK support)
- **MPQ Editor** — Ladik's MPQ Editor (sfsrealm.com/files/mpq-master.htm) or StormLib-based tools

### Step-by-Step:

#### Step 1: Get Item.dbc
```bash
# From server DBC folder (if present):
cp $SERVER_DIR/data/dbc/Item.dbc ~/Desktop/

# OR extract from client MPQ archives using MPQ Editor:
# Open <WoW Client>/Data/common.MPQ → extract DBFilesClient/Item.dbc
```

#### Step 2: Edit with WDBX Editor
1. Open WDBX Editor (WDBX Editor.exe)
2. File → Open File(s) → navigate to `Item.dbc`
3. Select **WotLK 3.3.5 (12340)** when prompted
4. **Import from database:** Tools → WotLK Item Import
   - Server: `127.0.0.1`
   - User: `trinity` (your DB user)
   - Pass: `change_me` (your DB password)
   - Database: `world`
   - Table: `item_template`
   - Template: `Trinity`
   - Click **Connect** → **Load**
5. **Verify** your item was added:
   - Click the gear icon on "ID" column → Sort Largest to Smallest
   - Your entry (e.g., 900100) should appear at the top
6. **Save** (Ctrl+S)

#### Step 3: Create the MPQ Patch
1. Open your MPQ Editor (Ladik's MPQ Editor)
2. File → New Archive → name it `patch-Z.MPQ`
   - Use `patch-Z.MPQ` (Z loads last, overrides earlier patches)
3. Create a folder inside the MPQ called `DBFilesClient`
4. Add your edited `Item.dbc` into the `DBFilesClient` folder
5. Save the archive

#### Step 4: Deploy to Client
1. Copy `patch-Z.MPQ` to `<WoW Client>/Data/`
2. Delete the client's WDB cache:
   ```
   <WoW Client>/Cache/WDB/enUS/itemcache.wdb
   <WoW Client>/Cache/WDB/enUS/itemnamecache.wdb
   <WoW Client>/Cache/WDB/enUS/itemtextcache.wdb
   <WoW Client>/Cache/WDB/enUS/pagetextcache.wdb
   ```
3. Restart the WoW client

### Item.dbc Column Reference (WotLK 3.3.5a):

| Column | Type | Description | Notes |
|--------|------|-------------|-------|
| ID | int | Item entry ID | Must match `item_template.entry` |
| ItemClass | int | 0=Consumable, 2=Weapon, 4=Armor, 15=Misc | Maps to `item_template.class` |
| ItemSubClass | int | Sub-class ID | E.g., 7=One-Hand Sword |
| SoundOverride | int | Sound override | Usually -1 |
| Material | int | Material type | Usually -1 |
| DisplayInfoID | int | Links to ItemDisplayInfo.dbc | Controls model/icon appearance |
| InventoryType | int | Equipment slot | 13=1H, 17=2H, 23=Off-hand, etc. |
| SheatheType | int | Weapon sheathe position | 0=None, 1=Hip, 2=Back, 3=Hip2 |

### MPQ Loading Order:
The WoW client loads MPQ patches in a specific order. Files in later patches override earlier ones:
- `patch.MPQ` through `patch-9.MPQ` — numeric, load first
- `patch-A.MPQ` through `patch-Z.MPQ` — alpha, load after numeric
- Use `patch-Z.MPQ` for custom content to ensure it loads last

**Pros:** Full control over all custom items. Standard approach for private servers.
**Cons:** Requires distributing the MPQ patch to all players.

---

## Solution 3: Patch the wow.exe (No MPQ Editing)

A modified WoW executable that overrides the Item.dbc lookup to accept server-sent data for unknown entries. No DBC or MPQ editing needed.

### Tool:
- **WoW 3.3.5 Patcher** — wowmodding.net/files/file/283-wow-335-patcher-custom-item-fix/
- Also available at: model-changing.net/files/file/314-wow-335-patcher-custom-item-fix/

### How it works:
The patcher modifies the WoW executable to bypass the client-side Item.dbc validation. When the server sends item data for an entry not in Item.dbc, the patched client accepts and displays it correctly using the server-sent DisplayInfoID.

### Steps:
1. Download the patcher
2. Point it at your `Wow.exe`
3. Apply the patch
4. Distribute the patched `Wow.exe` to players
5. Add items to `item_template` on the server — they display correctly without any MPQ

**Pros:** No MPQ editing needed. Just add items to the database and they work.
**Cons:** Requires modifying the executable. Must distribute patched wow.exe. May trigger antivirus false positives.

---

## WDB Cache Files (Client-Side)

The client caches item data locally in WDB files. After ANY change to items (DBC or server-side), you MUST delete these:

```
<WoW Client>/Cache/WDB/<locale>/itemcache.wdb      — item stats & properties
<WoW Client>/Cache/WDB/<locale>/itemnamecache.wdb   — item names
<WoW Client>/Cache/WDB/<locale>/itemtextcache.wdb   — item descriptions
<WoW Client>/Cache/WDB/<locale>/pagetextcache.wdb   — book/page text content
```

Where `<locale>` is `enUS`, `enGB`, `deDE`, etc.

The client re-fetches data from the server on next login after cache deletion.

---

## Automated Pipeline

Two scripts in `scripts/` automate the full process:

### `scripts/add_item_to_dbc.py` — DBC Editor
```bash
python3 scripts/add_item_to_dbc.py <input.dbc> <output.dbc> [item_id] [class] [subclass] [displayid] [invtype]
# Defaults: 900100, class=15 (Misc), subclass=0, displayid=9319 (Tome), invtype=0
```
Handles TrinityCore's stripped DBC format (no field info block). Adds or updates an entry, sorts by ID, verifies output.

### `scripts/create_mpq.c` — MPQ Builder
```bash
# One-time compile:
gcc -o create_mpq scripts/create_mpq.c -lstorm -lpthread -lz -lbz2 -lstdc++

# Usage:
./create_mpq output.mpq "DBFilesClient\Item.dbc|/path/to/Item.dbc"
```
Uses StormLib to create MPQ v1 archives. Internal name and filesystem path separated by `|`.

### Full automation:
```bash
SKILL_DIR=~/.hermes/skills/gaming/wow-server-developer   # adjust to your install path
CLIENT="/path/to/WoW-3.3.5a-client"

# 1. Edit DBC
python3 "$SKILL_DIR/scripts/add_item_to_dbc.py" \
  $SERVER_DIR/data/dbc/Item.dbc \
  /tmp/Item.dbc 900100 15 0 9319 0

# 2. Build MPQ
./create_mpq /tmp/patch-Z.MPQ "DBFilesClient\Item.dbc|/tmp/Item.dbc"

# 3. Deploy
cp /tmp/patch-Z.MPQ "$CLIENT/Data/"
rm -v "$CLIENT/Cache/WDB/enUS/"item*.wdb "$CLIENT/Cache/WDB/enUS/"pagetextcache.wdb
```

### StormLib build (one-time):
```bash
cd /tmp && git clone --depth 1 https://github.com/ladislav-zezula/StormLib.git
cd StormLib && mkdir build && cd build
cmake .. && make -j$(nproc) && sudo make install
```

---

## References

- TrinityCore Guide: talk.trinitycore.org/t/guide-the-truth-about-custom-items-and-the-big-red-question-mark/21524
- AzerothCore Guide: github.com/azerothcore/azerothcore-wotlk/discussions/4238
- WDBX Editor: github.com/Koward/WDBXEditor
- WotLK Modding Wiki: wotlkdev.github.io/wiki/your_first_mod/your_first_dbc_edit
- 3.3.5 Patcher: wowmodding.net/files/file/283-wow-335-patcher-custom-item-fix/
- TrinityCore Discussion: github.com/TrinityCore/TrinityCore/discussions/26489
