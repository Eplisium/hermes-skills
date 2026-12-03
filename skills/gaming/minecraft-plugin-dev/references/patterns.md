# Paper plugin architecture + code patterns (proven in a family of production plugins)

Examples cite files in the author's own plugins (`My{Core,Auth,Econ,Homes,Pets,Trees}`, not public); treat the paths as pointers to where each pattern lives.

## Project layout + pom
- One Maven module per plugin: `src/main/java/<pkg>`, `src/main/resources/{plugin.yml,config.yml,messages.yml,menus.yml}`,
  `src/test/java`. Build: `JAVA_HOME=/opt/jdk-25.0.3+9 ~/.local/maven/bin/mvn -B clean package`. Ship `target/<Name>-<ver>.jar`.
- **Soft deps compile as `system`-scope jars straight from the server's plugins dir**, never shaded. Why: many plugins
  (CoreProtect dev builds, GriefPrevention, Grim, LuckPerms-Bukkit) have no usable Maven repo, and you compile against
  exactly what runs. `MyAuth/pom.xml`:
  ```xml
  <plugins.dir>${user.home}/mc/server/plugins</plugins.dir>
  <dependency><groupId>net.coreprotect</groupId><artifactId>coreprotect</artifactId><version>dev</version>
    <scope>system</scope><systemPath>${plugins.dir}/CoreProtect-dev-5407e58.jar</systemPath></dependency>
  ```
  Make the path a property (`-Dcoreprotect.jar=...`) so a jar upgrade doesn't need a pom edit. A renamed jar breaks the build:
  update the path in the same change as the server jar.
- **Shade + relocate every bundled library** (JDA, okhttp, kotlin, jackson, bcrypt, commons...) under `${lib}` = your package.
  Why: other plugins ship the same libs; unrelocated copies clash at class-load time. Add `ServicesResourceTransformer`.
- **Java 25 bytecode needs asm 9.11 inside the shade plugin** (`MyAuth/pom.xml:129`): add `org.ow2.asm:asm` +
  `asm-commons` 9.11 as `<dependencies>` of `maven-shade-plugin`, or shade fails on "Unsupported class file major version".
- Paper API is `provided`. `plugin.yml` `api-version: '26.3'`.

## Bounded offline recipe compilation
- When compiling trusted text-only templates directly with `javac -proc:none`, use an explicit version-pinned dependency list, not every jar in `.m2`. Paper's overloaded `sendMessage(Component)` still requires `bungeecord-chat` on the compiler classpath to resolve `BaseComponent`, even though the implementation only uses Adventure.
- Serialize user messages into a bundled JSON resource and use `Component.text`; never interpolate user text into Java source or MiniMessage. Enforce compiler wall-clock and output-byte limits while draining output, not by truncating an unbounded `capture_output` afterward. Real bytecode/JAR checks and executable pure-rule tests do not establish server load or event/command dispatch; report those as separate runtime gates.

## plugin.yml load order
- Keep `softdepend` minimal. `loadbefore` + `softdepend` can form a cycle: MyAuth has `loadbefore: [CMI, Multiverse-Core]`,
  so softdepending on CMI (or anything that loads after CMI) is a load-order cycle and Paper refuses/reorders.
  Fix: don't declare it; look the plugin up on the first tick (below).
- `depend:` only for things you truly can't run without (MyEcon `depend: [Vault]`).
- `load: STARTUP` when you must attach before worlds load (MyCore's nether ore populator must be on before
  Multiverse loads `resource_nether`), which also means a FULL restart to deploy, never a plugin reload.

## Module system (`MyCore/.../core/{Module,AbstractModule,ModuleManager}.java`)
- Each feature = a module with `enable()/disable()`, config section, messages section, `/mycore modules` status line.
- `AbstractModule` tracks every `BukkitTask` (`track(...)`) and its listener registration, so `disable()` cancels tasks and
  `HandlerList.unregisterAll(this)`. Why: `/mycore reload` toggling a module must leave nothing running.
- Make every player-facing module log one line per real use (`[ai] <player> actions=...`) written AFTER success: grepping
  `logs/latest.log` for it is the cheapest end-to-end proof after a deploy.

## Config, messages, menus
- Three files: `config.yml` (numbers/switches), `messages.yml` (all text, MiniMessage), `menus.yml` (slots, icons, titles).
- **Schema with validation**: `MyCore/.../config/CoreSchema.java`, `MyAuth/.../config/AuthSchema.java`,
  `MyEcon/.../config/EconSchema.java` declare `s.integer(path, def, min, max, "doc")`. Out-of-range values log
  `config.yml: wilds.warmup-seconds = -3 (must be 0..30) -> using 3` and fall back; nothing crashes on a typo.
- Add missing default keys on start (`ConfigLoader.addMissing`), never change an existing value. Note: auto-update re-adds
  deleted default sections, so "hide X" needs an explicit allow-list key, not deletion.
- **Pitfall: `YamlConfiguration.getString/getInt/getBoolean(path, def)` IGNORES the attached defaults when `def` is passed.**
  Bundled defaults silently vanish. Use `contains` (which sees defaults):
  ```java
  // MyAuth/.../hub/ModuleConfig.java:58
  public int i(String path, int def) { return y.contains(path) ? y.getInt(path) : def; }
  ```
- **Versioned migrations** (`MyCore/.../config/Migrations.java`, `CURRENT` goes up by one per step): no `config-version` = v1.
  Each step is a list of `Move(fromFile, fromPath, toFile, toPath)` or `{path, oldDefault, newDefault}` value flips; pure functions
  on in-memory YAML, unit-tested against a copy of the real live config. `ConfigLoader.prepare` copies
  `config.yml.bak-<pluginVersion>` (+ messages/menus) BEFORE saving and logs `Migrated config v1 -> v2 (N key(s) moved, backup: ...)`.
  Changing an old default = a migration step, not a silent edit (live files keep the old value because addMissing never overwrites).
  - A value flip rewrites the key ONLY while it still equals the OLD default, so an owner's deliberate custom value survives.
  - Bump `Migrations.CURRENT` AND `config-version` in the bundled `config.yml` together, or every fresh install re-runs the step.
  - Grep the tests for version-pinned assertions (`"Migrated config v5 -> v6"`) and defaults-vs-live key lists before bumping;
    they break on every bump. Write them against `Migrations.CURRENT` and the step's key list instead.
  - Text changes to EXISTING messages.yml keys don't reach live either (same addMissing rule): edit the live file too or migrate.
- File-layout migrations (one file -> folder of files): `MyHomes/.../PlanFiles.java` refuses to overwrite existing
  outputs, keeps unsafe/bad entries "in the backup only", and returns a `MigrationResult` log (`PlanMigrationTest`).

## Branding / prefixes (MiniMessage)
- All text through one `Messages`/`Msg` helper: MiniMessage + legacy `&` support, `{var}` placeholders.
- `{prefix}` resolves per section through a `prefixes.<section>` map in messages.yml (fallback `prefix`), so each feature
  gets a "<Brand> <Feature>" prefix from day one (`MyEcon` `MessagesPrefixTest`).
- **Untrusted text into a template must be escaped**: `MiniMessage.escapeTags`, strip `&x`/`§x`/`&#RRGGBB`, replace `{}`
  (`MyAuth/.../bridge/BridgeText.java`). Otherwise Discord/LLM/player text injects click events or placeholders.

## Soft hooks
- **Look other plugins up on the FIRST TICK, not in onEnable**:
  `track(Bukkit.getScheduler().runTask(plugin, this::hook)); // both plugins enable after us` (`MyCore/.../MarketModule.java:47`,
  `GravesModule.java:75`, `MyAuth.java:129`). Why: load order isn't guaranteed (STARTUP plugins, loadbefore, no softdepend).
- Economy providers register late (CMIEInjector): resolve `Economy` lazily on every call until found
  (`MyEcon/.../util/Wallet.java eco()`).
- **Reflection through the other plugin's classloader** when you don't want a compile dep (AxGraves, TreeAssist, shop/AH plugins):
  ```java
  // MyCore/.../GravesModule.java:90
  ClassLoader cl = ax.getClass().getClassLoader();
  Class<? extends Event> spawn = cl.loadClass(PKG + "api.events.GraveSpawnEvent").asSubclass(Event.class);
  mGetGrave = interact.getMethod("getGrave");
  ```
  Register for those classes with `PluginManager.registerEvent(cls, listener, priority, executor, plugin)`. Your own
  classloader can't see them (`Class.forName(name)` alone fails); pass the foreign loader.
  Wrap all reflective calls in try/catch and log once: a plugin update renames methods.
- **Optional compile dep that must not load when absent** (PacketEvents): put all its imports in one hook class and keep the
  field typed `Object`: `private Object ownerTeamGuard; // typed as Object so the class never loads without PacketEvents`
  (`MyPets/.../MyPets.java`). Instantiate only after `isPluginEnabled("packetevents")`. Why: a typed field/
  signature makes the JVM resolve the class at verification -> `NoClassDefFoundError` on servers without it.
- Bridges for GriefPrevention / CoreProtect live in their own class (`GriefPreventionBridge`, `CoreProtectBridge`) behind
  an `isPluginEnabled` check; status shows in `/mycore modules` (`coreprotect=true griefprevention=true`).

## PersistentDataContainer
- Keys: `new NamespacedKey(plugin, "inv_profile")` -> namespace = lower-case plugin name. **Renaming the plugin changes the
  namespace and orphans every stored tag** (items, entities, chunks). Plan a converter over player .dat, inventory-plugin
  JSON and region chunks with the server stopped (`~/mc/server/scripts/rename-pdc-namespace.py OLD: NEW:`).
- Reading another plugin's PDC is fine with a literal key: `new NamespacedKey("chestsort-plus", "enabled")`
  (`MyCore/.../ChestSortDefaults.java`; sets the missing key on join).
- Never cache third-party verdicts (CoreProtect "natural?" answers) into PDC: a wrong answer then sticks forever.

## GUI framework (`My{Econ,Homes,Pets}/.../gui/Menu.java`)
- `abstract class Menu implements InventoryHolder`; `Bukkit.createInventory(this, rows*9, title)`; identify menus by
  `inv.getHolder() instanceof Menu`, never by title.
- `draw()` + `redraw()`; buttons = slot -> `Consumer<ClickType>`. Fixed slots: `BACK = 45, PREV = 48, INFO = 49, NEXT = 50`
  and a 7x4 `GRID`. Every sub-menu gets a Back button (`back(parent::open)`).
- **MenuListener cancels EVERY click and drag** (shift, number keys, double-click, drag from own inventory, offhand swap) and
  runs the handler on the next tick. Why: any uncancelled path moves display items into the player's inventory.
- **Tag every display item with PDC** (`Menu.tag()` sets `myecon:gui` BYTE 1, `isGui()` checks it), skip tagged items in
  every sell/give path, and `purge()` tagged items from the player inventory on close (next tick) and on join. Why: inventory
  sorters (chestsort-plus) and other plugins move items around your cancel logic; tagging made leaks harmless.
  MyCore `ChestSortGuard` additionally re-wraps chestsort-plus's RegisteredListeners on the first tick to skip our holders.
- Switching menus: close then open the next one on the next tick (`later(back::open)`); opening inside a click handler of
  another inventory is unreliable.
- Never let menus hand players items with plugin PDC they could sell/auction (packed homes, crate keys): check before listing.
- **Animated game menus (reels, coin, wheel): pay and log first, then animate a result that already happened.** Tell the
  result exactly once, from whichever comes first of the animation ending or the menu closing, and release the per-player
  "one game at a time" lock in that same place. A logout, a closed menu or a restart mid-animation then costs nothing and
  never leaves a player locked out of the next game.
- **A bet/amount picker is a pad, not a list of fixed amounts**: minus and plus steps from config, Smallest, Half, Double, All
  in, opening on the player's last amount, plus a typed amount on the command. Keep the arithmetic (clamp to min/max/wallet,
  whole units, parsing `2k` or `1,234`) in a pure class with unit tests. Changing an amount must move no money and give no item.

## Threads
- DB and HTTP work off-thread (`runTaskAsynchronously` / executor); Bukkit state only on the main thread. Helper pattern
  (`MyAuth/.../hub/Hub.java:290`): `if (host.isPrimaryThread()) r.run(); else host.runTask(r);` and a
  `CompletableFuture` variant for "compute on main, await elsewhere" with a timeout.
- Assert main-thread-only APIs: `if (!Bukkit.isPrimaryThread()) throw new IllegalStateException("kickAccount: main thread only")`.
- **Console/RCON commands must reply synchronously**: RCON returns when the command method returns; messages sent later from
  an async task are lost. Do console DB work on the main thread (it's admin-rare) or accept no reply.
- `World#locateNearestBiome` is safe to call off the main thread on 26.x (biome source only, no chunk load); MyCore
  Wilds runs it async and catches `Throwable` -> null (`WildsModule.java:549`). Teleport back on the main thread.
- Serialize items on the main thread (`ItemStack.serializeAsBytes`), store bytes; decode with `deserializeBytes`.

## SQLite
- One `Database` class per plugin, `synchronized` methods, prepared statements, schema created on start.
- Tests use `jdbc:sqlite::memory:` (`MyAuth/.../hub/HubStore.java:34 HubStore.memory()`).
- Back up a live DB with the online backup API, never `cp`/tar of the open file (torn copies, tar exit 1):
  `src = sqlite3.connect(f"file:{p}?mode=ro", uri=True); out = sqlite3.connect(dst); src.backup(out)`
  (`~/mc/server/scripts/backup.sh:85`).

## Money (Vault / VaultUnlocked)
- Store money as `long` cents internally, convert at the Vault boundary (`Money.dollars(cents)`), treat a null or
  `!transactionSuccess()` response as failure (`MyEcon/.../util/Wallet.java`).
- **Every multi-step transaction is take -> give -> refund on failure**, and items the same: remove + keep clones, pay, put
  clones back if payment fails (`MyEcon/.../shop/ShopService.java sellSlots`). Pet trades
  (`MyPets/.../trade/TradeSettlement.java`): re-validate everything (online, owner, alive, limit), withdraw buyer,
  deposit seller (refund buyer on fail), transfer pet (take seller share back + refund buyer on fail). Keep it pure behind
  `Bank`/`Env` interfaces so it's unit-tested with a fake bank.
- **Stored claims (mail parcels, escrow, unclaimed rewards) pay out through a conditional write:** `DELETE FROM items WHERE
  letter_id=? AND slot=?` / `UPDATE letters SET money='0' WHERE id=? AND money=?`, and give the item/money only when exactly 1 row
  changed (refund a pre-withdrawn payment on 0). Why: two open GUIs, a double click or a lagged retry all pass an in-memory
  "still there?" check and pay twice; the row count is the only atomic arbiter. Sends are one transaction (letter + items).
- **Stakes the plugin holds between two players (wagers, duels, bounties):** order the writes so a crash can strand money but
  never pay it twice. Take the stake BEFORE writing its row, and pay a stake back AFTER the row is marked. Every state change
  is a conditional `UPDATE ... WHERE state=?` in the same main-thread task as its money move; the row count picks the single
  winner when two players accept at once. Allow one unfinished row per account, checked inside the insert transaction. When
  paying the prize fails, put the accepter's stake back and reopen the row. A row found mid-payout after a restart becomes
  `stuck` and is never paid automatically: give staff a list plus refund/close commands. Refund on cancel, on quit and at
  startup. Refuse a player accepting their own offer, including through a second account of the same linked member, or it
  becomes a way to move money to yourself.
- **Startup recovery that pays money runs after the economy is hooked.** The economy is resolved on the first tick too, so a
  first-tick recovery can run before it and silently refund nothing. Schedule it a few ticks later and keep a periodic sweep
  as the safety net.
- **A quit handler runs during shutdown too, when the scheduler refuses new tasks.** Wrap the `runTask` that refunds on quit
  in a try/catch and leave the row on file: the startup recovery pays it back.
- **Editable deposit slots (attach/trade GUIs) hand everything back** on close, quit, kick, death, world change, leaving range and
  feature disable, overflow dropped at the feet. Bot-test shift-click, number keys, double-click collect, drag, offhand swap and
  close-during-lag before shipping.
- **Block item/money transfer features where inventories differ** (creative/spectator mode, worlds in another Multiverse-Inventories
  group such as a creative build world): otherwise mail/trade launders creative items into survival.
- Bulk sell must skip used gear (enchanted/named/damaged) unless the player explicitly sells that item.
- Never double a mob's equipment or named/enchanted drops in "extra loot" perks (dupe vector: mobs pick up player items).

## Permissions (LuckPerms)
- **`*` grants every node, including default-false and unregistered ones** (`myplugin.bot`, bypass nodes). An owner with `*`
  passes every "is a bot / bypass" check. **An explicit `false` (direct, inherited or a wildcard like `x.*`) beats `*`.**
  So staff denies must be set explicitly.
- **Group membership: never `hasPermission("group.x")`** (`*` makes the owner every rank). Use real inheritance, e.g. PAPI
  `%luckperms_inherits_group_<group>%` (`MyCore/.../config/CoreSchema.java:215`, `RanksModule.java:107`) or the LP API.
- Gate test-only features on a name list in config, not by removing a permission from the test bot.

## Bots / NPCs excluded from counts
- Player counts, AFK, rewards, "online now" lists: filter `!p.hasMetadata("NPC") && !isBot(p)` (`MyAuth/.../BotInfo.java:37`).
  Bot flag = a permission (`myplugin.bot`) or stored flag; remember `*` grants it, so prefer a stored flag for identity.

## Discord bridge (JDA 6, brief)
- JDA shaded + relocated inside the plugin; the bot module asks each sub-module for `intents()`, `listeners()`, `commands()`
  at connect (`MyAuth/.../hub/Hub.java`). Enable privileged intents on the app too.
- Components V2 messages (`TextDisplay`, containers): to keep posted cards idempotent, compare
  `m.getComponentTree().findAll(TextDisplay.class)` contents with the new card before editing (`OnboardingModule.java:82`).
- A standalone **standby** process runs the same Hub with `plugin == null` (`host.standby()`) on a second gateway session when
  the server is down; skip Bukkit-only hooks there and make both sessions render identical status text (`BotInfo`).
- Ignore bot/webhook/system authors; escape all Discord text before it hits MiniMessage.
- A slash option whose upper limit is configurable and may be "none": build it through one helper that sets only the minimum
  when there is no limit. A fixed required range baked into the option makes Discord reject large values client-side, before
  the plugin's own check ever runs, and keeps advertising a ceiling the config no longer has.
