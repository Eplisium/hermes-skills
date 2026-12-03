# Clickable holograms / fake entities on Paper 26.x

- **The vanilla client only targets entities within 3 blocks in survival** (4.5+1 for blocks, 3 for entities; creative is
  further). An `interaction` box placed on a hologram 6 blocks away can never be clicked, even though server-side hover
  (look-direction math) works. Symptom: hover text changes, clicks do nothing.
- **Fix that works:** decide the target server-side (ray vs each line's text rectangle; nearest wins; `rayTraceBlocks`
  for occlusion), then keep ONE per-player `interaction` "click catcher" (`setVisibleByDefault(false)` + `showEntity`,
  `setPersistent(false)`, 0.6x0.6) ~1.5 blocks out on the eye ray while a clickable line is aimed at; move it every 2
  ticks, remove it when the aim leaves. On click, re-run the aim and fire the line under the crosshair (not the entity's
  owner hologram), so overlapping holograms can't steal clicks. Reference: MyEssentials `HologramsFeature`.
- Never size per-line boxes from text length: wide boxes of neighbouring holograms overlap and swallow each other's clicks.
- Text width on a text_display: vanilla glyph advance (most 6 px, i/!/.:, 2, l 3, I/t/space 4, f/k 5) x 1/40 block x scale.
- **Events on 26.3:** right click fires `PlayerInteractAtEntityEvent` first (cancelling it skips `PlayerInteractEntityEvent`);
  left click on an entity fires `PrePlayerAttackEntityEvent`. A left click the client thinks hit nothing arrives as a punch
  packet: Paper only turns it into `LEFT_CLICK_AIR` when ITS OWN ray hits nothing, and that ray sees your catcher, so also
  listen to `PlayerArmSwingEvent` (hand == HAND) as the fallback. Guard with a click cooldown so attack + swing fire once.
- **Inside a WorldGuard-protected region, listen to BOTH `PlayerInteractAtEntityEvent` and `PlayerInteractEntityEvent` at
  LOWEST and cancel them.** WG cancels the At event for non-members, and a cancelled At event makes the server skip the plain
  one, so a listener on only `PlayerInteractEntityEvent` works on a test server and is dead at spawn. WG's entity handlers have
  `ignoreCancelled = true`, so cancelling first also keeps its deny message away. Dedupe by player + tick (one click can reach
  you as two events). WG's `PlayerInteractEvent` (block) handler does NOT ignore cancelled events: clickable blocks need a
  region with `use`/`chest-access` allow. Check any plugin's handler flags with
  `javap -v -p <Listener>.class | grep -A3 RuntimeVisibleAnnotations`.
- **Map art on item frames without a resource pack:** `Bukkit.createMap` once per tile and store the ids in a file (ids are
  never freed), re-attach a `MapRenderer` each start, `GlowItemFrame` + `setVisible(false)` + `setFixed(true)` +
  non-persistent; animate by swapping the map item (`setItem(item, false)`), and `player.sendMap` every frame's maps when a
  player first comes near so the first animation has no blank frames. Transparent pixels (alpha < 128) show the wall.
- **Proving entity UIs with mineflayer:** `bot.activateEntityAt(entity, pos)` clicks an `interaction` box or an item frame
  (hand-written `use_entity` packets break across protocol versions and disconnect the bot); attach `bot._client.on('map')`
  right after `createBot` (maps are sent within 2 s of spawning) and compare the 128x128 colour indexes (`>= 4` = drawn)
  with the source PNG's alpha to prove map art and tile order; sample `data get entity ... item.id` / frame map ids a few
  times mid-animation to prove something moves. Display entities themselves are not visible to you: say so and ask a human.
