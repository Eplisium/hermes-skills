# WotLK-Themed Multi-Section Admin Panel

A specific, battle-tested recipe for building a **Wrath of the Lich King
frost-and-steel themed** admin panel for a WoW private server. Goes beyond
the basic single-page dashboard in `web-admin-panel.md` and adds:

- A real WotLK color palette (extracted from a reference image via vision)
- A multi-section sidebar nav architecture (12 sections)
- Hand-built SVG asset recipes (no copyrighted art)
- A working asset library at `/home/rue/wow-servers/valkyriewow/admin-panel/public/assets/`

The full reference implementation is at
`/home/rue/wow-servers/valkyriewow/admin-panel/`.

---

## When to use this pattern

- The user wants a "real" admin panel, not a single-page dashboard
- The user wants the visual identity to match a specific game (WotLK, Cata, MoP, etc.)
- Multiple distinct views needed: Dashboard, Realms, Characters, GM Tools, Server Status, Database, etc.
- Sidebar nav is acceptable (vs. top tabs)

If the user just wants "see status + run a command", the basic
`web-admin-panel.md` recipe is enough. Reach for this one when they want
the **admin-product feel** of a real game studio's internal tool.

---

## Layout

```
┌──────────┬──────────────────────────────────────────────────────┐
│          │  Top bar: Welcome, search, notifications, user      │
│  Sidebar ├──────────────────────────────────────────────────────┤
│  (240px) │                                                      │
│  Brand   │   KPI row  [5 cards]                                 │
│  Crest   │   ──────────────────────────────────                │
│          │   ┌──────────┐ ┌──────────┐ ┌──────────┐              │
│  Nav     │   │  Realm   │ │ Activity │ │   GM     │              │
│  (12)    │   │  Status  │ │   Live   │ │ Actions  │              │
│          │   └──────────┘ └──────────┘ └──────────┘              │
│  Decor   │   ┌──────────┐ ┌──────────┐ ┌──────────┐              │
│  (spire) │   │ Host     │ │ Online   │ │ System   │              │
│          │   │ Resources│ │ Players  │ │   Info   │              │
│  Slogan  │   └──────────┘ └──────────┘ └──────────┘              │
│          │                                                      │
└──────────┴──────────────────────────────────────────────────────┘
                     THE LICH KING'S WILL BE DONE
```

CSS Grid is your friend. Use a 3-column body grid: `grid-template-columns: var(--sb-w) 1fr` for the outer frame, and a `grid-template-areas` template to place the sidebar, top bar, main content, and footer. The main content is one scrollable area; the sidebar is `position: relative` and scrolls independently.

```css
body {
    display: grid;
    grid-template-columns: var(--sb-w) 1fr;
    grid-template-rows: var(--tb-h) 1fr auto;
    grid-template-areas:
        "sidebar topbar"
        "sidebar main"
        "sidebar footer";
}
.sidebar { grid-area: sidebar; }
.topbar  { grid-area: topbar; }
.main    { grid-area: main; overflow-y: auto; }
.footer  { grid-area: footer; }
```

---

## WotLK color palette (extracted from a real reference image)

These are the exact hex values to use. They were extracted by vision analysis
of a high-end WotLK-themed dashboard reference. Copy them verbatim.

```css
:root {
    /* Surfaces */
    --bg-0:        #07111B;   /* deepest navy-black */
    --bg-1:        #0D1A27;   /* panel base */
    --bg-2:        #102234;
    --bg-card:     #122536;   /* card surface */
    --bg-card-2:   #15293c;   /* card surface alt */
    --bg-deep:     #050B12;

    /* Lines */
    --line:        #1f3950;
    --line-bright: #2A6C94;
    --line-cyan:   #3FB8FF;
    --line-soft:   rgba(63, 184, 255, 0.18);

    /* Text */
    --text:        #E6F2FF;   /* near-white, cool tint */
    --text-2:      #B9D0E2;
    --text-dim:    #90A7BA;
    --text-mute:   #52697A;

    /* Accents */
    --cyan:        #2BBEFF;   /* primary accent */
    --cyan-2:      #72E1FF;
    --frost:       #A3E8FF;   /* highlight text */
    --frost-glow:  rgba(163, 232, 255, 0.4);
    --ice:         #3FB8FF;

    /* Status */
    --good:        #8FE338;   /* frosty green */
    --warn:        #F0AD3A;   /* warm amber */
    --bad:         #E14A3B;
    --info:        #49BFFF;

    /* Effects */
    --glow-cyan:   0 0 12px rgba(63, 184, 255, 0.5), 0 0 4px rgba(63, 184, 255, 0.3);
    --glow-frost:  0 0 18px rgba(163, 232, 255, 0.25);
    --shadow-1:    0 4px 24px rgba(0, 0, 0, 0.6), 0 1px 0 rgba(163, 232, 255, 0.04) inset;
    --grad-card:   linear-gradient(180deg, #142b3f 0%, #0d1f2e 100%);

    /* Type */
    --font-display: 'Cinzel', 'Trajan Pro', Georgia, serif;
    --font-body:    'Inter', system-ui, sans-serif;
    --font-mono:    'JetBrains Mono', 'Fira Code', Consolas, monospace;
}
```

The vibe is **dark navy + ice cyan + frost highlights + warm status pops**.
No gold (that's the Legion/Horde palette). No green primary (that's the
Warcraft: Classic palette). WotLK is frost and steel.

---

## 12-section sidebar nav

```html
<nav class="sb-nav">
    <a data-view="dashboard">Dashboard</a>
    <a data-view="realms">Realms</a>
    <a data-view="accounts">Accounts</a>
    <a data-view="characters">Characters</a>
    <a data-view="tickets">Tickets &amp; Reports <span class="sb-badge">8</span></a>
    <a data-view="gm">GM Tools</a>
    <a data-view="bans">Ban Management</a>
    <a data-view="logs">Logs &amp; Audits</a>
    <a data-view="status">Server Status</a>
    <a data-view="events">World Events</a>
    <a data-view="database">Database</a>
    <a data-view="settings">Settings</a>
</nav>
```

Each section is a `<section class="view" data-view="...">` div in `<main>`.
Only the `.active` one is displayed. View router is ~10 lines of JS:

```js
function setView(name) {
    document.querySelectorAll('.view').forEach(v => v.classList.toggle('active', v.dataset.view === name));
    document.querySelectorAll('.sb-item').forEach(a => a.classList.toggle('active', a.dataset.view === name));
    onViewEnter(name);
}
document.getElementById('sb-nav').addEventListener('click', e => {
    const a = e.target.closest('.sb-item');
    if (!a) return;
    e.preventDefault();
    setView(a.dataset.view);
});

// Per-view data loaders — only fetch when the view is opened (saves bandwidth)
const onViewEnter = (() => {
    const handlers = {};
    return (name) => { if (handlers[name]) handlers[name](); };
})();
onViewEnter.tickets = async () => {
    const r = await api('/api/gm-actions?limit=50');
    if (r.ok) renderGmActionsList(r.data, 'gm-actions-full', true);
};
```

---

## Panel recipe

Every panel has the same 4 corner ornaments + 1px top edge highlight:

```html
<div class="panel">
    <div class="panel-ornament tl"></div>
    <div class="panel-ornament tr"></div>
    <div class="panel-ornament bl"></div>
    <div class="panel-ornament br"></div>
    <div class="panel-header">
        <h2>REALM STATUS</h2>
        <a class="panel-link">View all →</a>
    </div>
    ...content...
</div>
```

```css
.panel {
    position: relative;
    background: var(--grad-card);
    border: 1px solid var(--line);
    border-radius: 4px;
    box-shadow: var(--shadow-1);
    overflow: hidden;
}
.panel::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, var(--line-cyan) 30%, var(--line-cyan) 70%, transparent);
    opacity: 0.6;
}
.panel-ornament {
    position: absolute; width: 24px; height: 24px; pointer-events: none; z-index: 3;
    background: linear-gradient(135deg, var(--line-cyan) 0%, transparent 50%);
    opacity: 0.5;
}
.panel-ornament.tl { top: 0; left: 0; background: linear-gradient(135deg, var(--cyan) 0%, transparent 50%); }
.panel-ornament.tr { top: 0; right: 0; background: linear-gradient(225deg, var(--cyan) 0%, transparent 50%); }
.panel-ornament.bl { bottom: 0; left: 0; background: linear-gradient(45deg, var(--line-cyan) 0%, transparent 50%); }
.panel-ornament.br { bottom: 0; right: 0; background: linear-gradient(315deg, var(--line-cyan) 0%, transparent 50%); }

.panel-header {
    display: flex; align-items: center; justify-content: space-between;
    padding: 12px 16px 10px;
    border-bottom: 1px solid var(--line);
    background: linear-gradient(180deg, rgba(63, 184, 255, 0.04) 0%, transparent 100%);
    gap: 12px;
}
.panel-header h2 {
    font-family: var(--font-display);
    font-size: 13px;
    font-weight: 700;
    color: var(--frost);
    letter-spacing: 2px;
    text-shadow: 0 0 8px rgba(163, 232, 255, 0.3);
}
```

---

## Status pill recipe

```html
<span class="status-pill online">
    <span class="dot"></span>
    <span class="text">Online</span>
</span>
```

```css
.status-pill {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    background: var(--bg-1);
    border: 1px solid var(--line);
}
.status-pill .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--text-mute); }
.status-pill.online  { color: var(--good); border-color: rgba(143, 227, 56, 0.4); background: rgba(143, 227, 56, 0.08); }
.status-pill.online  .dot { background: var(--good); box-shadow: 0 0 6px var(--good); }
.status-pill.offline { color: var(--bad);  border-color: rgba(225, 74, 59, 0.4); background: rgba(225, 74, 59, 0.08); }
.status-pill.offline .dot { background: var(--bad);  box-shadow: 0 0 6px var(--bad); }
```

---

## KPI card recipe (5 across the top)

```html
<div class="kpi-card">
    <div class="kpi-emblem"><img src="/assets/kpi-accounts.svg"></div>
    <div class="kpi-body">
        <div class="kpi-label">TOTAL ACCOUNTS</div>
        <div class="kpi-value" id="kpi-accounts">1,234</div>
        <div class="kpi-delta up">+12 today</div>
    </div>
</div>
```

```css
.kpi-card {
    display: flex; align-items: center; gap: 12px;
    padding: 12px 14px;
    background: linear-gradient(180deg, #18324a 0%, #0c1a26 100%);
    border: 1px solid var(--line);
    border-radius: 4px;
    position: relative; overflow: hidden;
}
.kpi-card::before {
    content: ''; position: absolute; top: 0; left: 0; width: 4px; bottom: 0;
    background: linear-gradient(180deg, var(--cyan), var(--frost), var(--cyan));
    box-shadow: 0 0 8px var(--cyan);
}
.kpi-emblem {
    width: 44px; height: 44px;
    background: radial-gradient(circle, rgba(63, 184, 255, 0.15) 0%, transparent 70%);
    border: 1px solid var(--line-soft);
    border-radius: 50%;
    display: grid; place-items: center;
    filter: drop-shadow(0 0 6px rgba(63, 184, 255, 0.2));
}
.kpi-value {
    font-family: var(--font-display);
    font-size: 20px;
    font-weight: 700;
    color: var(--frost);
    line-height: 1;
    text-shadow: 0 0 12px rgba(163, 232, 255, 0.4);
}
.kpi-label { font-size: 9px; color: var(--text-mute); letter-spacing: 1.2px; font-weight: 600; }
```

---

## Hand-built SVG asset recipes

These are the 30+ SVGs that ship with the reference implementation at
`/home/rue/wow-servers/valkyriewow/admin-panel/public/assets/`. The recipes
are intentionally simple (gradients + basic shapes) so they're easy to
reproduce and modify.

### 1. Helm crest (sidebar logo)

```html
<svg viewBox="0 0 200 200" width="80" height="80">
    <defs>
        <linearGradient id="steel" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#9ec8e6"/>
            <stop offset=".5" stop-color="#5a8eb0"/>
            <stop offset="1" stop-color="#1f3a52"/>
        </linearGradient>
    </defs>
    <circle cx="100" cy="100" r="98" fill="#07111b" stroke="#2a6c94" stroke-width="1.5"/>
    <!-- crown spikes -->
    <g fill="url(#steel)" stroke="#0a1a2a" stroke-width="1">
        <polygon points="60,55 65,30 70,55"/>
        <polygon points="78,55 83,18 88,55"/>
        <polygon points="96,55 100,8 104,55"/>
        <polygon points="112,55 117,18 122,55"/>
        <polygon points="130,55 135,30 140,55"/>
    </g>
    <!-- helm body -->
    <path d="M55,60 Q100,50 145,60 L150,130 Q100,150 50,130 Z"
          fill="url(#steel)" stroke="#0a1a2a" stroke-width="1.5"/>
    <!-- eye glow -->
    <ellipse cx="82" cy="81" rx="14" ry="6" fill="#a3e8ff" opacity="0.9"/>
    <ellipse cx="118" cy="81" rx="14" ry="6" fill="#a3e8ff" opacity="0.9"/>
    <circle cx="82" cy="81" r="3" fill="#fff"/>
    <circle cx="118" cy="81" r="3" fill="#fff"/>
    <!-- mouth grate -->
    <g stroke="#0a1a2a" stroke-width="1.4" fill="none">
        <line x1="78" y1="115" x2="122" y2="115"/>
        <line x1="80" y1="120" x2="120" y2="120"/>
        <line x1="82" y1="125" x2="118" y2="125"/>
    </g>
</svg>
```

Add a `filter: drop-shadow(0 0 16px rgba(63, 184, 255, 0.4))` and an
`animation: crestGlow 4s ease-in-out infinite` keyframe (vary the shadow
intensity) for a "magical breathing" effect.

### 2. KPI emblem (the 5 stat icons)

The pattern: `radial-gradient` halo + central 3D shape + glow drop-shadow.

```html
<svg viewBox="0 0 64 64" width="64" height="64">
    <defs>
        <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#e8f1f8"/>
            <stop offset="1" stop-color="#5a7a90"/>
        </linearGradient>
        <radialGradient id="halo" cx=".5" cy=".5" r=".5">
            <stop offset="0" stop-color="#3fb8ff" stop-opacity=".6"/>
            <stop offset="1" stop-color="#3fb8ff" stop-opacity="0"/>
        </radialGradient>
    </defs>
    <circle cx="32" cy="32" r="30" fill="url(#halo)"/>
    <!-- shape on top -->
    <path d="M32 6 L36 18 L48 20 L40 30 L42 44 L32 38 L22 44 L24 30 L16 20 L28 18 Z"
          fill="url(#g)" stroke="#0a1a2a" stroke-width="1.2"/>
    <circle cx="32" cy="32" r="6" fill="#3fb8ff" opacity=".8"/>
</svg>
```

Make 5 variants: star (accounts), helm (players), tower (realms), hourglass
(uptime), scroll-with-exclamation (tickets).

### 3. Nav icons (12 sidebar items)

Each is a 24×24 stroke-only icon, `stroke="#3fb8ff"`, `stroke-width="1.5"`.
The CSS gives them the `drop-shadow(0 0 4px var(--cyan))` glow when active.

Recipe examples:
- Dashboard: 4 rounded rectangles in a 2×2 grid
- Realms: globe with horizontal/vertical ellipses
- Accounts: head + shoulders silhouette
- Characters: house with chimney
- Tickets: speech bubble with `M`-shaped tail
- GM Tools: star
- Bans: circle with X
- Logs: rectangle with grid lines
- Status: sun with rays
- Events: sun with curved spokes
- Database: 3 stacked ellipses
- Settings: cog wheel (8-pointed star path)

### 4. Action icons (play, stop, restart, backup)

```html
<!-- Play: filled triangle -->
<polygon points="6,4 20,12 6,20" fill="#fff" stroke="none"/>

<!-- Stop: filled square -->
<rect x="6" y="6" width="12" height="12" fill="#fff" stroke="none"/>

<!-- Restart: arrow with curve -->
<path d="M21 12a9 9 0 1 1-3-6.7" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>
<polyline points="21 3 21 9 15 9" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>

<!-- Backup: 3 stacked ellipses (same as database but smaller) -->
```

These are inside the action buttons; the button background provides the
color, so the icons themselves stay pure white.

### 5. Corner ornaments (panel)

```css
.panel-ornament { position: absolute; width: 24px; height: 24px; pointer-events: none; }
.panel-ornament.tl { top: 0; left: 0; background: linear-gradient(135deg, var(--cyan) 0%, transparent 50%); }
.panel-ornament.tr { top: 0; right: 0; background: linear-gradient(225deg, var(--cyan) 0%, transparent 50%); }
.panel-ornament.bl { bottom: 0; left: 0; background: linear-gradient(45deg, var(--line-cyan) 0%, transparent 50%); }
.panel-ornament.br { bottom: 0; right: 0; background: linear-gradient(315deg, var(--line-cyan) 0%, transparent 50%); }
```

Or for a more decorative effect, use 24×24 SVG with a curved bracket + dot:

```html
<svg viewBox="0 0 100 100">
    <g fill="none" stroke="#3fb8ff" stroke-width="2" stroke-linecap="round">
        <path d="M0 0 L20 0 M0 0 L0 20"/>
        <circle cx="3" cy="3" r="1.5" fill="#3fb8ff" stroke="none"/>
    </g>
</svg>
```

The reference impl uses 4 SVG files (`ornament-tl.svg`, `ornament-tr.svg`,
`ornament-bl.svg`, `ornament-br.svg`).

### 6. Background mist (subtle rune grid)

```css
.bg-mist {
    position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background:
        radial-gradient(ellipse 1200px 700px at 80% 0%,  rgba(63, 184, 255, 0.10) 0%, transparent 55%),
        radial-gradient(ellipse 900px 600px at 10% 100%, rgba(43, 190, 255, 0.08) 0%, transparent 60%),
        var(--bg-0);
}
.bg-vignette {
    position: fixed; inset: 0; z-index: 0; pointer-events: none;
    box-shadow: inset 0 0 200px rgba(0, 0, 0, 0.65);
    background-image: url("data:image/svg+xml;utf8,<svg ...><g fill='none' stroke='%233fb8ff' stroke-width='.4' opacity='.05'><circle cx='100' cy='100' r='40'/><circle cx='100' cy='100' r='70'/><circle cx='100' cy='100' r='90'/><path d='M100 10 L100 190 M10 100 L190 100'/></g></svg>");
    background-size: 280px;
}
```

The rune-grid SVG is data-URL embedded so there's no extra HTTP request.
The opacity is 0.05 — subtle, just enough to add texture.

---

## Activity chart (multi-series, glow lines)

A pure-canvas implementation that draws CPU/MEM/Net as separate glowing
lines + gradients, no charting library needed. ~80 lines of JS.

Key tricks:
- Use `ctx.shadowColor = color; ctx.shadowBlur = 6` for the glow effect
- Use `ctx.createLinearGradient(0, 0, 0, h)` to fill the area under the line with a fading copy
- Maintain a rolling history in `window.__activityHist` with `.push` / `.shift`
- Rescale the y-axis per-series to fit (CPU/MEM are 0-100, Net auto-scales to the data max)

Full code in the reference impl `public/js/app.js` `renderActivityChart()`.

---

## Pitfalls specific to the multi-section pattern

1. **Viewport height assumptions** — the dashboard can be 1200-1500px tall,
   but the screenshot/headless browser may be 600px. **Set explicit
   `min-height` on panels** (200-300px) so the layout doesn't collapse, and
   let the `overflow-y: auto` on the `.main` element handle scrolling.

2. **Canvas elements need explicit dimensions on init** — if you put a
   `<canvas id="activity-chart" class="activity-chart">` in HTML, the canvas
   has 0×0 dimensions until you either set `width`/`height` attributes in
   the HTML or call `chart.clientWidth` after a frame. The reference impl
   does this in the `render*` function called from the socket tick — by
   then the layout is stable.

3. **GM action parser must handle the line format exactly** — GM.log
   format is `<YYYY-MM-DD_HH:MM:SS> Command: <cmd> [Player: <name> (GUID Full: <hex> Type: Player Low: <n>) (Account: <n>) X: <f> Y: <f> Z: <f> Map: <n> (Name) Area: <n> (Name) Zone: <name> Selected:  (GUID Full: <hex> Type: None Low: 0)]`. The regex is `^(\S+)\s+Command:\s+(.+?)\s+\[Player:\s+(\S+)\s+\(GUID Full:.*?Account:\s*(\d+)\)`. Don't try to use `^(\S+)\s+(\S+)\s+Command:...` — the second `\S+` swallows the "Command:" token and the regex fails silently.

4. **realmlist table is 3.3.5a schema** — do NOT include `Region` /
   `Battlegroup` columns. See pitfall #34 in the umbrella skill.

5. **Service icon CDN** — `https://wow.zamimg.com/images/wow/icons/medium/`
   works for class icons but for status-card icons (world/auth/db),
   prefer hand-built SVGs because (a) copyright, (b) some URLs are
   unofficial and break.

6. **Don't autoplay a login sound on connect** — websocket auto-reconnect
   fires every 2-5s on flaky networks; audio becomes annoying. Stick to
   visual indicators only (pulsing dot, status pill).

---

## Responsive behavior

| Viewport | Behavior |
|----------|----------|
| ≥ 1400px | Full 3-column layout (sidebar + main + side) |
| 1100-1400px | KPI row 3-col, panels wrap to 2-col |
| 700-1100px | Sidebar collapses to 64px icon strip, panels single-col |
| < 700px | Sidebar hidden, single-column mobile layout |

```css
@media (max-width: 1100px) {
    :root { --sb-w: 64px; }
    .sb-titles, .sb-section-label, .sb-item span, .sb-badge,
    .sb-spire, .sb-slogan { display: none; }
    .sb-brand { padding: 14px 0; }
    .sb-crest { width: 40px; height: 40px; }
    .sb-item { justify-content: center; padding: 10px; }
}
```

---

## Reference implementation

`/home/rue/wow-servers/valkyriewow/admin-panel/`

- `public/index.html` (~600 lines) — full sidebar + 12 views
- `public/css/style.css` (~1100 lines) — WotLK theme
- `public/js/app.js` (~1000 lines) — view router, Socket.IO, renderers
- `public/assets/` — 30+ hand-built SVGs
- `server.js` — 6 extra endpoints beyond `web-admin-panel.md` (kpis, accounts, characters, bans, gm-actions, db-stats, lua-scripts)
- `docs/server-status.png`, `docs/gm-tools.png` — showcase screenshots
- `README.md` — features, file layout, security notes

Use it as a starting point: copy the `assets/` folder wholesale, paste the
CSS palette as a base, then build the views your admin needs.
