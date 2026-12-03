# Bug-hunt checklist for a plugin review round

Paste the matching sections into each read-only review child's context (one lane per concern, split by file). Each item
is a bug class that has been REAL in our plugins, with the mechanism, so the reviewer knows what to trace. Reviewers
report: id, severity, file:line, quoted lines, player impact, minimal fix, test/repro. Drop style-only items.

## Before dispatching
- List what is actually installed: `ls plugins/ | grep -i <hook>`. A leftover data folder with no jar means the hook
  is inert; findings in it are latent (fix cheaply or drop), never HIGH.
- Grep the last ~20 logs for the plugin's WARN/ERROR lines and `at <package>` stack frames; real spam beats theory.
- Run the unit suite once for a baseline count (Surefire XML totals).

## Lifecycle / persistence
- **Module task lists that only clear on disable** (`track(runTaskLater(() -> use(p)))`): every finished one-shot task
  keeps its Runnable, and the captured `Player` keeps a whole ServerPlayer alive until reload. Don't track one-shots, or
  prune finished ones; capture the UUID and `Bukkit.getPlayer(id)` inside.
- **Listeners built inline and never unregistered** -> N copies after N reloads (SKILL.md pitfall).
- **YAML load that swallows parse errors**: `YamlConfiguration.loadConfiguration` logs and returns EMPTY; any migrate /
  add-missing-defaults / save that follows overwrites the owner's file with defaults. Parse with
  `new YamlConfiguration().load(file)`, and on failure never save; keep the old in-memory config on reload.
- **Corrupt per-player data read as "no data"**: a store that returns empty after a parse error lets the next write
  replace the real file with an empty profile. Remember failed reads; get() throws, put() refuses.
- Full-file rewrites on the main thread, not tmp + ATOMIC_MOVE; a save race where a sync write overlaps an in-flight async
  write on the same tmp file (use one writer + a pending flag).
- Rewards whose "paid" flag is saved on a timer: a crash in the window pays again. Save right after paying.

## Event ordering / cancellation
- **Irreversible side effects at HIGHEST or lower** (inventory swaps on gamemode change, charges): a later HIGHEST
  listener can still cancel. Validate early, commit at MONITOR `ignoreCancelled=true`.
- `ignoreCancelled=true` on events skill plugins cancel and re-apply (EntityDamageByEntityEvent).
- **Async callbacks** (`teleportAsync`, `getChunkAtAsync`, off-thread locate) must re-check online / same world /
  state, and every "busy" flag set before the chain must be cleared on ANY throw and on quit.
- Delayed join tasks must re-look up the player; `addAttachment` on a player who already left leaks.

## Worlds / teleports
- **Cached `Location`s across a world unload or regen**: `Location` holds a weak world ref and on Paper 26.3
  `getWorld()` throws "World unloaded" once it is cleared. Caches keyed by world NAME survive `mv regen`. Store world
  UUID + coords and drop entries on `WorldUnloadEvent`.
- Safe-landing checks: lava in the 3x3 ring at floor, feet AND head height plus the block above the head (fresh chunks
  still have pending lava fluid ticks).
- Cooldowns cleared on quit (relog skips them) or consumed before the teleport result is known.
- **Console-forced forms of player commands** (portals and NPCs that run `rtp force <player>` as console): "forced" must
  only skip cooldowns/lockouts for a real staff player sender, otherwise the portal is an unlimited free teleport.
- Fees taken before an async teleport that can be cancelled (combat tag, WorldGuard): refund on `ok == false`.

## Untrusted text shown to players
- **MiniMessage `escapeTags` is NOT a sanitizer.** A quoted nested tag (`<click:'<click:run_command:'/op me'>>X`) survives it and
  parses to a live click event (reproduced on adventure 5.2 with a 33k-payload fuzz; MyCore 0.2.3 C1). For model/player
  text that goes through a MiniMessage template (AI replies, NPC chat, item names/lore echoed back by an LLM), swap `<`, `>` and
  `\` for look-alikes (`‹ › /`) or insert it as `Component.text` / `Placeholder.unparsed`. Unit-test with the payloads AND a random fuzz over
  the dangerous alphabet that asserts no click/hover/insertion event survives `Text.parse`.
- Anything player-writable that lands in an LLM prompt (item names, lore, book titles, nicknames) is an indirect injection route
  to whatever the reply template renders.
- Per-player maps in a module (cooldowns, histories) need a quit handler; an `HttpClient` needs `shutdownNow()` on disable;
  `sendAsync` can throw synchronously, so clear any "busy" flag in a catch.

## Permissions / money
- ADVANTAGE nodes checked with plain `hasPermission` (LuckPerms `*` grants them): use an exact-node check and
  `default: false` (SKILL.md golden rule 5). Undeclared nodes default to OP.
- Reflective economy `has()` that returns true on reflection failure.
- Listing/price checks that look only at the top item, not shulker/bundle contents.

## Creative containment (per-gamemode inventories)
- **Creative pick-block with data** (`io.papermc.paper.event.player.PlayerPickBlockEvent#isIncludeData`) copies a
  container WITH its contents (anyone's chest). Placing it, then breaking it, hoppers, or a survival "spill contents"
  path turns those items into survival items. Cancel include-data picks for restricted players and clear the inventory of
  any block entity a restricted creative player places (containers, lectern, jukebox, chiseled bookshelf, decorated pot,
  brushable block, campfire).
- Endermen taking creative-placed blocks (EntityChangeBlockEvent, not a falling block) and dropping them on death.
- The window between a gamemode/world change and a delayed reconcile, where creative-tab items land in the survival profile.
- Plugin restore paths (graves, vaults, kits) that insert survival items while the player is in creative.

## Minigames / arenas / isolated player groups
- Restore then archive the stash with no `player.saveData()` in between: a hard crash before the next player save
  brings back the kit inventory and the stash is gone (same for deleting a delivered pending-items file).
- Items in the cursor or 2x2 crafting grid: stashes cover only the inventory, sweeps that skip kit-tagged grid items
  let the kit return to the survival inventory when the grid is closed later. Look for a kit-item backstop outside the arena.
- Queue pairing that re-checks only mode, not combat/dead/jail: the queue becomes a fight escape (and combat tracked
  on EDBEE `ignoreCancelled` misses re-applied melee).
- End-of-match loop with no per-player try/finally: one throw leaks the arena slot and leaves later players mapped to an
  OVER match (commands blocked, recovery skipped).
- Placed-block lists and "slot in use" held only in memory: after a crash the arena keeps the old game's blocks.
- Respawn/kit tasks scheduled a tick later without a still-in-match check wipe a just-restored inventory.
- Kill credit maps (`lastHitBy`) not reset between rounds.
- `PlayerDeathEvent` is cancellable on Paper: MONITOR death handlers that remove zone membership need `isCancelled()`.
- `hideEntity`/`hidePlayer` isolation: dropping a quitter from viewers' hidden sets without `showPlayer` keeps them
  invisible after rejoin (Paper keeps the hide by UUID while the viewer stays online). Potions/area clouds and
  non-player pickups (mobs, hoppers, stack merges) cross group isolation unless filtered.
- Players inside a zone who are NOT members (walked/glided in, failed send-back teleport): the zone tick must eject or
  enrol them, or they become unhittable looters.
- Win money: a walkover minimum alone doesn't stop two accounts farming; check per-opponent/daily caps.

## Protection (starter/newbie PvP, claims)
- Only `EntityDamageEvent` with a causing player is guarded: **splash/lingering potions fire no damage event**
  (`PotionSplashEvent` / `AreaEffectCloudApplyEvent`, harmful-category effects), and player-made fire, lava, TNT
  (`TNTPrimed#getSource`) and bed/anchor blasts have no causing entity. Check both directions: attacker unprotected ->
  protected victim, AND protected attacker -> others who can't hit back.

## Structure capture / restore (houses, schematics, build-in-a-box, regen tools)
- **Restoring a pre-build terrain snapshot over cells the owner changed afterwards is a dupe**: the snapshot still holds
  the chest contents and ores that were there at build time. On teardown restore the snapshot ONLY on cells the build
  itself changed; owner-changed cells are packed with the structure and become air. Restore any snapshot block entity
  that holds items (Container, TileStateInventoryHolder: jukebox, lectern, chiseled bookshelf, decorated pot, shelf;
  campfire items) EMPTY. Put "what goes back on cell k" in a pure helper with tests (ore mined and replaced by cobble
  -> cobble packed, cell air, never ore).
- **Multi-tick teardown/pickup jobs** that empty containers one block per tick let players loot a chest after its
  contents were already saved: empty every container in the click tick that saves them, close open views
  (`getInventory().getViewers()`), and cancel InventoryOpen/InventoryMoveItem on a busy structure.
- "Container holding items -> refuse to clear" checks must cover every TileStateInventoryHolder, not only `Container`.
- A zone that grows by whatever the last pickup captured grows forever: bound it by the plan's blueprint + margins.
- Placed plugin objects (a box/marker block that previews, confirms, picks up, returns to inventory) need an owner
  check on EVERY interaction, not only on break; otherwise any passer-by takes it.
- Selling/listing refusals keyed on a field that the pickup path always nulls ("has contents" = contents position) let
  a packed-with-items structure be sold and its contents deleted: refuse on the stored data itself (customised files,
  contents, staff-granted). The converse breaks just as badly: before keying a NEW refusal on an existing flag, grep
  every writer of that flag. A flag the common path sets unconditionally (every pickup writes custom data) makes the
  refusal block every case, so clear it when nothing really differs from the catalogue (no edits, no items).
- A world that is regenerated (resource world) silently deletes structures built in it: store the world UID with the
  structure, treat a changed UID on load as "gone with the world" (return the item to the owner), and refuse placing in
  regen worlds via a denied-worlds list that staff can't bypass.

## Job runners / delivery
- **A tick-budget job runner that calls `onComplete` (or nothing) when a step throws** treats a half-done job as done:
  the structure flips state, files are deleted, the item is handed out. Give tasks an `onFailed` that leaves the old
  state, protection and files intact and clears `busy`.
- **Items handed back by a delayed task to a captured `Player`**: the player may have left, changed world or be far
  away, and `dropItemNaturally` puts the item on the ground for anyone. Re-look-up the OWNER by UUID (not the clicker);
  if not online, same world, nearby, with room, mark the item pending in durable storage and deliver on join.
- Cosmetics in completion paths (`Fireworks`, events) throw when the plugin is disabling: commit state + save + delivery
  first, cosmetics last, and skip them when `!plugin.isEnabled()`.
- **Data expiry that deletes records of inactive players** must skip anything owned, bound, staff-granted, customised or
  holding contents; only ownerless plain records may expire.
- Ids allocated as `max(existing)+1` reuse a deleted record's id while its folder still exists: persist a `next-id`
  high-water mark and take max(mark, entries, folder names).
- Staff "free take"/`give` paths that create sellable items without a record are money printers: create the record at
  hand-out with `granted=true` (never sellable) and the paid price, and cap sell-back at min(paid, current price).

## Offline simulations / farm credit
- **Learning loot from `EntityDeathEvent#getDrops`** also learns equipment and picked-up items (zombies with
  CanPickUpLoot, piglin/allay inventories, a fox's mouth item): feed a plain diamond block to a farm mob and the sim
  mints it offline. Subtract equipment + inventory before learning.
- Learned drops that the online farm destroys (lava blades, fire, void): scale by what really reached a collector.
- Per-owner caps keyed by the COLLECTOR's claim owner: a hopper just outside the claim gets its own key. Key by the
  farm's own location owner.
- Removing the "away" stamp before checking the collector's chunk is loaded silently loses the whole payout.
- Clock jumps (negative / huge deltas), slot stack limits, crash between the stamp and the catch-up.
