# Minecraft 26.x / Paper 26.3 gotchas

Format: rule — why — how to detect. Server jar for reading data/tags: `versions/26.3/paper-26.3.jar` (unzip it; the
top-level `paper.jar` is a bundler). Most of these were hit on the live server (1.20.6 world upgraded to 26.3).

## Blocks, tags, structures
- **Don't trust old block tags. `Tag.DIRT` is only dirt / coarse_dirt / rooted_dirt.** Grass, podzol, mycelium, moss, mud
  moved to `#grass_blocks` / `#substrate_overworld`, so `Tag.DIRT.isTagged(GRASS_BLOCK)` is false. Keep an explicit
  `EnumSet` + the tag (`MyHomes/.../TerrainBlend.java:41`). Detect: read `data/minecraft/tags/block/*.json` from the
  server jar; unit-test the material set.
- **Structure NBT palette entries are `{id, properties}`** (was `{Name, Properties}`); old keys at DataVersion 5023 load as AIR,
  silently. Region-file palettes may also be `{'': 'minecraft:x'}`. Detect: paste with `place template` and look, or count air.
- **Renamed blocks: `chain` is `iron_chain`** (check others the same way). Validate every generated block name with an RCON
  `setblock` before shipping a schematic/generator.
- Vanilla structure files go in `world/generated/minecraft/structure/<id>.nbt` (singular `structure`).
- Block entity data rides in palette BlockStates: restore with `state.copy(loc)` + `setBlockData(rotated)` + `update(true,false)`.
- New 26.x content shows up as unknown cases in enums/switches (poplar wood in 26.3, pale moss): drive behaviour from
  tags/name patterns (`stripped_` + trunk key) rather than hard lists, and re-scan after each MC update.

## Events
- **Paper fires `BlockPlaceEvent` when an axe strips a log.** A "player placed this" tracker marks every stripped natural
  log. Check `e.getBlockReplacedState()`: same trunk before, `stripped_<same>` after = strip, ignore
  (`MyTrees/.../TreeListener.java:123 isStrip`). CoreProtect logs it as break(log)+place(stripped) in the same second.
- `/fill`, `/place`, `/clone` fire no block events and CoreProtect doesn't log them: per-block plugin state (PDC marks,
  history) goes stale in tests that build with commands.

- **Skill/RPG plugins (AuraSkills) cancel `EntityDamageByEntityEvent` and re-apply the damage themselves.** Any listener
  with `ignoreCancelled=true` on that event never sees a real melee hit (combat tag, health bars, death-message killer all
  silently dead; `/damage` from console still works, so command tests pass). Listen on `EntityDamageEvent` and read the
  attacker from `getDamageSource()` (`getCausingEntity`/`getDirectEntity`). Read health one tick later. Protective
  listeners (AFK, vanish, jail, god) must also block the re-applied path. Test with a REAL bot-vs-bot melee hit.

## Worlds, spawn, time, border
- **Worlds without a world clock (nether/end) throw on `setTime` in 26.x** ("Cannot set time in world without world
  clock"). Skip them in any "all worlds" time loop.
- **Vanilla world spawn is GLOBAL** (level.dat `spawn{pos,dimension}` + `paperSpawnDimension`). `execute in <other world> run
  setworldspawn` moves new-player spawn into that dimension. Only run it in the overworld; use Multiverse `mv setspawn` for
  others. Rotation needs yaw AND pitch. Detect: grep level.dat for `paperSpawnDimension`.
- Multiverse re-applies `worlds.yml` `spawn-location` on load, so `/setworldspawn` alone reverts.
- **Day clocks are per world on Paper 26.3** (Multiverse worlds too): `execute in <world> run time set` says
  "Set minecraft:overworld to N" (the clock id) but only moves that world; `time query day` differs per world. Code
  that moves time should still guard against moving one clock twice in a tick. Don't read that reply as "the overworld
  moved": compare `time query day` in both worlds first. Gamerules are per world.
- **Gamerule names are snake_case on 26.x** (`spawn_mobs`, `mob_griefing`, `advance_weather`, `advance_time`,
  `spawn_patrols`, `spawn_phantoms`, `spawn_wandering_traders`; `fire_spread_radius_around_player` replaces doFireTick).
  Old camelCase names give "Unknown or incomplete command"; scripts and configs carrying them silently do nothing.
- **Speeding up the night:** `World#setFullTime(next)` each tick (26.x `setTime` doesn't move the day clock) and clamp
  the step to the next dawn. Set `players_sleeping_percentage` 101 so vanilla never skips over your speed-up, and put
  the old value back on disable. Morning by your own speed-up doesn't clear weather or wake sleepers: clear rain and
  thunder yourself (respect `advance_weather`). Proven in MyEssentials 0.1.66 `sleeping/SleepFeature`.
- **World border is per world** (unlike the clock). Test sites and random teleports must sit inside each world's border
  ("left the confines of this world", items failing to appear).

- **Player data moved to `world/players/{data,stats,advancements}` on 26.x** (`world/playerdata`, `world/stats`,
  `world/advancements` no longer exist on an upgraded world). Tools that swap, import or reset player files by the old
  paths silently do nothing while reporting success. Resolve the 26.x layout first with the legacy one as fallback, and
  fail loudly when neither exists. Detect: `ls world/players/`.

## Items
- **Old (1.20.x) serialized items with enchants fail on 26.3** ("Failed to get element minecraft:levels"). Write Paper's modern
  map format, which `ItemStack.deserialize` takes when `schema_version` exists:
  `DataVersion: 5023, id: minecraft:x, count: n, schema_version: 1, components: {minecraft:enchantments: '{"minecraft:mending":10}'}`.
  Component values are SNBT strings, enchantments have no `levels` wrapper, `custom_name` is a text component (JSON is valid SNBT).
  Detect: grep startup log for deserialize errors after upgrade; give the item and assert with `execute if data`.
- Persist items as bytes (`serializeAsBytes` / `deserializeItemsFromBytes`) — they carry DataVersion and get DataFixed on
  load; YAML `ItemStack` maps from old Bukkit versions are the fragile path.
- Plugin item names should be the `item_name` component (not `custom_name`): not italic, not renamed by anvils; clients
  (Mineflayer) read it from `components`, not `customName`.
- **Armour/off-hand in player/entity NBT live in `equipment.{head,chest,legs,feet,offhand}`**, not `Inventory` Slot
  100-103/-106. Old NBT tools/converters silently miss gear. Bukkit's 41-slot `getContents()` order is unchanged
  (36 main, 36-39 boots..helmet, 40 offhand).
- When importing legacy text into items: JSON text components with `italic:false`, and stamp the old DataVersion so the
  DataFixer upgrades them.

## Entities
- **Attribute modifiers are keyed by `NamespacedKey`**: `new AttributeModifier(key, amount, Operation.ADD_SCALAR)`
  (`MyPets/.../service/PetService.java:287`). Remove by key before re-adding, or a reload stacks them.
  Operation names: `ADD_NUMBER`, `ADD_SCALAR`, `MULTIPLY_SCALAR_1`.
- **A tamed `TamableAnimal` shows its OWNER's scoreboard team on the client**, so TAB/rank prefixes wrap pet names. Client
  learns the owner from the OPTIONAL_UUID metadata field; blank it per viewer with PacketEvents
  (`MyPets/.../hook/OwnerTeamGuard.java`). Server ownership is unaffected. Horses don't inherit teams.
- Display entities (`text_display`, `item_display`, `block_display`) are the hologram/marker tool; no hologram plugin needed.
  Selector `@e[...,dx=0]` never matches them (zero-size box): use `distance=..1`. Tag them for cleanup.
- Packet-only holograms (CMI) aren't entities server-side; they spawn a per-player `interaction` entity when looked at.
- **Paper pins a player's `getBodyYaw()` to the head yaw**, but the client draws the body turning toward the walking
  direction and lagging the head up to 50 degrees. Anything that must sit on the drawn body (wings, backpacks, back
  cosmetics) is visibly rotated off it while strafing or turning the head. Re-compute the drawn body from the per-tick
  position the client itself sent (vanilla `LivingEntity.tick` walk direction + `tickHeadTurn`: 30% ease, 50-degree
  head clamp, 15 while blocking, arm swing snaps to the head). Pure class + JUnit on the cases (diagonal 45, strafe
  clamped at 50, backward = face the head, wrap, teleport reset). Working implementation: MyEssentials `wardrobe/BodyTurn`.
- `mv create ... --no-structures` on a nether kills fortresses/bastions.

## Clients, bots, protocol
- **The server.properties resource pack is sent in the CONFIGURATION phase and fires no Bukkit
  `PlayerResourcePackStatusEvent` for it** (Paper only stores `Connection.resourcePackStatus`). An event-only tracker
  therefore thinks no join-time player has the pack: pack-gated visuals stay hidden for everyone. Fall back to
  `Player#getResourcePackStatus()` when no in-game status was seen; in-game events (discard/reload) still win. Detect:
  zero SUCCESSFULLY_LOADED events logged across a real join while the client has the pack.
- Mineflayer tops out at 26.1, Azalea at 26.2: test bots need **ViaBackwards**. ViaBackwards 26.3->older move packets trip
  "Invalid move player packet" kicks (we cancel that kick for flagged bots: MyCore `BotGuard`).
- ViaBackwards fails to decode ACCEPT_TELEPORTATION for an RCON `tp` of a plain 26.1 bot on some setups -> disconnect.
  Puppet bots (physics off, server-driven) are fine; for plain bots build test sites near spawn instead.
- Mineflayer `dig` crashes on enchanted tools; `bot.dismount()` doesn't reach the server (`minecraft:ride <p> dismount`);
  `vehicle_move` steering is ignored.

## Commands, config, data (any version, hit on 26.x)
- **Other plugins re-register labels at runtime** (WorldGuard took `/god` `/heal`; CMI does it to everything). A plugin
  that must own its labels re-takes them a tick after startup from the CommandMap, with a config skip list for labels
  players rely on elsewhere (AuraSkills `/stats`).
- **SnakeYAML reads bare `on`/`off`/`yes`/`true` keys as booleans**: never use them as message/config keys (use
  `enabled`/`disabled`), and add a resource test that rejects boolean keys.
- **Async work answered after a console/RCON command returns is lost**: for console senders, compute synchronously (or wait a
  bounded time) and reply before returning.
- **Don't assume PAPI's Player/Server expansions are installed**: `%player_name%` stays raw without them. Resolve a few
  built-ins (player_name, displayname, uuid, world, x/y/z, ping, health, online/max) yourself after PAPI runs.
- **Java-serialized data from other plugins (CMI inventories): `ObjectInputFilter` with an EXACT class allow-list** (no
  package or name wildcards), caps on depth/refs/bytes/array length, size-check the base64 before decoding, reject trailing
  data. Unit-test known gadget heads (HashMap<URL,?>, PriorityQueue, TreeMap) are rejected.

## Plugins on 26.x (ecosystem)
- Plugin major upgrades often read a NEW data layout and silently ignore old files: grep startup for `Loaded 0`,
  `not found`, `NoOp` with no ERROR. Find the format by decompiling (testing.md), write a converter, don't hand-edit.
- Holograms in several plugins need PacketEvents 2.14.0+ for 26.3; it coexists with Grim's shaded copy.
- CMI money needs CMIEInjector + VaultUnlocked; providers register late, so resolve Vault lazily.
- Old ClearLagg doesn't run on 26.x (ClearLaggEnhanced); whitelist plugin items whose base material looks like junk
  (a packed home is an `ENDER_CHEST` item), displays, boats, paintings.
