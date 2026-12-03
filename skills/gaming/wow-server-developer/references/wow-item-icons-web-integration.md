# WoW Item Icons & 3D Character Models for Web Admin Panels

Reference for displaying real item icons and 3D character renders in web-based WoW admin panels (TrinityCore 3.3.5a).

---

## Item Icons

### The Problem

TrinityCore's `item_template` table has a `displayid` column but NO `icon` column. The icon name lives in the client's `ItemDisplayInfo.dbc` file (mapped by displayid), which is packed inside MPQ archives and not directly queryable from SQL.

### Solution: Wowhead CDN + API

Wowhead hosts every WotLK item icon and provides an API to look up icon names by item entry.

#### 1. Get Icon Name from Wowhead API

```
GET https://nether.wowhead.com/tooltip/item/{entry}?dataEnv=1&locale=0
```

Returns JSON with an `icon` field:
```json
{"icon": "inv_sword_39", "name": "Thunderfury, Blessed Blade of the Windseeker", ...}
```

**Alternative (XML):**
```
GET https://www.wowhead.com/wotlk/item={entry}&xml
```
Returns XML with `<icon displayId="30606">inv_sword_39</icon>`.

#### 2. Serve Icon from Wowhead CDN

```
https://wow.zamimg.com/images/wow/icons/large/{iconname}.jpg
```

- `large` = 56×56 (good for gear slots)
- `medium` = 36×36
- `small` = 18×18 (good for character card thumbnails)

Example: `https://wow.zamimg.com/images/wow/icons/large/inv_sword_39.jpg`

**Verified working** for WotLK 3.3.5a items (tested June 2026).

#### 3. Server-Side Caching Pattern

Don't call Wowhead on every page load — cache icon names locally.

```javascript
// SQLite cache table
// CREATE TABLE item_icons (entry INTEGER PRIMARY KEY, icon TEXT, fetched_at INTEGER);

async function getItemIcon(entry) {
    // Check cache first
    const cached = db.prepare('SELECT icon FROM item_icons WHERE entry = ?').get(entry);
    if (cached) return cached.icon;

    // Fetch from Wowhead
    try {
        const resp = await fetch(`https://nether.wowhead.com/tooltip/item/${entry}?dataEnv=1&locale=0`);
        const data = await resp.json();
        const icon = data.icon || 'inv_misc_questionmark';

        // Cache it
        db.prepare('INSERT OR REPLACE INTO item_icons (entry, icon, fetched_at) VALUES (?, ?, ?)')
            .run(entry, icon, Math.floor(Date.now() / 1000));

        return icon;
    } catch (e) {
        return 'inv_misc_questionmark'; // fallback
    }
}
```

#### 4. SQL Query — Include displayid

The existing equipment query should include `displayid` for future use:

```sql
SELECT ci.slot, ii.itemEntry AS entry, it.name, it.Quality AS quality,
       it.ItemLevel AS itemLevel, it.InventoryType AS inventoryType,
       it.displayid
FROM character_inventory ci
JOIN item_instance ii ON ii.guid = ci.item
JOIN world.item_template it ON it.entry = ii.itemEntry
WHERE ci.guid = ? AND ci.bag = 0 AND ci.slot BETWEEN 0 AND 18
ORDER BY ci.slot ASC
```

#### 5. Frontend — Gear Slot with Icon

```javascript
function characterGearSlot(name, item, iconUrl) {
    if (!item) {
        return `<div class="gear-slot empty"><span>${esc(name)}</span><strong>Empty</strong></div>`;
    }
    const color = characterQualityColor(item.quality);
    const quality = characterQualityLabel(item.quality);
    return `<div class="gear-slot equipped" style="--quality:${color}" title="${esc(quality)}">
        <img class="gear-icon" src="${iconUrl}" alt="${esc(item.name)}"
             onerror="this.src='/assets/generated/item-placeholder.png'">
        <span>${esc(name)}</span>
        <strong>${esc(item.name)}</strong>
        <em>iLvl ${Number(item.itemLevel || 0)}</em>
    </div>`;
}

// Icon URL helper
function itemIconUrl(iconName, size = 'large') {
    return `https://wow.zamimg.com/images/wow/icons/${size}/${iconName}.jpg`;
}
```

#### 6. Batch Icon Fetching

For character cards and account views, fetch all icons in one pass:

```javascript
// On the server — batch endpoint
app.get('/api/item-icons', async (req, res) => {
    const entries = (req.query.entries || '').split(',').map(Number).filter(Boolean);
    const icons = {};
    for (const entry of entries) {
        icons[entry] = await getItemIcon(entry);
    }
    res.json(icons);
});
```

---

## 3D Character Models

### Option A: wow-model-viewer (Recommended)

**Repo:** [Miorey/wow-model-viewer](https://github.com/Miorey/wow-model-viewer) (90★, active)

JavaScript library that renders interactive 3D WoW characters using Wowhead's model viewer backend. Supports race/gender selection, equipped armor rendering, camera rotation, and animation.

```html
<!-- Include Three.js + wow-model-viewer -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://unpkg.com/wow-model-viewer/dist/wow-model-viewer.min.js"></script>

<div id="character-3d" style="width:400px;height:500px;"></div>

<script>
// Race/Gender to model mapping (WotLK 3.3.5a)
// raceId: 1=Human, 2=Orc, 3=Dwarf, 4=NightElf, 5=Undead, 6=Tauren,
//         7=Gnome, 8=Troll, 10=BloodElf, 11=Draenei
// gender: 0=Male, 1=Female

const viewer = new WowModelViewer(document.getElementById('character-3d'), {
    race: raceId,      // from character DB
    gender: genderId,   // from character DB
    // Equipment display IDs from item_template.displayid
    equipment: {
        head: displayIds[0],
        shoulders: displayIds[2],
        chest: displayIds[4],
        // ... etc
    }
});
</script>
```

### Option B: 3D-Character-Viewer (Legacy)

**Repo:** [masterking32/3D-Character-Viewer](https://github.com/masterking32/3D-Character-Viewer)

Specifically for WotLK 3.3.5a, but uses Flash (deprecated). Not recommended for new projects.

### Character Data Needed for 3D Rendering

```sql
-- From character table
SELECT race, gender, name FROM characters WHERE guid = ?;

-- Equipment display IDs for armor rendering
SELECT ci.slot, it.displayid
FROM character_inventory ci
JOIN item_instance ii ON ii.guid = ci.item
JOIN world.item_template it ON it.entry = ii.itemEntry
WHERE ci.guid = ? AND ci.bag = 0 AND ci.slot BETWEEN 0 AND 18;
```

| Slot ID | Slot Name | Model Part |
|---------|-----------|------------|
| 0 | Head | head |
| 2 | Shoulders | shoulders |
| 4 | Chest | chest |
| 5 | Waist | waist |
| 6 | Legs | legs |
| 7 | Feet | feet |
| 8 | Wrists | wrists |
| 9 | Hands | hands |
| 14 | Back | cape |
| 15 | Main Hand | mainhand |
| 16 | Off Hand | offhand |
| 17 | Ranged | ranged |

---

## Pitfalls

1. **Wowhead rate limiting** — Don't make uncached requests for every item on every page load. Cache icon names in SQLite and only fetch on cache miss.

2. **CORS** — The Wowhead CDN (`wow.zamimg.com`) serves images with permissive CORS headers, so `<img>` tags work fine from any origin. But the tooltip API (`nether.wowhead.com`) does NOT support CORS — must be called server-side.

3. **Icon fallback** — Always use `onerror` on `<img>` tags to show a placeholder when Wowhead returns 404 for custom/unusual items. `inv_misc_questionmark` is the WoW default "unknown item" icon.

4. **Image format** — Use `.jpg` extension (not `.png`). Wowhead serves JPEG for icon images.

5. **3D viewer is heavy** — Three.js + wow-model-viewer adds ~500KB to page load. Consider lazy-loading only when the character detail view opens, not on the character list page.

6. **Display IDs are expansion-specific** — A display ID valid in Cata 4.3.4 may not exist in WotLK 3.3.5a client. If using display IDs for 3D model assembly, verify they exist in the target expansion.
