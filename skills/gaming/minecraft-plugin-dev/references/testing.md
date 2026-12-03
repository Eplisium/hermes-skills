# Testing Paper plugins

Three layers, cheapest first: JUnit -> scratch server + bot -> live check. Examples: `~/projects/*/src/test`,
`~/mc/server/bot/*-test.js`, `~/projects/MyCore/TESTING.md`, `~/mc/server/scripts/core-smoke.py`.

## Build-target discovery before regression tests

1. Read the repository's build wrapper and module declarations before choosing test commands. For Gradle, use `./gradlew projects` and fully qualified task paths; directory names need not equal project names, and abbreviations can become ambiguous when sibling modules exist.
2. In the MyEssentials fork, the upstream `Essentials/` directory maps to `:EssentialsX`; select `:EssentialsX:test :EssentialsCustom:test` for changes spanning the base and custom module. Use the repository's configured JDK and verify task discovery before distributing commands to workers.
3. Preserve the test process exit status, then aggregate test-result XML by module, including failures, errors and skips. Record Gradle's executed versus `UP-TO-DATE`/cached task outcomes: existing XML plus a successful incremental invocation is baseline evidence, not proof that every test executed afresh. For the final combined release gate, force the relevant test tasks to execute and tie the resulting reports to the reviewed commit. A task-selection failure executes no regressions; do not count it as a failing behavioral baseline or infer success from a later shell command.

## Integrated release evidence

- Run the repository's full build wrapper as well as focused tests before release. In MyEssentials, `scripts/build.sh` also checks upstream test-source style: passing JUnit does not imply passing `checkstyleTest`. Fix required final-local declarations and lambda formatting rather than disabling checks.
- Separate reported check counts from distinct defects: a harness can record both an assertion failure and its enclosing stage failure for one bug. Aggregate the machine-readable results, retain baseline/candidate artifact hashes, and label intermediate builds explicitly; an intermediate green run does not verify later integrated changes or deployment.

## Unit tests (JUnit; use the repository's Maven or Gradle wrapper)
- **Design for it: pull logic into pure classes** with no Bukkit types, behind small interfaces. Examples:
  `TradeSettlement.settle(offer, Bank, Env)` with a fake bank (`MyPets TradeSettlementTest`), `Migrations` on
  in-memory YAML (`MyCore config/MigrationTest`), `InvMath`, `WildMath`, `ResetSchedule`, `MarketRules`,
  `Woods.isTrunk/isStrip` (`MyTrees WoodsTest`), SQLite with `jdbc:sqlite::memory:` (`HubStore.memory()`).
- **Resource tests catch most deploy bugs**: every bundled YAML parses; every schema key has a default in range
  (`ConfigDefaultsTest`); every message key the code uses exists in messages.yml and every prefix resolves
  (`MessagesPrefixTest`, `ResourcesTest`); menu slots fit the inventory and don't collide (`MenuSpecTest`);
  module YAML/text keys/command payloads all present (`HubFoundationTest`-style).
- **Migration tests use a copy of the REAL live config** as fixture, assert values survive, then run twice: the second
  start must do nothing and write no second backup.
- **Regression test per fixed bug** (`MyPets ReviewRegressionTest`).
- **Test cancellable inventory delivery through the actual command/listener entry point.** Mock Bukkit/player/inventory boundaries, retain real claim accounting and event construction, and assert item + money + XP + usage conservation. A cancelled `openInventory` returns null and need not emit a close event; test fallback and a later/reentrant close against the same drained inventory to detect duplicates. In the EssentialsCustom Gradle module, tests that load `MyEssentials` or its event bridge need `testImplementation project(':EssentialsX')`; its production `compileOnly` dependency otherwise leaves `net.ess3.api.IUser` missing at test runtime.
- **Exercise every destructive grave entry point against live GUI state.** Helper-only close-then-read tests do not establish that expiration uses that helper. Invoke the real expiration method with real close/persist listeners, mock only Bukkit/item serialization boundaries, and assert no world drops after empty zero-XP removal, current rather than stale nonempty contents, and harmless repeat/late-close callbacks. Preserve a normal-drop control so suppressing all output cannot pass.
- **EssentialsX-fork tests can't prove a permission ALLOW path:** `User#isAuthorized` returns false for every node while
  `Essentials.TESTING` is set, even when the MockBukkit player has the attachment (`hasPermission` true). Test the refusal
  and the feature-off path in JUnit, leave a comment explaining the gap, and prove the allow case with a bot.
  Don't burn time on fresh senders or attachment tricks; the answer is hard-wired, not cached.
- Can't unit-test (needs a running server): anything touching `Bukkit.*`, `ItemStack` meta/components, registries/`Tag`,
  `Material.getKey()` registry lookups beyond enums, PacketEvents types (static data types need PacketEvents' runtime
  initialised), world/chunk APIs, events firing. Cover those with the live/scratch layer; keep that code thin.

## Failure-path regression matrix

Trace the real entry point and storage/callback boundaries first, then select deterministic cases from this matrix. These are acceptance criteria, not claims that an implementation has passed them.

- **Batch claims:** inject failure after an earlier successful item or money operation; assert either whole-batch rollback or recoverable ownership of every completed operation. Single-item transaction tests do not establish batch atomicity. Also replace/fail the transaction connection after a successful mutation: reconnecting stores can expose a fresh autocommit connection while helpers silently leave the outer transaction. Pin helpers to the caller's connection and read back every item/amount, then verify retry and duplicate claims. Real SQLite connections plus an injected JDBC replacement boundary prove this invariant without claiming a live MySQL reconnect test.
- **Cross-store returns:** fail the destination insert after enqueueing; assert the source remains recoverable until durable acknowledgement, then retry and check that only one destination record exists. Recovery logs alone do not prove automatic recovery.
- **Shutdown compensation:** finish a claim while the recipient is offline or a deposit is rejected, then drain shutdown; verify restoration completes before the executor and database close.
- **Copied inventory views:** change the real container while a copy is open, then exercise cursor, inventory, drop and administrative-transfer paths. Count world item entities too; reclaiming only from the cursor/player inventory misses irreversible drops.
- **Snapshot/session ordering:** deliberately run an older save or load callback after a newer one, including quit/rejoin and disable/re-enable. Assert the persisted state and active session remain current; mutual exclusion alone does not establish snapshot order.
- **Cancellation and payout outcomes:** test immediate and delayed teleport cancellation, failed GUI opening, and rejected monetary rewards. Assert actual position, delivery and balance changes rather than dispatch booleans or success messages; retry must not replay already-successful steps.
- **Reward acknowledgment:** instrument the actual local money/item handler or await a verified upstream API outcome; Bukkit dispatch `true` is only handled status. Persist a per-step cursor and an in-flight marker before effects. Retry known rejections, but hold interrupted/exceptional effects for reconciliation instead of paying twice. Verify a reload after a successful earlier step and before a rejected later step; suppress subsequent reward notices until delivery resumes. Inspect the installed crate API version rather than assuming legacy `getKeyManager` methods.
- **Alternate authorization routes:** compare direct commands with GUI navigation for online and offline targets, testing owner access, ordinary denial, target exemptions and explicit staff bypass. Permission to open the parent menu does not authorize its destination.

## Async teleport regression fixtures
- Exercise the real teleport coordinator with controllable PaperLib chunk/arrival futures and mocked server/economy boundaries; assert pending-before-arrival, false/exceptional outcomes, charge ordering and queued-warmup cancellation. Keep arrival and settlement futures distinct so charge errors are observable.
- For lifecycle callbacks, control both the pending chunk future and a queued main-thread scheduler. Exercise disable before chunk completion and disable after completion but before the queued task; then re-enable, start a newer request for the same UUID, deliver the old callback, and prove a duplicate request remains blocked until the newer request completes. Mock the Bukkit world/material adapter rather than the safe-spot rules, and keep a successful active control so suppression cannot pass because the fixture never finds safe terrain.
- Hold a strong `World` reference in fixture fields: Bukkit `Location` holds a weak reference, so an inline `new Location(mock(World.class), ...)` can fail intermittently with `World unloaded` after GC.
- Set `Essentials.TESTING = true` before initializing `LocationUtil` in MockBukkit fixtures; its material transparency initialization otherwise calls unimplemented legacy registry APIs. Close static mocks even when setup fails.

## Scratch servers

A scratch server keeps the config, messages and menu files an EARLIER jar wrote: a suite then tests yesterday's
defaults and new config keys read as 0. Delete the plugin's default files on every install of a new jar (keep the
files a suite rewrites on purpose and the player data). Tick-time questions: `references/tick-profiling.md`.
- Copy the server to `~/.hermes/cache/scratch/<suite>` with one port pair per suite (e.g. game 25600 / RCON 25601;
  we used 25598/25599 ecrates, 25600 econ, 25610 chestsort, 25620 mana, 25630 trees). `online-mode=false`, no auth plugin,
  so you can join any number of throwaway bot names (trading, auctions need 2+ players).
- Include only the plugins under test + their hard/soft deps (Vault/VaultUnlocked + economy provider, PAPI, LuckPerms,
  PacketEvents, ViaVersion/ViaBackwards for bots).
- **Features that move players between worlds or game modes also need live's world/inventory/combat plugins on scratch**
  (Multiverse-Core + Multiverse-Inventories with live's groups, the per-gamemode inventory module, the combat-tag plugin,
  the claims plugin's PvP config). Without them an e2e can pass 100% while live would wipe or reset players: copy the
  live jars and configs in and rerun before deploying. The reverse matters too: a plugin the scratch base still carries
  but live has retired keeps acting during a run (an old graves plugin handing an expired grave's items and XP to a bot
  minutes after its death), so remove such jars in the suite's prep step.
- **A suite longer than the foreground terminal limit runs as its own background call with notify, writing to a log
  file.** Do stop, jar install, prep, start and the plugin's enable-line check in one foreground call first. A foreground
  chain that times out dies somewhere in the middle: the server may be left stopped, the new jar may not be installed,
  and the next run then tests the old build. Poll the log for the suite's FAIL and RESULT lines.
- **Boot scratch once with a copy of the live config and messages before deploying a new feature.** A suite's prep writes
  a config that already contains the new block, so it never shows what happens when the block and the message keys are
  missing, which is the state of the live files. Switch off anything in that config that talks to outside services.
  For a schema change, also boot scratch on a copy of the live plugin DB:
  `sqlite3 "file:<live>/pets.db?mode=ro" ".backup <scratch>/plugins/<P>/pets.db"` (back up the scratch DB first). Check
  the enable line's row count, `meta schema` and the new columns. A unit test on a hand-built old-schema file does not
  prove that the real rows migrate.
- **Pass the server folder and its port inline on every command, and make the harness refuse a mismatch.** Exported
  shell variables persist between tool calls and can be changed under you when several builders work on one machine: a
  suite then keeps the right folder but connects its bots to another builder's scratch server. Have the scratch script
  and the bot library compare `server-port` in `<folder>/server.properties` with the port variable and exit on a
  difference. Never `require()` a suite's entry script to syntax-check it: it runs the suite. Use `node --check`.
  The same goes for debug switches (`DEBUG=1`, `STOP_AFTER=...`): set them inline on the one command, never `export`
  them, or every later full run silently stops early. A `terminal(background=true)` job does not see variables
  exported in earlier calls, so put every `export S=... PROT=... NODE_PATH=...` inside the background command itself.
  Without it node fails at once with `Cannot find module 'mineflayer'`.
- **A kill, damage or death test must wait out the teleport invulnerability first** (Essentials
  `teleport-invulnerability`, 4-5 s after every teleport and join): `minecraft:kill` inside that window does nothing,
  and every later "items came back" check then passes without a death. Assert the death itself (respawn event).
- **Leave out of the error scan the server's own Mojang profile lookups timing out** (`Couldn't look up profile
  properties` with a `MinecraftClientException` stack): offline-mode bot names and player-head items trigger them, and
  no plugin frame is in the stack. Drop the whole timestamped entry, not single lines.
- First commands: `minecraft:difficulty peaceful` (flat-world slimes kill idle bots; dropped items look like a plugin
  item-loss bug — check chat for "was slain" first), then `minecraft:forceload add` the test area BEFORE any `fill`/`setblock`. Wait for loading and verify the platform before positioning bots; remote chunk edits can otherwise fail without preparing the fixture. A `fill` into an unloaded chunk fails, so mobs placed there fall into the void and die ("fell from a high place" in the log), which then reads as a plugin marking a pet dead.
- RCON client for scratch: export `RCON_HOST/RCON_PORT/RCON_PASSWORD` and use `scripts/mc.py rcon` (the live
  `rcon.sh` reads the live server.properties).
- **Stop the owned scratch JVM cleanly and wait for exit before replacing its plugin folder**: a running plugin saves on shutdown and overwrites edits. Send `stop` through retained stdin or the fixture's RCON client, wait with a bounded timeout, and record the actual exit code in `finally`. Verify the exact PID and cwd before any escalation; do not default to SIGKILL or process-name-wide termination.
- **Before/after**: give the test a MODE switch and run it against the old plugin first. The baseline proves the bug; the
  same cases prove the fix (TreeAssist 49/75 vs MyTrees 85/86).

## Mineflayer bot harness (`~/mc/server/bot/`)
- Client version 26.1 via ViaBackwards; `physicsEnabled:false`. Puppet: never let Mineflayer move; plan with
  `bot.pathfinder.getPathTo()`, walk with RCON `minecraft:teleport` steps, aim with `tp <bot> x y z facing X Y Z` plus a few
  `look` packets (physics off sends none). Wait for the server to confirm the teleport (read `data get entity <bot> Pos`)
  before acting.
- Plain (non-puppet) scratch bots: let ONE `position_look` through after spawn rewritten to `onGround:true`, pitch 0, then
  drop all move packets. Paper ignores clicks until that reply; without onGround digs are 5x slower.
- Give bots resistance + fire resistance and sweep mobs; put sites inside the world border. On the live server sweep
  **continuously** (`setInterval(clearMobs, 1000)`, cleared in cleanup) over a tall box (~80 blocks below the platform):
  at night natural spawns attack test pets mid-run and make AI checks flaky. Never change time/gamerules on live.
- 26.x summon NBT: `HandItems`/`HandDropChances` are silently ignored. Use `equipment:{mainhand:{...}}` +
  `drop_chances:{mainhand:2.0f}` for a guaranteed mob drop; verify with `data get entity <e> equipment` first.
- Read GUI item text from `components` even for damageable items: `it.nbt` holds only `Damage` there, so
  `it.nbt || it.components` silently misses the name/lore. Assert the persisted value (DB row) as well as the lore.
- **Read plugin item names from the NBT component**: `(i.components||[]).find(c=>c.type==='item_name').data`, not `customName`.
  Match buttons by exact label regex (`/^Buy 1x?$/`): titles contain the same words.
- **Arm the `windowOpen` promise immediately before the action that opens THE window you want**; armed earlier it resolves
  on a parent menu and correct code fails. Dump `slot:name` of the top inventory when lost.
- Mineflayer keeps entities from the previous dimension: match by 3D distance.
- **Assert per-player fake blocks (claim borders, previews, x-ray) from raw packets**: `bot._client.on('block_change')`
  (+ `multi_block_change`), matching `bot.registry.blocksByName[<id>].defaultState`. Mineflayer's world (`blockUpdate`,
  `blockAt`) silently drops changes outside the world height, so a bug that puts markers at y -1 reads as "nothing sent"
  instead of "sent to the wrong place". Count them AND check the y values, with a solid-ground control.
- **Suites with `ONLY=<section>` filters: every section grants its own permissions and builds its own fixture**, or a
  section run alone fails for a missing grant some earlier section made (it looks like a plugin bug, e.g. `NaN ms`).
- **A wall-clock threshold check ("under 250 ms") that fails once is not a regression until A/B'd**: run that section
  twice on the old jar and twice on the new. Cold first scans vary ~10x run to run on the shared box.
- **Keep bots in one world and move the ENTITIES across worlds instead.** A mineflayer 26.1 bot doesn't follow a
  26.x Multiverse world change: its first `execute in <mv world> run minecraft:tp` lands at the world spawn, then the
  bot keeps sending its old position ("moved too quickly"), so every click in the other world silently does nothing.
  Set the fixture up beside the bot (summon, click, adopt) and move the mob with
  `execute in minecraft:<world> run minecraft:tp @e[tag=<t>] x y z` (same UUID). Check `data get entity <bot> Pos`
  whenever a bot-side action in another world "fails".
- **`useOn` beyond the server's entity interaction reach (~6 blocks) is dropped without any reply.** Summon click
  targets within 2-3 blocks of the bot, and on a different block each time: a just-moved entity can linger in
  mineflayer's list at the old spot, and the bot clicks a ghost.
- **A freshly summoned vanilla-tamed pet is not adopted by itself** (no `EntitiesLoadEvent` for summons). The owner has
  to click it (or the chunk has to reload) before the plugin has a row for it. Poll the DB row before the next step.
- **Raw movement packets on 26.1 carry `flags: {onGround, hasHorizontalCollision}`**, not a top-level `onGround`
  (which is silently dropped, so fall damage and landing never register). Send `tick_end {}` after each one. Check a
  packet's shape in `minecraft-data/data/pc/26.1/protocol.json` before blaming the plugin.
- **Moving a physics-off bot by hand (a sideways slide, a sway, a glider that drifts):** once per client tick (50 ms)
  set `bot.keepMove = true` (the harness `lib.js` drops a bot's own moves otherwise), write `position_look`
  `{x, y, z, yaw, pitch, flags: {onGround: false, hasHorizontalCollision: false}}`, write `tick_end {}`, set
  `keepMove = false`. A bare `position`, or two positions in one tick, gets the bot ignored or kicked ("Invalid move
  player packet"). Start from the SERVER's `Pos` and `Rotation` (`data get entity` over RCON), because a bot placed by
  command still holds its old coordinates. With GrimAC on scratch the bot is set back every tick: exempt it
  (`lp user <bot> permission set grim.exempt true` and `grim.nosetback true`), then rejoin. Log incoming `position`
  packets while building this: a teleport every tick means something is still setting it back.
  Glide: `bot.entity.onGround = false`, then `entity_action {entityId, actionId: 'start_fall_flying', jumpBoost: 0}`
  while the bot is in the AIR (vanilla refuses in liquid and on the ground), retry a few times and confirm
  `FallFlying` is `1b`. It works once per login; the flag then survives a teleport into water.
- **Relog steps hit the login throttle** ("You must wait N seconds before logging-in again", growing with every rerun):
  reject the spawn promise on `kicked`, parse N, wait N+1 s and retry, instead of a fixed sleep.
- **Count your plugin's tagged items by your own PDC key**, not by "has PublicBukkitValues": other plugins hand out
  tagged items mid-test (a grave compass after a death) and an any-tag count is then off by one.
- **After a rebuild, the scratch data folder still holds the old default files** (a plugin only writes defaults that are
  missing). `cmp` every bundled config/menu/tree file against the installed one before the final run, or the run and
  its pictures show the old resources.
- **A camera that empties its output folder must not point at the committed pictures on a partial run**: send
  single-phase runs to a scratch folder and let only the full suite replace the pictures in the repo.
- **26.x has no `time query daytime`:** read the clock with `minecraft:time query day` / `gametime`. A parser written for
  `daytime` returns NaN and fakes a time-feature failure.
- **Bots can't enter beds on 26.x** (Mineflayer reports "not a bed block"). Sleep-related checks need a server-side way to
  make the player sleep, or they stay bot-limited.
- **Verify a teleport landed (dimension + Pos) before asserting anything about the destination.** A failed plain `tp`
  (hijacked by the essentials plugin) leaves the bot where it was, and a "not pushed off the nether roof" check then
  passes in the overworld. The essentials `tp` is also a SAFE teleport: it drops the bot onto the nearest floor, so a
  test that teleports into a void/goal/trigger zone never triggers it. Use
  `execute in minecraft:<dim> run minecraft:tp <bot> x y z` (namespaced inside the run too).
- **mineflayer (26.1 data) throws "enchantments is not iterable" when digging with a 26.x-enchanted tool.** Dig with an
  empty hand in creative (instant), and make every dig check assert the dig actually ran (`dug <block>`): a swallowed
  throw makes "this block can't be broken" pass for the wrong reason.
- Two `/damage` calls within 10 ticks: the second reports "Target is invulnerable" (vanilla hurt time). Wait ~0.6 s
  between hits before blaming protection code.
- **After a cross-world teleport (or join) a player is invulnerable for a variable 3-5 s.** Don't use a fixed sleep
  before the first hit: loop the hit up to ~4 times, 1.5 s apart, until health drops. Likewise dropped items have a
  pickup delay, so give the winner a moment (or move the drops to him) before asserting he picked up the loot.
- **Bisecting a protection rule** ("can't PvP here" with no flag that explains it): write a tiny probe (two bots side by
  side, wait out arrival invulnerability, `minecraft:damage B 2 minecraft:player_attack by A`, pass = "Applied"), then on
  scratch unset all of the region's deny flags (probe must pass), re-add halves until one flag is left, and confirm it
  both ways (unset -> pass, deny -> fail) twice before trusting it. The attacker's chat names the denying plugin ("Hey!
  Sorry..." = WorldGuard). Restore every flag in the script's last step.
- Join/rejoin cases: give items over RCON while the bot is offline, rejoin 3x, assert counts unchanged and read the
  plugin DB before/after.
- Live server specifics (examples): Bot1 = the 24/7 puppet (stop its service first, restart after), Bot2 = second test
  account approved with `myauth approve Bot2`, wait ~8 s after login before commands (limbo swallows them), ~60 s rejoin
  cooldown between runs. Never strip a bot permission that BotGuard relies on (it gets kicked); a leftover `settemp`
  keeps biting until it expires (`unsettemp`, confirm with `lp export`).
- **Assert server-side, not from the bot's view**: `execute if items entity <p> container.* minecraft:<id>` (count),
  `money <p>` (balance), `data get entity <p> Pos`, plugin DB rows — before AND after each step so dupes/losses are numbers.
  Count blocks with `fill <box> air replace <block>` (clears) or `clone ... filtered <block> force` (non-destructive).
- Prove branches with no vanilla predicate through the plugin's own debug log line.
- In shell helpers called from node, `grep -c` exits 1 on a zero count and `execFileSync` throws: wrap it in try/catch
  returning 0, or a baseline read crashes the whole suite.
- **When the harness drops the bot's movement packets, `bot.dig` and `bot.placeBlock` can hang forever** (a bot riding
  a boat never finishes placing). Send raw `block_dig` start/finish packets (survival: wait the real break time between
  them) and raw `use_item_on`, put a deadline on every await, and confirm the block on the server (`execute if block`)
  before and after, or "stranger can break here" fails or passes for the wrong reason.
- **RCON `execute ... run say` output goes to chat, not to the RCON reply:** test block state with a bare
  `execute if block <xyz> <id>` and look for `Test passed`.
- **A suite that rewrites a plugin config with no reload command must restart scratch after restoring it**, or the next
  suite runs on the previous suite's settings and fails in a way that looks like a regression.
- **To prove a client really unloaded a chunk, the area must be wider than Paper's minimum send radius:** Paper still
  sends a 9x9 chunk square at client view distance 2, so a 4-chunk test area never unloads. Widen the area to 6+ chunks
  and move the viewpoint to the far edge, then assert the unload packet before testing the re-send.
- **mineflayer `bot.isRaining` is wrong through ViaBackwards (26.3 server, 26.1 bot)**: the start/stop reasons
  arrive shifted. Use `bot.rainState > 0` / `bot.thunderState > 0` (the levels) and wait ~6 s for them to ramp.
- **Bots can't enter beds on 26.x**: fake sleepers with a plugin test hook (MyEssentials `/myess debug sleep NAME fake SECS`)
  and drive the bed event with a forced sleep (`/myess debug sleep NAME`). Measure time speed as `time query day`
  delta over wall-clock ticks (50 ms).

## Lightweight player probes for text-only plugins

Use `minecraft-protocol` directly when the acceptance criteria are join messages and text commands; a full movement/physics harness adds unrelated failure modes.

1. Copy a stopped, explicitly disposable generation into a new marked fixture directory, check disk and bind availability first, and never overwrite an existing fixture. Install the exact exported JAR, not a separately rebuilt approximation. Bind game traffic to loopback and disable RCON unless the test actually needs it. Use offline identities only inside this isolated fixture.
2. Check the client's installed supported-version data before connecting. If translation is needed, fetch compatible ViaVersion/ViaBackwards releases from official origins, record their versions and SHA-256, and label them test-only dependencies. A translated offline-client result does not prove native-version or public account authentication.
3. Register `systemChat`/`playerChat`, `playerJoin`, error, disconnect and deadline handlers before sending the command. For the exercised client API, inspect `formattedMessage` rather than assuming a rendered string; preserve structured components and recognize translation keys such as `command.unknown.command`, because the server can send untranslated denial components. Acknowledge position packets with `teleport_confirm` using their `teleportId` when present.
4. Assert a personalized welcome plus the exact reply for the allowed identity. For denial, attach an explicit false permission to a separate identity and record server-side `hasPermission(node) == false`; a small trusted fixture listener at `EventPriority.LOWEST` can establish that state during join before ordinary handlers run. Assert an actual denial response and absence of the permitted reply, not merely a timeout or a hidden command-tree entry. Keep the fixture helper out of shipped artifacts.
5. Emit a machine-readable transcript, fail on timeout/kick/error, and stop/wait for the owned JVM in `finally`. Tie the result to the tested artifact and tuple rather than marking all generated recipes runtime-tested.

## Nested Paper command receipts

- On Paper 26.3, nested `Bukkit.dispatchCommand` can enqueue into the current Brigadier execution context and return before the business handler runs, even on the server thread. A ThreadLocal receipt around dispatch therefore reads UNCERTAIN. Prove command ownership, class-loader identity and direct-versus-dispatch outcomes on the exact installed JAR before blaming async execution. For owned PluginCommands that require synchronous receipts, invoke `PluginCommand.execute` inside the scope (preserving its permission checks); retain ordinary dispatch for unrelated commands. Test inside an actual outer RCON/player command, not only a scheduler or mocked dispatcher.
- Probe journal defaults exactly: a missing cursor key within an existing delivery section may mean step0, while an absent/completed section is distinct. Preserve raw failed reports before correcting the probe.

## ExcellentCrates7 virtual versus physical receipts

- Inspect the exact key kind before trusting EC7 `KeyBalanceAPI.addKey` or `giveKeyAsync`. Virtual success means a dirty cache update; even the async API completes before periodic SQL persistence. EC7.2.0's key save controller has no shutdown flush, and nightcore2.16.7 catches batch SQL errors without exceptional completion. Reject virtual reward steps before mutation when the application requires durable acknowledgment; do not hide the gap with a fixed sleep or claim a public commit receipt exists. Online physical `addKey` checks full capacity then delivers synchronously; prove full-inventory rejection, retry, and player-data clean restart separately.
- Inspect the actual SQLite file and table, not an old config filename: EC7.2.0 used `data.db` despite a legacy `SQLite.FileName` seed. Preserve failed reports, then run a separately labeled upstream diagnostic showing cache success while SQLite is empty, the periodic persisted row, and a new-JVM read. That proves storage works, not that the grant receipt is durable.

## Cold-cache compiler verification

For recipe compilers, lock every compiler classpath artifact by official HTTPS URL, byte size and SHA-256 before downloading. Verify existing cache bytes rather than silently replacing mismatches; bound reads and redirects and reject linked cache paths. Bootstrap into a fresh HOME/cache, then compile the trusted templates with the configured JDK, explicit classpath and `javac -proc:none`. This proves the documented setup does not depend on another project's warm Maven cache. Record exported-source rebuild equivalence as a separate check; generating the same recipe from a cold cache is not proof that an exported Maven project reproduces identical bytes.

## Testing pet / mob AI
- **Prove your code did it, not vanilla.** Vanilla wolves retaliate, follow the owner's target, and a hurt sitting wolf
  stands up, so "the attacker died" proves nothing about a pack-defence listener. Make the victim unable to fight (PASSIVE
  style that cancels its targeting), log a debug line from the handler, and assert the log line (`[1-9] packmate`).
- Test mobs: NoAI husks (no sun burn), tagged, `PersistenceRequired`. Resistance V on test pets makes final damage 0,
  which is exactly how a `getFinalDamage() > 0` guard hides.
- Spawn every candidate mob BEFORE switching a pet to a hunting style: it commits to whatever it sees on the first scan.
- Unreachable-target check: a NoAI mob on a 4-high barrier pillar hits the pet via
  `execute as <pet> at @s run damage @s 1 minecraft:mob_attack by <mob>`; assert give-up log + pet back near the owner.
- Run an AI suite **3x in a row** before calling it done; a single green run hid three flaky checks.
- When many unrelated checks fail at once, first check `journalctl -u <server>` for a restart by another session and for
  leftover test pets/positions, before touching code.
- MyPets suites (live server, `bot/`): `pets-combat-test.js`, `pets-fetch-test.js`, `pets-live-test.js`. Run
  `pets-cleanup.js` before and between them: it releases every Bot1 pet BY NAME (`/pets release <name>` then `confirm`;
  `#N` is the list index, not the DB pid) and parks Bot1 at spawn. A leftover Bot1 pet steals fetches/adoption, and a
  suite that returns Bot1 to a deleted test platform leaves the next one spawning wolves into the void. End suites with
  a tp to spawn, never to the recorded start position.
- One bot test at a time per account; `pkill -f script` kills your own shell — loop `pgrep -x node` + `/proc/PID/cmdline`.

- **Test configs with a short auto-AFK make idle bots AFK, and AFK blocks damage** ("Target is invulnerable") or sends
  AFK titles: have the bot send a command (`/ping`) right before damage/title assertions.
- **Before claiming a visual/cosmetic fix works, check the client screenshots actually rendered** (frame bytes / mean
  luminance; `rig.sh shot` exits 2 on blank): a rig whose client was dropped when the scratch server restarted still
  "takes" flat pictures. Restart the rig client after any scratch restart. Prove cosmetic fixes like bugs: run the SAME
  moves on the old jar first (the baseline must reproduce the owner's screenshot) and then on the fixed jar, and send
  them the before/after sheet and wait for their go — server-side state proves nothing about a render.
- **Every "no damage" check (god, immortality, safe zone) needs a control hit that DOES damage first**, in the same world,
  with the same bots. Without it a pass can just mean PvP is off. On the live server the overworld blocks PvP twice
  (Multiverse `pvp: false` in worlds.yml, re-applied over the gamerule, and a WorldGuard spawn region denying pvp), so
  PvP suites run in a world with Multiverse pvp true and no denying region. Clear AFK on both bots right before each hit.
- **Real hits beat `/damage`**: combat, health-bar and death-message features need a bot-vs-bot melee test, because
  skill plugins re-route melee damage (paper-26x-pitfalls.md, Events).
- Bots can't steer a real glide, sneak-walk or scroll through ViaVersion + an anticheat: cover the physics with unit
  tests and a manual check, and mark those skipped (not passed) in the results table. What a bot can do is hold the
  glide FLAG and be moved by hand-written packets (see "Moving a physics-off bot by hand"), which is enough for
  how-it-looks-to-others checks.
- Large plugin suites: one bot suite file per wave (`w1.js`, `w2.js`...) plus a `<wave>prep.py` that writes the scratch
  config; rerun ALL earlier suites at every integration to catch regressions.
- **Each suite seeds its own preconditions and resets bot state first.** Suites write LuckPerms nodes/groups onto shared
  bot accounts and depend on specific configs (costs, warmups, cooldowns, disabled worlds, home limits). Run back-to-back
  without a reset, a later suite fails on leftover `false` nodes (an opped bot suddenly gets "Unknown command") or on
  unseeded config, which looks like a plugin regression. Before every suite: stop, `lp user <bot> clear` (+ re-op if
  needed), write the config the suite header declares, delete per-run data (cooldown files), start. Put that setup in the
  suite itself or a `prep` step, not in the runner's head. Before chasing a failure, reproduce it on a CLEAN scratch copy.
  LuckPerms cannot grant anything to a name that has never joined, and its RCON reply is empty either way: grant after
  the bot's first join and wait about 2.5 s. Playerdata outlives a run as well, including a second per-gamemode
  inventory: clear every inventory a bot can hold in the fixture, and run `minecraft:clear` on a bot right before a
  "gained nothing" assertion.
- **Timers and stale counters in assertions:** when the feature has a periodic job (autosave, timed snapshot), a row from
  it can land between two steps, so assert relative order ("among the newest three, ids descending"), not "is the
  newest". `/xp set <p> N levels` leaves `totalExperience` stale: assert on the level, never on total XP.
- A command-tree (`declare_commands`) check must assert it finds a known label (e.g. `tp`) first; a parser that silently
  returns null makes every command look missing.
- Regression runs of many suites outlast one worker's time box: split suites across parallel workers, each with its own
  scratch copy and ports, appending results to a file as it goes.

## Bot suites with GrimAC on scratch
Run the anticheat live uses on scratch for anything players click or aim at: a check can pass without Grim and fail
with it (or vice versa) for harness reasons. Grim quietly cancels below its alert threshold, so the console shows nothing.
- **Every raw `look` (and every raw `use_item_on`/swing) must be followed by `tick_end`**: Grim drops a bare look
  (TickTimer), so the server's aim never moves and corner-drag/aim checks fail as if the plugin were broken.
- **Aim at the block before placing/clicking it** (one look, not two in a row: duplicate looks flag AimDuplicateLook);
  otherwise RotationPlace builds up and at `cancelvl` Grim throws the click away mid-suite.
- **Raw `block_dig` gets FastBreak-cancelled** even with tick_end pumping: set up "stranger can break" checks with
  RCON `setblock` + a server-side check, or run that suite once with Grim removed to separate harness from plugin.
- Assert 0 violations from Grim's sqlite store (`grim_violations`, read-only), per editor/test bot, not from the
  console. Helper bots' violations are harness noise only if they don't touch the checked path.

## Entity right-click tests: send what a real client sends
- A real client (1.21.2+) predicts `mobInteract` locally. When its main hand gets PASS, it sends a second OFF-HAND
  interaction in the same tick. The server handles both, so a vanilla toggle such as sit can flip twice and look dead. Hiding
  metadata (an owner UUID blanked by a packet hook, for example) changes that prediction. A bot that sends only
  `use_entity` hand 0 then passes while real players are broken. Send `{target, hand:0, location, sneaking}` and then
  `{..., hand:1}`, the way MyPets `test/bots/pets-sit.js` does. 26.x `use_entity` has no `mouse` field, and
  mineflayer `activateEntity` hard-codes `sneaking:false`.

## Paper Dialog (compose forms) in bot tests
- mineflayer (minecraft-data 26.1) models the dialog reply `custom_click_action` payload as option(nbt) and can't write it.
  Write the packet raw: identifier `id` + varint-length-prefixed network NBT (compound = the button action's `additions`,
  Paper `{id:int[4]}`, plus one string tag per input key). Working helper: MyEssentials `parity/batches/bots/post-lib.js` `clickDialog`.
- **Boolean dialog inputs need a byte tag** (`{staff: {type:'byte', value:1}}`); a string tag reads as false in
  `DialogResponseView.getBoolean`. Single-option inputs send the option id as a string. `clickDialog` passes typed objects through.
- Look up a bot's DB rows by offline uuid (v3 md5 of `OfflinePlayer:<name>`), not by stored name: Essentials name-cache
  keys are lowercase, so batch/fan-out letters carry `vega` and a `recipient_name='Vega'` query silently shifts inbox slots.
- Emoji outside the BMP (📌 📬) arrive mangled in mineflayer chat/lore text: assert the words next to them.
- Money/item suites that rerun on the same DB: tag each run (subject suffix `Date.now().toString(36)`) and read new row ids
  from `sqlite_sequence` (AUTOINCREMENT never reuses ids), or leftovers from earlier runs skew conservation counts.
  For per-player data (pets, homes, stalls) use fresh bot names every run (`'RstO' + Date.now() % 100000`): an aborted
  earlier run leaves live rows under a fixed name, and name-uniqueness or "newest row" queries then pick those up.
- Prove exactly-once with conservation, not with one message: sum the item across both inventories + ground entities +
  attachment rows (gunzip the stored NBT) and balances before/after; the totals must match after double-click/spam/relog.
- When one bot's block clicks suddenly go unanswered mid-suite ("Server did not answer the placement") while the server is
  fine, quit and re-join that bot before the check instead of changing plugin code.
- A physics-off bot that drops its own movement packets must still let ONE position packet through per server teleport
  (count incoming `position` packets with `prependListener`): Paper silently ignores `use_item_on` (no window, no event)
  until each teleport is answered, and Essentials adds a second teleport at join. Symptom: block clicks work without
  Essentials and never open anything with it.
- `Player#sendActionBar` arrives as its own `action_bar` packet, which mineflayer never turns into an event (`actionBar`
  only fires for overlay system chat): capture it with `bot._client.on('action_bar', p => ...)`.
- `data get entity <p> Inventory[{Slot:0b}]` of a stack with lore is elided (`...`) before custom_data: ask one path per
  fact (`.count`, `.components."minecraft:custom_data".PublicBukkitValues`, `active_effects[{id:"minecraft:haste"}].duration`).

## Rate-limit, anti-macro and crash-window checks in bot tests

- Test a token-bucket limit on a slowed clock: rewrite the scratch config so the bucket is ~100 units and refills a few
  units in 20 s, then assert exact numbers. The production values (hours) cannot be waited for in a suite.
- Take the timestamps for the expected refill from the state the plugin persisted (e.g. the bucket's `at` in the player
  file), never from the bot's own clock: the gain lands a tick or more after the click, and exact maths fails otherwise.
- A mineflayer bot that is never told to look or move holds yaw/pitch/position bit-exact, so it is a ready-made
  auto-clicker. To prove 'pose changed', write a raw `look` packet and confirm with `data get entity <name> Rotation`.
- A double-click is two `clickWindow` calls fired without awaiting the first. Assert that both reached the handler
  (e.g. count the menu's click sound) or the test passes because one click was dropped, not because the rule worked.
- 'Saved right after X' is a file read: compute the offline UUID (md5 of `OfflinePlayer:<name>`, version 3 bits), parse
  the player file with `python3 -c 'import yaml, json'`, and compare the read time with the time the confirming
  action-bar line arrived. Record arrival times for action-bar lines in the bot wrapper.
- A skill registered by a module is namespaced in engine commands and placeholders (`custom/cooking`,
  `%auraskills_xp_custom/cooking%`); the bare name only works for the level placeholder. An unparsed placeholder
  comes back as its own text, so guard numeric proofs with `Number.isFinite`.
- Guards that drop bursts break older checks that feed XP in bursts from a motionless bot: switch the guards off in the
  suite's base config and turn them on (config rewrite + reload) only in their own sections.

## Asserting sounds in bot tests
- Capture raw packets: `bot._client.on('entity_sound_effect', ...)` (Adventure `Sound.Emitter.self()` sends this one, with the
  player's `entityId`) and `sound_effect` (positional, Bukkit `playSound(Location, ...)`). Record `p.sound.soundId`, category, volume, pitch.
- node-minecraft-protocol's `registryEntryHolder` already strips the wire `+1`: `soundId` IS the registry protocol id, and an
  inline sound has no `soundId` (only `data`). The bot's minecraft-data table is 26.1 and its sound ids are off for a 26.3
  server, so never resolve names through `bot.registry.sounds`. Take the expected id from the vanilla data generator:
  `java -DbundlerMainClass=net.minecraft.data.Main -jar cache/mojang_26.3.jar --reports --output out` (about 2 s), then
  `out/reports/registries.json` `["minecraft:sound_event"].entries[id].protocol_id` (26.3: block.anvil.use = 53).
- `/playsound` can't give you a reference id: vanilla sends it inline. From RCON, `~ ~ ~` is the world spawn, so wrap it in
  `execute as X at @s run ...` or the player is out of range and gets nothing.
- Filter by id + category: ambient mob/block sounds arrive constantly. Example: MyEssentials `parity/batches/bots/repair-sound.js`.

## RCON quirks
- **Long output is truncated** (`data get entity` of a full player): query single paths, or assert with
  `execute if data entity <p> <path>{...}` and check the success count.
- **Async replies are lost**: LuckPerms and WorldGuard print nothing over RCON. Verify with `lp export`, PAPI
  (`papi parse <p> %luckperms_check_permission_<node>%`), a bot walking into the region, or the log. Your own console
  commands must reply on the main thread before returning.
- **CMI/Essentials hijack `/item`, `/tp`, `/kill`, `/clear`, `/effect`, `/give`, `/recipe`, `/money`** even inside
  `execute ... run`: always namespace vanilla (`minecraft:tp`, `minecraft:kill`, `minecraft:clear`) in harness code. Never `say` in checks (broadcasts).
- `broadcast-rcon-to-ops=false` or every test command spams ops' chat.
- Some PAPI placeholders resolve only for an online real player (`papi parse --null` returns the raw text).

## Live-test-then-cleanup discipline
- Write the cleanup list as you go and run it in `finally`: unset every permission you set (incl. `settemp`),
  `forceload remove all`, remove bought/given items and money, delete test entities by tag, tp the bot home, restart any
  stopped bot service. Leave the world exactly as found.
- Verify the test actually moved state (starting distance, starting balance) before asserting the outcome; a stale
  position from the previous run can make a check pass vacuously. Print both sides on every check.
- Report results to `.migration/<topic>-test-report.md`-style files; re-test only failures after a fix.

## Deploy
- Build, run unit tests, then: deploy only when the server is empty, or announce first —
  `scripts/restart-notice.sh <update|addition|fix|maintenance> "<reason for players>" "detail | detail" 60` (Discord card
  + in-game tellraw), wait the seconds, `sudo systemctl restart <service>`. Batch dependent changes into one restart.
- Full restart, never `/reload` or PlugMan (STARTUP plugins, shaded JDA, registered listeners). Remove the old jar
  (two versions = duplicate plugin). Back up the plugin data folder (+ `config.yml.bak-<ver>` is automatic) first.
- Live config/messages/menus never gain new keys or new comments on their own. Patch them with a small script: back up
  `*.bak-<oldver>-<stamp>`, insert the new commented config sections and changed message lines by key, then `yaml.safe_load`
  every file before restarting. Config-only tweaks afterwards: `/<plugin> reload`, no restart.
- Other agent sessions may deploy to the same server: after a restart, `md5sum` your jar against `target/` and glance at
  `journalctl` before trusting a test run.
- After start: grep `logs/latest.log` for the plugin's enable line, migration lines, `config.yml:` validation warnings,
  `Loaded 0`, stack traces; run the smoke script (`python3 scripts/core-smoke.py --player Bot1`, exit 0 = pass);
  then grep for the module's per-use log line once players use it.

## Diagnosing third-party plugins
- Decompile with **Vineflower** (`java -jar ~/.local/share/java/vineflower-1.12.0.jar <plugin.jar> <outdir>`, Java 25).
  Grep the output for IO/schema classes (`*IOService.read*`, `ConfigProperty.of(...)`), event classes to hook, and
  `migrat|legacy` to confirm whether a built-in migration exists. REA tools give a class inventory but no JVM decompiler.
- Use the decompiled source to confirm event names/methods for reflection hooks and the permission nodes a plugin checks
  (many player commands default to OP and need explicit default-group nodes).
- Rebuild a fix in your own plugin rather than patching their jar; hook their events instead.
- Leak/dupe forensics: CoreProtect `co_item` (action 2=drop, 3=pickup); open the sqlite read-only.

## Bot PvP / combat-tag pitfalls (scratch e2e)
- A `/damage <bot> N minecraft:player_attack by <other>` right after a tp/join does nothing ("Target is invulnerable"):
  vanilla post-teleport invulnerability + Essentials `teleport-invulnerability` (4 s live). Sleep ~5 s before the hit.
- MyProtection `PvP.ProtectFreshSpawns: true` makes every bot a fresh spawn ("can't fight while protected"),
  so no combat tag ever lands. Set it false in the scratch copy of the VP config.
- e2e suites that rent/claim/create guilds must wipe that data before each run (feature db, VP ClaimData/PlayerData,
  guilds.db) or the second run fails on leftovers; give the claimer a golden shovel in slot 0 before `/claim N`.
- Guilds create is `/g create <name> <tag>` (tag 2-4 chars); leave/disband need the bare command first, then `confirm`.
- `gen-defaults-history.py` needs PyYAML: use `tools/gui-shot/.venv/bin/python` after `pip install pyyaml` there.
- Message default changes don't reach an existing scratch messages.yml (merge only adds keys); delete the stale
  keys in the scratch copy + `/myess reload` before re-shooting a menu.
- Elytra glide with a puppet bot (physics bots get kicked for invalid movement on 26.x via ViaBackwards): tp into
  the air, send raw `position_look` with `onGround:false` (via `Object.getPrototypeOf(bot._client).write`), then
  `entity_action {entityId, actionId:'start_fall_flying', jumpBoost:0}` (string enum; a number crashes Via and drops
  the bot), then ~0.6 blocks/tick raw moves; `data get entity <bot> FallFlying` reads `1b`.
- PvP hits on fresh scratch bots: GP `ProtectFreshSpawns` makes new spawns immune until their inventory isn't empty,
  checked about once a minute. `/give` a stick at join and retry `/damage <v> 1 minecraft:player_attack by <a>` until
  "Applied" (vanilla says "invulnerable" while immune).
- Ender pearls into claims are already blocked by GP `EnderPearlsRequireAccessTrust` (and refunded) before any plugin
  listener with `ignoreCancelled=true` sees them; a deterministic pearl for tests: `summon ender_pearl ... {Owner:<uuid
  int array>,Motion:[...]}` along ONE axis toward the target.
- Mineflayer `bot.lookAt`/`look` packets are dropped by the VLIB puppet wrapper; send raw `look` packets instead.
- VLIB action bars arrive as the `action_bar` packet (`d.text`), not `system_chat` overlay.
