# Web Admin Panel for WoW Private Servers

A battle-tested recipe for building a real-time web admin panel for any
TrinityCore / AzerothCore / MaNGOS server. ~500 lines of Node.js backend,
~1000 lines of vanilla frontend, zero build step, real WoW class icons.

The reference implementation lives at
`/home/rue/wow-servers/valkyriewow/admin-panel/` — clone that directory
or copy it as a starting point.

---

## Why build your own

Community panels (AzerothPanel, etc.) are heavy, tied to specific cores, and
hard to extend. A minimal custom panel is a weekend project and gives you
exactly the features you need. The pattern below generalizes — you can drop
in realmlist queries, class icons, and FIFO command pipes for any core
that:

1. Runs as a binary in `bin/authserver` + `bin/worldserver` (TC, AC, MaNGOS)
2. Reads commands from stdin (so a FIFO works for `account set …`, `server info`, etc.)
3. Uses MySQL/MariaDB with the 3-database split (`auth`, `characters`, `world`)
4. Writes logs to `bin/Auth.log` / `bin/Server.log` and (when started with pipe-redirect) `logs/authserver.log` / `logs/worldserver.log`

---

## Operational controls must be visually prominent

**Pitfall: if the command bar is small or hidden in a sidebar, the user will
think commands aren't being sent.** A user reviewing a first-cut admin panel
said "the commands aren't being sent through as console" — but in fact
`sendConsoleCommand` was writing to the FIFO correctly and the worldserver
was responding. The problem was entirely visual: a small `TC>` input was
buried at the bottom of a multi-column layout, cropped off the visible
viewport. The user couldn't see that their typed commands were landing.

**Rule: in a WoW server admin panel, the worldserver command input is the
*primary* control. Treat it like a search bar in a code editor — large,
centered, with the `TC>` prompt and a prominent SEND button. Put it in its
own dedicated "GM Tools" or "Console" view, not crammed into a sidebar or
at the bottom of a dashboard. The Start/Stop/Restart/Backup buttons should
be in a different "Server Status" view, not adjacent to or competing with
the command bar.**

The diagnostic chain if a user reports "commands aren't being sent":
1. Check the server-side log (`logs/worldserver.log`) for the command echo + response.
2. If it's there, the backend is fine — the issue is purely UI visibility.
3. Make the command bar large and obvious, then re-test.

This generalizes beyond WoW: any "primary action" in a backend-control UI
must dominate the layout. If a user can't see it, they can't tell whether
it's broken or just hidden.

---

## Build your own assets — don't reach for external CDNs

When the user asked for a WotLK-themed admin panel, the natural temptation
is to use Blizzard's `wow.zamimg.com` URLs or similar copyrighted assets
for icons, hero imagery, etc. **Don't.** The user explicitly said "please
make all the assets you need" — and for good reason:

1. Copyrighted imagery (the Lich King portrait, official WoW UI elements)
   can't be redistributed freely, even inside a self-hosted admin panel.
2. External CDNs can rate-limit, change URLs, or disappear, breaking the UI.
3. Hand-built SVG assets are tiny, infinitely scalable, theme-consistent,
   and live with your code.

A working hand-built WotLK asset library (helm crest, frost skull, crossed
swords, ice spire, frost rune, 5 KPI emblems, 12 nav icons, 3 server
icons, 4 action icons, 4 corner ornaments) ships with the
`/home/rue/wow-servers/valkyriewow/admin-panel/public/assets/` directory.
Copy the whole `assets/` folder and reuse. **Only exception:** the WoW
**class icons** (`https://wow.zamimg.com/images/wow/icons/medium/class_<name>.jpg`)
are fine to use — they're community-acceptable for tooltips and have been
the unofficial standard for years.

For the full WotLK color palette (extracted from a real reference image)
and the multi-section sidebar admin panel architecture, see
`references/wotlk-themed-admin-panel.md`.

---

## Stack

| Concern | Library | Notes |
|---------|---------|-------|
| HTTP server | Express 5 | |
| Real-time push | Socket.IO 4 | |
| Log tailing | chokidar 5 | **Use `usePolling: true` with `interval: 400`** — `fs.watch` misses events on WSL/network mounts |
| MySQL | mysql2/promise | One pool per database (auth, characters, world) — 2-4 connections each |
| Host metrics | systeminformation | **Only for host-level** (CPU/RAM/disk/net). Use `ps` for per-PID. See pitfall #33 |
| Frontend | Vanilla HTML/CSS/JS | Cinzel font from Google Fonts, no framework, no bundler |

---

## Backend skeleton (the bits that matter)

### 1. Detect the actual binary PID (not the bash wrapper)

The single most useful trick in this whole recipe. `pgrep -f "bin/authserver"`
matches the parent bash + tee pipeline, not the C++ binary. Use:

```js
function pidsFor(name) {
    try {
        const out = require('child_process').execSync(
            `ps -eo pid=,args= 2>/dev/null | awk '$2 == "./bin/${name}" { print $1 }' || true`,
            { encoding: 'utf8' }
        ).trim();
        if (!out) return [];
        return out.split(/\s+/).map(s => parseInt(s, 10)).filter(n => Number.isFinite(n));
    } catch { return []; }
}
```

For per-PID CPU/RAM, just shell out to `ps` (systeminformation's `processLoad`
is unreliable for idle processes):

```js
function processMetrics(pid) {
    try {
        const out = require('child_process').execSync(
            `ps -p ${pid} -o %cpu=,%mem=,rss=,comm= 2>/dev/null`, { encoding: 'utf8' }
        ).trim();
        if (!out) return { cpu: 0, memMb: 0, memPct: 0 };
        const [cpuStr, memPctStr, rssStr] = out.split(/\s+/);
        return {
            cpu:    parseFloat(cpuStr)  || 0,
            memMb:  (parseInt(rssStr, 10) || 0) / 1024,
            memPct: parseFloat(memPctStr) || 0,
        };
    } catch {
        return { cpu: 0, memMb: 0, memPct: 0 };
    }
}
```

### 2. Send commands via the worldserver FIFO

The worldserver reads from stdin. Attach a FIFO before launch and you can
send commands from anywhere. In your start script:

```bash
mkfifo /tmp/ws_input 2>/dev/null
nohup ./bin/worldserver < /tmp/ws_input > logs/worldserver.log 2>&1 &
```

Then in Node:

```js
function sendConsoleCommand(cmd) {
    return new Promise((resolve) => {
        if (!fs.existsSync('/tmp/ws_input')) {
            return resolve({ ok: false, error: 'FIFO not present' });
        }
        // FIFO writes can block if no reader — fire and forget with timeout
        const child = spawn('sh', ['-c', `echo "${cmd.replace(/"/g, '\\"')}" > /tmp/ws_input`], { detached: true });
        let done = false;
        const t = setTimeout(() => { if (!done) { done = true; resolve({ ok: true }); } }, 1500);
        child.on('exit', (code) => { if (done) return; done = true; clearTimeout(t); resolve({ ok: code === 0, code }); });
        child.on('error', (e) => { if (done) return; done = true; clearTimeout(t); resolve({ ok: false, error: e.message }); });
    });
}
```

**Useful commands to expose as quick-buttons:**
`server info`, `server motd`, `server plimit`, `server debug`, `account online`,
`server save`, `server corpses`, `reload all`, `announce <message>` (which
under the hood is `server message <message>`).

### 3. Live log streaming (chokidar byte-position tracking)

`chokidar`'s `change` event fires when the file is touched; you read only the
**new bytes** since your last position. This survives log truncation too
(the `if (newSize < position) position = 0;` branch).

**The naive version races.** `chokidar` can fire `change` events faster than
your read stream can drain them (e.g. worldserver flushing 50KB of log lines
during map load). If a second `change` fires while the first read is still
in progress, your `position = newSize` assignment at the end of the first
read clobbers the second read's `start` offset — silently skipping bytes.
The symptom is **log lines vanishing from the live console** during heavy
output. **Fix: serialize reads with a `reading` flag** that defers the next
read until the current one finishes:

```js
function ensureLogWatcher(filePath, label) {
    if (!fs.existsSync(filePath)) try { fs.writeFileSync(filePath, ''); } catch {}
    if (logWatchers.has(filePath)) return logWatchers.get(filePath);

    let position = 0;
    let reading = false;            // serial read lock
    let pending = false;            // a change arrived while we were reading
    try { position = fs.statSync(filePath).size; } catch {}

    const w = chokidar.watch(filePath, { usePolling: true, interval: 400, persistent: true });
    const drain = () => {
        if (reading) { pending = true; return; }
        reading = true;
        let newSize;
        try { newSize = fs.statSync(filePath).size; } catch { reading = false; return; }
        if (newSize < position) position = 0; // truncation
        if (newSize === position) { reading = false; return; }
        const stream = fs.createReadStream(filePath, { start: position, end: newSize, encoding: 'utf8' });
        let buf = '';
        stream.on('data', (chunk) => {
            buf += chunk;
            const lines = buf.split(/\r?\n/);
            buf = lines.pop();
            for (const line of lines) {
                if (!line) continue;
                io.to('log-stream').emit('log', { file: label, line, ts: Date.now() });
            }
        });
        stream.on('end', () => {
            position = newSize;
            reading = false;
            if (pending) { pending = false; setImmediate(drain); }   // drain the deferred read
        });
    };
    w.on('change', drain);
    const entry = { watcher: w, position, subscribers: 0 };
    logWatchers.set(filePath, entry);
    return entry;
}
```

The `pending` flag captures the fact that a `change` came in while we were
busy. `setImmediate(drain)` runs the next read on the next tick of the event
loop, after the current stream has fully closed. Verified working for
worldserver bursts of 5–50KB of log output in a single tick.

### 4. Online players query (3.3.5a schema)

```js
const [rows] = await dbPool.query(`
    SELECT
        c.guid, c.name, c.race, c.class, c.level, c.zone, c.map, c.totaltime,
        c.online, c.gender,
        g.name AS guild
    FROM characters c
    LEFT JOIN guild_member gm ON gm.guid = c.guid
    LEFT JOIN guild g ON g.guildid = gm.guildid
    WHERE c.online = 1
    ORDER BY c.level DESC, c.name ASC
    LIMIT 200
`);
```

The `LEFT JOIN` to `guild` gives you guild names. AzerothCore's `guild_member`
column is `guid` (not `charid` like retail). MaNGOS-classic cores use
`guild_member.guid` too. Verify with `DESCRIBE guild_member;` if unsure.

### 5. Realmlist query — 3.3.5a columns only

**Do NOT** include `Region` / `Battlegroup` — they don't exist in 3.3.5a and
the query fails silently (empty result, no error). See pitfall #34.

```sql
SELECT id, name, address, localAddress, localSubnetMask, port,
       icon, flag, timezone, allowedSecurityLevel, population, gamebuild
FROM realmlist
```

### 6. Background emitters (polling + push)

```js
async function tick() {
    const status = await getStatus();
    io.emit('status', status);
    const players = await getPlayers();
    io.emit('players', players);
}
setInterval(tick, 2500);   // 2.5s status + players
// 2s for host metrics (CPU/RAM sparklines)
```

Polling at 2.5s is plenty — humans can't read faster than that, and
Socket.IO pushes the updates to all connected clients for free.

---

## Frontend skeleton (the bits that matter)

### 1. Real WoW class icons

Blizzard's official CDN serves them at:
`https://wow.zamimg.com/images/wow/icons/medium/class_<name>.jpg`

Working names: `class_warrior, class_paladin, class_hunter, class_rogue,
class_priest, class_deathknight, class_shaman, class_mage, class_warlock,
class_druid, class_demonhunter`. The `.jpg` (not `.png`) variants are the
medium-size rounded ones used by Wowhead/WoWHead. Add a `onerror` fallback
to a generic icon in case a future name breaks.

```js
const classIcon = (cls) =>
    `https://wow.zamimg.com/images/wow/icons/medium/${CLASS_INFO[cls]?.icon || 'class_warrior'}.jpg`;
```

### 2. WoW class colors (Wowhead-canonical)

Use these exact hex values — they match every WoW UI site and the in-game
class color tooltips:

```js
const CLASS_INFO = {
    1:  { name: 'Warrior',      color: '#C79C6E', icon: 'class_warrior' },
    2:  { name: 'Paladin',      color: '#F58CBA', icon: 'class_paladin' },
    3:  { name: 'Hunter',       color: '#ABD473', icon: 'class_hunter' },
    4:  { name: 'Rogue',        color: '#FFF569', icon: 'class_rogue' },
    5:  { name: 'Priest',       color: '#FFFFFF', icon: 'class_priest' },
    6:  { name: 'Death Knight', color: '#C41F3B', icon: 'class_deathknight' },
    7:  { name: 'Shaman',       color: '#0070DE', icon: 'class_shaman' },
    8:  { name: 'Mage',         color: '#69CCF0', icon: 'class_mage' },
    9:  { name: 'Warlock',      color: '#9482C9', icon: 'class_warlock' },
    10: { name: 'Druid',        color: '#FF7D0A', icon: 'class_druid' },
    11: { name: 'Demon Hunter', color: '#A330C9', icon: 'class_demonhunter' },
};
```

### 3. Sparkline canvas (no charting library needed)

```js
function Spark(id, color) {
    const c = document.getElementById(id);
    const ctx = c.getContext('2d');
    let data = [];
    const max = 60;
    return {
        push(v) {
            data.push(v);
            if (data.length > max) data.shift();
            const dpr = window.devicePixelRatio || 1;
            const w = c.clientWidth, h = c.clientHeight;
            if (c.width !== w * dpr || c.height !== h * dpr) {
                c.width = w * dpr; c.height = h * dpr;
            }
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            ctx.clearRect(0, 0, w, h);
            if (data.length < 2) return;
            const maxV = Math.max(...data, 1);
            const minV = Math.min(...data, 0);
            const range = Math.max(1, maxV - minV);
            const stepX = w / (max - 1);
            const grd = ctx.createLinearGradient(0, 0, 0, h);
            grd.addColorStop(0, color + '55');
            grd.addColorStop(1, color + '00');
            ctx.beginPath();
            ctx.moveTo(0, h);
            data.forEach((v, i) => {
                const x = i * stepX;
                const y = h - ((v - minV) / range) * (h - 4) - 2;
                if (i === 0) ctx.lineTo(x, y); else ctx.lineTo(x, y);
            });
            ctx.lineTo(w, h);
            ctx.closePath();
            ctx.fillStyle = grd;
            ctx.fill();
            ctx.beginPath();
            data.forEach((v, i) => {
                const x = i * stepX;
                const y = h - ((v - minV) / range) * (h - 4) - 2;
                if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            });
            ctx.strokeStyle = color;
            ctx.lineWidth = 1.5;
            ctx.stroke();
        },
    };
}
```

### 4. Cinzel font for fantasy feel

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600;700;900&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
```

Cinzel is the closest free Trajan Pro analog. Use it for all headings and
KPI values; Inter for body text; JetBrains Mono for the console and code
snippets.

### 5. WoW-themed CSS variables (drop-in palette)

```css
:root {
    --bg-0:        #07060a;
    --bg-1:        #100c14;
    --bg-card:     #1c1520;
    --line:        #3a2a4a;
    --text:        #e9e2f0;
    --text-dim:    #998aac;
    --gold:        #ffd100;
    --gold-2:      #ffb800;
    --gold-deep:   #a8740a;
    --alliance:    #4d8eff;
    --horde:       #d83030;
    --epic:        #a335ee;
    --rare:        #4a90e2;
    --good:        #5fd160;
    --warn:        #ffb845;
    --bad:         #ff5757;
    --font-display:'Cinzel', Georgia, serif;
    --font-body:   'Inter', system-ui, sans-serif;
    --font-mono:   'JetBrains Mono', Consolas, monospace;
}
```

Add a subtle SVG rune/sigil background pattern:
```css
.bg-overlay {
    position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background-image: url("data:image/svg+xml;utf8,<svg ...><g fill='none' stroke='%23ffd100' stroke-width='.5' opacity='.045'><path d='M100 0 L100 200 M0 100 L200 100 ...'/><circle cx='100' cy='100' r='60'/></g></svg>");
}
```

---

## Start/Stop wiring

Just call the existing scripts from the `valkyrie-wotlk-server` skill, or
your own:

```js
function runScript(name, args = []) {
    return new Promise((resolve) => {
        const script = `/path/to/scripts/${name}`;
        exec(`bash ${script} ${args.map(a => `"${a.replace(/"/g, '\\"')}"`).join(' ')}`,
            { cwd: '/path/to/server', timeout: 90_000 },
            (err, stdout, stderr) => {
                resolve({ ok: !err, code: err?.code ?? 0, stdout, stderr });
            });
    });
}

app.post('/api/start',   async (_req, res) => res.json(await runScript('start-server.sh')));
app.post('/api/stop',    async (_req, res) => res.json(await runScript('stop-server.sh')));
app.post('/api/restart', async (_req, res) => {
    const stop = await runScript('stop-server.sh');
    setTimeout(async () => {
        const start = await runScript('start-server.sh');
        res.json({ stop, start });
    }, 4000);  // 4s grace for DB connections
});
```

For Start/Stop/Restart, **always show a confirmation modal** in the UI —
they kick all players off the server.

---

## systemd service (auto-start on boot)

```ini
# /etc/systemd/system/wow-admin.service
[Unit]
Description=WoW Server Admin Panel
After=network.target

[Service]
Type=simple
User=YOUR_USER
WorkingDirectory=/home/YOUR_USER/wow-servers/YOUR_REALM/admin-panel
ExecStart=/usr/bin/node server.js
Restart=always
RestartSec=3
Environment=PORT=8088

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now wow-admin
```

---

## Production checklist

- [ ] Bind to `0.0.0.0` (or your LAN interface) — default in the example
- [ ] Add basic auth or a reverse proxy with auth if exposing to the internet
- [ ] Use a non-default port (8088 is fine; 80/443 require root)
- [ ] Test the FIFO command path BEFORE relying on it — if the worldserver
      wasn't started with a FIFO, `sendConsoleCommand` returns
      `{ok: false, error: 'FIFO not present'}`
- [ ] Test stop/start cycles — if the worldserver hangs on SIGTERM, your
      `stop-server.sh` should escalate to SIGKILL after 5 s (the
      `valkyrie-wotlk-server/scripts/stop-server.sh` does this)
- [ ] Set `LogsDir` correctly in your server's `.conf` files — TC writes to
      stdout OR to `LogsDir` depending on whether stdout is a TTY. See
      pitfall #21 in the umbrella skill.

---

## Reference: working implementation

`/home/rue/wow-servers/valkyriewow/admin-panel/`

- `server.js` — 510 lines, full backend (Express + Socket.IO + chokidar + MySQL)
- `public/index.html` — full dashboard layout
- `public/css/style.css` — 750 lines of WoW-themed styling
- `public/js/app.js` — frontend logic with sparklines, command bar, history
- `README.md` — features, file layout, security notes
- `docs/screenshot.png` — preview

---

## Socket.IO console bug — `subscribe-logs` is opt-in

A user reviewing a working console said "the console commands aren't being
sent through" — but the server was actually responding to every command.
The bug was purely a Socket.IO subscription mismatch. **The fix is one
line in `app.js` on connect, but you have to know to write it.**

Socket.IO rooms are opt-in. If your server does
`io.to('log-stream').emit('log', ...)`, that event goes **only** to sockets
that have explicitly joined the `log-stream` room. The default room is
fine for `io.emit(...)` (broadcast to all), but `.to(room).emit(...)`
silently drops to anyone not in the room — no error, no warning.

**Server side** (already correct in the recipe above):
```js
io.to('log-stream').emit('log', { file, line, ts: Date.now() });
```

**Client side — the missing piece:**
```js
socket.on('connect', () => {
    socket.emit('subscribe-logs');        // ← join the log-stream room
    setConn('connected', 'Live');
});
```

**Server handler** (one-time, in the `io.on('connection')` block):
```js
io.on('connection', (socket) => {
    socket.on('subscribe-logs', () => {
        socket.join('log-stream');
    });
});
```

**Symptom chain when this is missing:**
1. Initial load fetches `/api/logs/worldserver` (last N lines) — visible.
2. User types first command, sees it echo + response. Looks fine.
3. User types second command — command is sent, response appears in the
   server log, but **the UI never receives the response event**.
4. User reports "commands aren't being sent" — but actually every command
   after the first is being silently dropped at the Socket.IO layer.

**Diagnostic chain if a user reports "commands aren't being sent":**
1. Check `logs/worldserver.log` for the command echo + response.
2. If present, the backend is fine. Confirm the server is using
   `io.to('log-stream').emit(...)` and the client joined the room.
3. If absent, the FIFO writer is broken — check the FIFO path and
   `sendConsoleCommand`.

**Lesson:** any time you introduce a custom Socket.IO room, the client
must opt in. `io.emit(...)` is broadcast to all by default, but `.to(room)`
is not. The `emit('subscribe-<topic>')` handshake is the canonical pattern.

---

## AI-generated assets (real art, not hand-drawn)

The skill's pitfall #36 recommends hand-built SVGs to avoid copyrighted
art. That advice still holds for **literal re-distributions of Blizzard
imagery**. But for **hero/banner art, decorative elements, KPI emblems,
and class-style icons**, a much faster and more "authentic-looking" path
is AI image generation. The user explicitly said:

> "I think we need some real assets, like pictures and such. You can use
> image gen for that, please. We need this looking very authentic."

**Tool:** `~/.local/bin/openrouter-img` (the `openrouter-image-gen` skill).
Default model: `google/gemini-3.1-flash-image-preview` (~$0.50/M input,
~$3/M output) — fast, cheap, and great at fantasy/medieval style.

**Prompt template for a WotLK-themed asset:**
```bash
~/.local/bin/openrouter-img \
    "Frost Lich King helmet icon, dark blue steel and ice-blue glowing \
     runes, frontal view, centered, no background, fantasy art style, \
     square aspect ratio" \
    -o public/assets/generated/hero-crest.png
```

**Prompt tips for game-themed UI assets:**
- "frontal view, centered, no background" — clean alpha-blendable PNG
- "icon style, square, isolated on transparent" — for KPI/nav icons
- "banner aspect ratio, panoramic, dark moody lighting" — for hero banners
- "fantasy art / digital painting / 3D render" — style hints
- "ice, frost, blue glow, steel, medieval, dark fantasy" — WotLK flavor
- For class icons, name the fantasy: "undead death knight helmet on fire,
  cyan runes, square icon" beats "WoW death knight class icon" (the latter
  might pull from training data and look like a copy).

**Asset categories that AI gen handles well:**
- Hero banner scenes (Lich King on throne, frozen citadel, battlefield)
- Hero crests (helm portraits, faction emblems)
- Decorative elements (frost runes, arcane sigils, kingdom maps)
- Class-style icons (NOT pixel-perfect Blizzard ones, but fantasy analogs)
- Server / location icons (frost tower, key/lock, database tower)
- Avatar portraits (hooded lich king admin, GM character portraits)

**Asset categories that should stay hand-built SVG:**
- Action icons (play, stop, restart, backup) — too tiny to AI-gen well
- Status pills / dots — SVG is simpler and more consistent
- UI corner ornaments — need pixel-perfect alignment
- Loading spinners / progress bars — programmatic, not art
- Charts / sparklines — canvas-drawn, not images

**Workflow for a 20-asset themed panel:**
1. List every asset you need (hero, 11 class icons, 3 server icons, 5 KPI
   emblems, 1 avatar — that's 21 in the reference impl).
2. Write one prompt per asset, varying only the subject and one or two
   style words. Batch the calls in parallel:
   ```bash
   for prompt in "warrior helm" "paladin helm" "death knight helm"; do
       ~/.local/bin/openrouter-img "WotLK class icon: $prompt, frontal, \
           no background, square, fantasy" \
           -o public/assets/generated/class-${prompt// /-}.png &
   done
   wait
   ```
3. Review the outputs — AI gen is 80% there, but some assets will need
   re-prompts (especially hands, faces, anything with text).
4. Replace `<img src="/assets/old.svg">` with
   `<img src="/assets/generated/new.png">` and bump the rendered size up
   (64×64 → 96×96 for hero crests, 44×44 → 56×56 for KPI emblems) — AI
   art has more detail to show off than the simpler SVGs.

**Integration tip:** keep both the SVG fallback directory (`/assets/`) and
the AI PNG directory (`/assets/generated/`). If the AI gen ever fails on
a future build, the SVG path still works.
