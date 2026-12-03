# Per-player fake blocks (cutaways, previews, x-ray views)

Showing one player a different world (blocks above a layer as air, a ghost preview) with `Player.sendBlockChange(s)`
while the real world never changes. Worked example: MyProtection `editor/EditorUnderground.java` (Claim Editor
underground view: cut everything above a layer inside the edit area for the editing player only).

## Procedure
1. **Pure rules first** (JUnit): start layer (player's Y if underground, else surface - N), clamps to world min/max,
   a block budget (area x height), and what to do over budget (shrink to the core box + margin, then refuse with a
   reason). Aim/drag on the fake plane = intersect the look ray with `y = layer + 1`; a server ray trace hits the REAL
   surface the player can't see.
2. **Send per chunk section from a queue**, a few chunks per tick (`chunks-per-tick` config), so big areas don't spike
   a tick. Record per chunk what you hid (snapshot) for the re-check below.
3. **Keep it applied** — the client re-learns real blocks from three sources:
   - Chunk (re)sends: listen for the chunk being sent/loaded for that player and re-queue the chunk 2 ticks later.
   - Block events (place, break, form, flow, entity-change, explode): re-hide the block **2 and ~6 ticks after** the
     event. `runTask` (next tick start) runs BEFORE vanilla broadcasts the real change, so the real block wins.
   - Changes that fire no Bukkit event (RCON/plugin `setblock`, WorldEdit/FAWE): a periodic re-check (every ~10
     ticks, a few chunks per tick, only while the queue is idle) compares the real world against the snapshot and
     re-sends only blocks that changed and aren't air. packetevents rewriting outgoing block updates is the zero-flicker
     alternative, but adds a dependency and races with your own restore sends.
4. **Restore on every exit path**: toggle off, mode exit, quit, kick, death, world change, plugin disable, and a
   crash (nothing to restore server-side, but the next join must show real blocks: the client reloads chunks on join,
   so just never re-apply without a live session). Re-send real states per chunk from the same queue.
5. **Other players must never see it**: only ever send to the session's player; test with a second bot standing nearby.

## X-ray from above (see through the ground, not a cut)
Goal the owner wants: from the overhead camera see ONLY what players built ("the house laid out underneath"), never
ores, natural caves or structures, and no lag. Worked example: MyProtection 0.2.8 `editor/Xray{Model,View,Live,
Packets,Placed}.java`.

**Performance: hiding every natural block from bedrock up lags the client and the server.** A 100x100 claim was
~634k block changes each way (1.3 MB), 257 section re-meshes, a 220 ms tick, plus a recheck loop. What fixed it
(7.8k changes, 55 KB, 18 re-meshes, ~2.5 ms main thread):
1. **Column trim:** only change a column from its deepest kept/outline block upward; columns with nothing built keep
   their real ground (map context, and any ores stay buried under it).
2. **One `section_blocks_update` per touched section**, restore = resend exactly what was sent (record it).
3. **Off the main thread:** only `getChunkSnapshot` stays on main, spread over ticks; plan + packet build async, send
   through packetevents. Drop a plan that finishes after the view was toggled off/on.
4. **Live changes via a packetevents outgoing rewrite** (block_update / section_blocks_update for that player inside
   the area) from an immutable per-player plan snapshot (netty threads); re-apply the plan right behind a chunk
   resend in the same flush. Keep the event re-hide + periodic recheck only as the fallback when packetevents is
   absent, and log which path runs. packetevents/CoreProtect `provided` deps go LAST in the pom: packetevents bundles
   an Adventure copy that otherwise breaks JUnit.
5. **One owner of the view's fake blocks:** any other path that sends air (old re-hide on a box/claim resize, a
   second view mode) must go through the plan or be skipped while a plan is pending; air the plan never recorded is
   never restored ("real stone doesn't come back after off"). Share one lock between async plan sends and restore.

**Keep model (decide what to KEEP, not what to hide):**
- Natural = terrain list + ALL ores (incl. raw ore blocks, ancient debris, budding amethyst/clusters, spawners),
  vegetation (leaves, grass, flowers, ferns, bushes, leaf litter, saplings, vines, mushrooms, kelp, cane), cobweb,
  dripstone, sculk, lichen, and logs touching non-persistent leaves (natural trees).
- Natural structures: `Chunk#getStructures()` piece boxes, max edge INCLUSIVE (a `max-1` box leaks edge planks),
  dedupe pieces, and add a zone under mineshaft pieces for supports (planks/fence/rail/cobweb/chain only), because
  supports hang below the piece box.
- CoreProtect (soft): player-placed blocks in the area, looked up async, cached per claim, invalidated on block
  events; a placed natural-type block (stone wall, planted flowers) is kept and anchors the outline/trim. API
  `time=0` returns nothing, so pass a long window for "all time".
- No ore id ever leaves the server inside the area: every planned section and every rewritten live packet maps ores to
  their host stone (stone/deepslate/netherrack), including ore floors and ores beside opened air.

**Room shell (what makes a dug base readable):** hiding all stone leaves floating torches; outlining every opening
floods caves and structures with glass. The design that reads as a floor plan:
- Flood only from kept blocks that are underground (not sky-lit), through non-sky-connected air, with a hard radius
  (default 4) and a per-claim cap, never into air touching a structure piece.
- For each reached air cell: the natural block BELOW stays real (floor shows the room shape), natural blocks BESIDE it
  become the outline block (`light_gray_stained_glass`: tinted reads near-black from above, plain glass vanishes),
  natural blocks ABOVE become air, never glass (glass ceilings hide the room).
- Modes `base|all|off`; unquoted YAML `off` parses as boolean false, so accept false as off and quote it in config.

- Limit the see-through area to land the player owns (claim box, no margin): any margin x-rays neighbours' bases and
  ores.

**Prove it with pictures from what the client received**, not from the plan: a bot records every chunk/block/section
packet in the area, a renderer draws top block per column with depth shading + legend, and prints ores on client /
exposed / top-down and glass-topped column counts. Render old vs new and each outline mode, then open every PNG and
judge it. Use a natural-seed scratch world (superflat has no caves/structures) and put the test claim over a
SEED-GENERATED structure: `/place structure` creates blocks without structure references, so `getStructures()` can't
see them and its planks count as built. Measure lag with a bot-side packet counter + MSPT around the toggle, before
and after, on the same claim (MyProtection `test/x-measure.js`, `test/x-pics.{sh,js}`, `test/render-xray.py`,
`test/x-natural.sh`).

## Hiding the HUD during a view mode (game-mode borrow)
There is no API to hide the XP bar/hearts/hunger in survival; the client hides them by game mode:
- **Spectator** hides hotbar, XP, hearts, hunger, but the client then sends almost no input: no swap-hands (F), drop,
  pick-block, hotbar keys (they drive the spectator teleport menu); right-click on a container block IS sent (spectators
  view chests read-only); left-click on a pickable entity is an attack packet the server turns into spectating. Fine
  for a look-only mode, wrong when tools must keep working.
- **Creative** hides XP, hearts and hunger and keeps the hotbar and every control: the right borrow when the player
  still uses hotbar tools.
- Borrow procedure: stash to disk first (game mode included), mark the player (PDC key, survives a crash), switch;
  restore the game mode FIRST on every exit path and on join (before other plugins' join reconcile), inventory
  next, remove the mark last; a startup/join sweep fixes any marked player without a stash.
- Creative hardening, each bot-proven with inventory md5: cancel `InventoryCreativeEvent` (bots can send
  `set_creative_mode_slot` with any item), creative drops (slot -1), `PlayerPickItemEvent`, block damage/instant
  break, container open.
- Per-game-mode inventory plugins swap inventories on `setGameMode` and usually have no off switch. Add a hook in that
  plugin (return early from its game-mode-change and reconcile handlers while the PDC mark is set), and have the
  borrowing plugin refuse the switch unless that hook's version is installed. Prove swaps stay 0 with the real
  inventory plugin and its live config on scratch.

## Bot proof
- Build the fixture with RCON (`fill` a room under a claim), turn the view on, read `bot.blockAt` above the room = air
  while `execute if block` on the server still finds stone, and a second bot sees stone.
- Layer up/down changes the hidden set; off / exit / quit+rejoin / kill -9 restore it in the first bot's view.
- Re-hide checks: another bot places a block in the cut, and RCON setblocks one; sample the editing bot's view every
  50 ms and require air within 2 s (expect one ~50 ms flicker for player placements).
- Chunk re-send: see testing.md (the area must exceed Paper's minimum send radius or nothing unloads).
