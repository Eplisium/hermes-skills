# Modern Paper API (26.x) — what we are not using yet

Baseline: Java 25, Maven, paper-api 26.3.build.179-stable, plugin.yml, CommandExecutor, YamlConfiguration, Bukkit scheduler, Adventure/MiniMessage.
Legend: **[V]** = checked against docs.papermc.io pages last updated Aug–Sep 2026. **[U]** = not verified for 26.x; confirm in the javadocs (https://jd.papermc.io/paper) before you rely on it.

---
## 1. paper-plugin.yml vs plugin.yml
Source: https://docs.papermc.io/paper/dev/getting-started/paper-plugins/ (the docs still label it **Experimental**) [V]
- Example manifest from the docs: `name`, `version`, `main`, `api-version: '26.3'`, `bootstrapper:` (a class that implements `PluginBootstrap`), `loader:` (a class that implements `PluginLoader`). [V]
- **Bootstrapper** runs before the server starts. Use it for registry modification (enchantments, dialogs), lifecycle handlers, and building the plugin instance yourself (`createPlugin`, so you can pass values into the constructor). The docs say: "bootstrappers do not offer much new API and are highly experimental". [V]
- **Loader**: `classloader(PluginClasspathBuilder)` adds libraries at runtime (for example a Maven library resolver). It replaces `libraries:` in plugin.yml. [V]
- **Dependencies**: they go under `dependencies: server:` (and `bootstrap:`). Each entry takes `load: BEFORE|AFTER|OMIT` (default OMIT), `required` (default true) and `join-classpath` (default true). [V]
- **Classloader isolation**: a Paper plugin cannot see another plugin's classes unless that dependency sets `join-classpath: true`. Other Paper plugins cannot reach into your classloader. [V]
- **What breaks** when you switch (from the same page):
  - No `commands:` section in YAML. Register commands through the Brigadier lifecycle API (§2).
  - Cyclic load order is rejected. The docs say "It is up to you to resolve these cyclical loading issues".
  - Soft-depend reflection hacks stop working because of the isolation above.
  - Bukkit-only tooling expects plugin.yml. [V; tooling detail U]
- **When to switch**: only if you need bootstrap-time registry work (custom enchantments, dialogs in the registry, datapack registration) or real classpath isolation. Otherwise stay on plugin.yml. Brigadier commands, data components and the region schedulers all work from plugin.yml too. Brigadier needs `getLifecycleManager()` (https://docs.papermc.io/paper/dev/lifecycle/) [V].

## 2. Brigadier commands (LifecycleEvents.COMMANDS)
Sources: https://docs.papermc.io/paper/dev/command-api/basics/introduction/ , /command-tree/ , /arguments/ , /requirements/ , /suggestions/ [intro V; subpages follow the docs nav, U]
```java
public final class MyPlugin extends JavaPlugin {
  @Override public void onEnable() {
    getLifecycleManager().registerEventHandler(LifecycleEvents.COMMANDS, ev -> {
      LiteralCommandNode<CommandSourceStack> node = Commands.literal("heal")
        .requires(src -> src.getSender().hasPermission("my.heal"))
        .then(Commands.argument("target", ArgumentTypes.player())
          .then(Commands.argument("amount", IntegerArgumentType.integer(1, 20))
            .suggests((ctx, b) -> { b.suggest(5); b.suggest(20); return b.buildFuture(); })
            .executes(ctx -> {
              Player p = ctx.getArgument("target", PlayerSelectorArgumentResolver.class)
                  .resolve(ctx.getSource()).getFirst();
              int amt = IntegerArgumentType.getInteger(ctx, "amount");
              p.heal(amt); // Folia: run via p.getScheduler()
              ctx.getSource().getSender().sendRichMessage("<green>Healed " + p.getName());
              return Command.SINGLE_SUCCESS;
            })))
        .build();
      ev.registrar().register(node, "Heal a player", List.of("h"));
    });
  }
}
```
- **Argument types**:
  - Brigadier primitives: `IntegerArgumentType`, `StringArgumentType`, `BoolArgumentType`, etc.
  - Paper's `ArgumentTypes`: `player()`, `players()`, `entity()`, `blockPosition()`, `world()`, `itemStack()`, `component()`, `key()`, `resource(RegistryKey)`, …
  - Custom arguments via `CustomArgumentType`.
  [U for the exact 26.3 list; see the `io.papermc.paper.command.brigadier.argument` javadoc]
- **Simple variant**: `BasicCommand` with `execute(CommandSourceStack, String[])` and `suggest`. It is the easiest port from CommandExecutor and is registered with `registrar().register("name", basicCmd)` [U].
- **Pros over CommandExecutor**:
  - The client gets typed argument validation and red error highlighting.
  - `requires` hides the command from players who fail the check.
  - The parse tree replaces hand-written `args[]` parsing.
  - Commands are reloaded with datapacks because the handler re-runs on reload.
- **Overriding other plugins' commands**: later registration wins on name clashes. Namespaced `plugin:cmd` aliases always exist. Bukkit `commands.yml` aliases still apply. Test clashes on the real server [U].

## 3. Lifecycle, Registry and data-driven registries
- Lifecycle API: https://docs.papermc.io/paper/dev/lifecycle/ [V nav]. `LifecycleEvents.COMMANDS`, plus registry events and `DATAPACK_DISCOVERY`, are handled from the bootstrap context or the plugin.
- Registries: https://docs.papermc.io/paper/dev/registries/ [V nav]. Read them with `RegistryAccess.registryAccess().getRegistry(RegistryKey.ENCHANTMENT)`. To add entries (custom enchantments, dialogs), register in the bootstrapper:
  `ctx.getLifecycleManager().registerEventHandler(RegistryEvents.ENCHANTMENT.compose().newHandler(e -> e.registry().register(EnchantmentKeys.create(Key.key("my:lifesteal")), b -> b.description(...).supportedItems(...).maxLevel(3)...)))` [U for exact builder methods].
  This requires paper-plugin.yml with a bootstrapper. The dialogs page confirms that entries must be registered "inside a registry modification lifecycle event in your plugin's bootstrapper" [V].
- Datapack discovery: https://docs.papermc.io/paper/dev/lifecycle/datapacks/ [V nav]. A plugin can ship a datapack inside its jar and register it at bootstrap (`LifecycleEvents.DATAPACK_DISCOVERY` → `registrar().discoverPack(uri, id)`) [U for signature]. This is the cleanest way to ship worldgen, loot tables and tags.

## 4. Data Components and PDC
Source: https://docs.papermc.io/paper/dev/data-component-api/ [V]
- Read and write vanilla components directly:
  - `item.setData(DataComponentTypes.LORE, ItemLore.lore().addLine(...))`
  - `getData`, `hasData`, `unsetData`, `resetData`
  - `Material.X.getDefaultData(DataComponentTypes.MAX_DAMAGE)`
  - Valued and flag components: `GLIDER`, `EQUIPPABLE` (builder from a prototype), `CUSTOM_MODEL_DATA` (floats/flags/strings), `ENCHANTMENTS`, `RARITY`, `DAMAGE`, `WRITTEN_BOOK_CONTENT`, `TOOL`, `MAX_STACK_SIZE`.
  - `matchesWithoutData(other, Set.of(types), false)` compares items while ignoring the listed components. [V]
- `ItemStack.of(Material)` is the factory the docs use. [V]
- Prefer components over ItemMeta for anything vanilla now models as a component: equippable, gliders, food/consumable, tool, item_model, tooltip display. ItemMeta still works but is the legacy path. Some components may still be marked `@ApiStatus.Experimental` [U].
- PDC: https://docs.papermc.io/paper/dev/pdc/ [V nav]
  - Use one `NamespacedKey` per field, created once and kept in static finals.
  - Store primitives or `PersistentDataType.LIST`/`TAG_CONTAINER`, never serialized Java objects.
  - Write PDC through `ItemStack#editPersistentDataContainer` (no meta round-trip) or `editMeta` [U for the edit helper].
  - The PDC also works on entities, chunks, worlds and tile states.

## 5. Scheduling and Folia readiness
Source: https://docs.papermc.io/paper/dev/folia-support/ [V]
- Add `folia-supported: true` to plugin.yml. Without the flag, Folia refuses to load the plugin. [V]
- Schedulers, and where they are reached:
  - `server.getGlobalRegionScheduler()`: global and world state (time, weather, no location).
  - `server.getRegionScheduler()`: `execute/run/runDelayed(plugin, location|world+chunk, task)`.
  - `entity.getScheduler()`: follows the entity. The docs say to use it for entity work "instead of the region schedulers".
  - `server.getAsyncScheduler()`: off-thread work with real time units.
  [V names]
- All four also exist on plain Paper, so one code path covers both servers. Replace `BukkitScheduler.runTask*` with the matching scheduler:
  - Player or entity mutation → EntityScheduler.
  - Block or location work → RegionScheduler.
  - Global state → Global.
  - IO and HTTP → Async.
- Folia rules:
  - No `Bukkit.getScheduler()`.
  - No cross-region access. Use `teleportAsync` and `getChunkAtAsync`.
  - Do not cache `World` or `Entity` state across threads.
  - Check ownership with `Bukkit.isOwnedByCurrentRegion(...)`.
  [U for the exact helper names; see https://docs.papermc.io/folia/]

## 6. Dialog API and UI (ADOPTED: inline dialogs are in production use)
Source: https://docs.papermc.io/paper/dev/dialogs/ (updated Sep 27 2026) [V]
- In use without paper-plugin.yml: MyAuth builds dialogs inline (`Dialog.create(b -> b.empty().base(DialogBase...).type(DialogType.multiAction(...)))`,
  `DialogInput.text/singleOption`, `DialogAction.customClick((resp, aud) -> ..., ClickCallback.Options)`), see its `hub/InGame.java`
  `form()` and `SuggestInGame`/`TicketInGame`. The callback runs off the main thread: hop to main before touching Bukkit.
  Wrap `showDialog` in try/catch with a chat fallback. Only registry-registered dialogs need the bootstrapper.
- Native client dialogs (forms) are defined with body text, inputs and action buttons. You can register them in the dialog registry from the bootstrapper or build them inline, then call `audience.showDialog(dialog)`.
- They can be shown during configuration (`AsyncPlayerConnectionConfigureEvent`, so before join) for rules or ToS gates. [V]
- Custom click actions arrive as an event carrying `getTag()` → `BinaryTagHolder`. Parse it with `TagStringIO.tagStringIO().asCompound(snbt)`. [V] This replaces chest-GUI and sign or anvil text-input hacks.
- Other UI:
  - `DataComponentTypes.ITEM_MODEL` plus resource packs for custom items, with no CMD-integer hacks [U].
  - Display entities (`TextDisplay`/`ItemDisplay`/`BlockDisplay`) for holograms in place of armor stands [U for 26.x changes].
  - `Player#sendRichMessage` uses MiniMessage directly (as in §2) [U].

## 7. Build tooling
- Project setup: https://docs.papermc.io/paper/dev/project-setup/. paperweight-userdev: https://docs.papermc.io/paper/dev/userdev/ [V nav]
- **Maven** is fine for API-only plugins, so stay on it.
- **Gradle + paperweight-userdev** is needed only for NMS. It gives Mojang-mapped server internals. Since 1.20.5, Paper runs Mojang-mapped at runtime, so no reobf is needed for Paper-only targets [U for 26.x wording].
- **run-paper** (https://github.com/jpenilla/run-task) provides `./gradlew runServer` with a pinned version, auto-downloads the server and supports hot reload. The Maven alternative is a script that copies the jar into a test server.
- **Shading**: use maven-shade-plugin and relocate every shaded lib under `your.pkg.libs`. Better: don't shade anything Paper already provides (Adventure, Gson, Brigadier, SnakeYAML). Use `libraries:` (plugin.yml) or a PluginLoader so Maven Central jars download at runtime.
- **Java**: 26.x needs a modern JDK. We build on 25, and Paper's current minimum should be checked in the project-setup page [U].

## 8. Testing
- MockBukkit (https://github.com/MockBukkit/MockBukkit, docs https://docs.mockbukkit.org/) is the de-facto unit-test server. It lags new Paper versions, so check that a 26.x-compatible release exists before relying on it [U]. Brigadier, Dialog and Folia APIs are likely only partly mocked [U].
- Alternatives:
  - Keep pure logic out of Bukkit types and unit-test it with plain JUnit.
  - Run integration tests on a run-paper or headless server with a smoke-test plugin.
  - Drive bot clients (for example Mineflayer) for end-to-end tests.

## 9. Performance and safety
- `world.getChunkAtAsync(x, z)` / `teleportAsync` return CompletableFutures. Never force sync chunk loads (`getChunkAt`, `getBlockAt` in unloaded areas) inside loops [U for 26.x javadoc].
- Never touch the Bukkit API from async tasks except thread-safe calls (messages, PDC reads on snapshots). Hop back with the right scheduler (§5).
- Timings is removed. Profile with **spark** (`/spark profiler`), which Paper bundles: https://docs.papermc.io/paper/profiling/ [V nav].
- Keep per-tick work O(online players). Batch entity scans, cache `NamespacedKey` and `Component`/MiniMessage templates, and avoid `getNearbyEntities` with large radii every tick.
- Do YAML IO async and save on a debounce, not per event.

## 10. Adopt next (priority order)
| # | Adopt | Benefit | Migration cost |
|---|---|---|---|
| 1 | Brigadier `LifecycleEvents.COMMANDS` (start with `BasicCommand`) | Client-side validation and suggestions, permission-hidden nodes | Low–Med: one command at a time, keep plugin.yml |
| 2 | Region/Entity/Async schedulers + `folia-supported` | Folia-ready, clearer thread ownership | Med: audit every `runTask*` |
| 3 | Data Components on items | Access to vanilla features (equippable, glider, item_model) without ItemMeta hacks | Low |
| 4 | Async chunk/teleport APIs + spark profiling | Removes main-thread stalls | Low |
| 5 | Dialog API for forms/confirmations (done in MyAuth; spread to other plugins' text input) | Native UI in place of chest-GUI and anvil input hacks | Med |
| 6 | Runtime `libraries:` and less shading | Smaller jars, no relocation conflicts | Low |
| 7 | paper-plugin.yml + bootstrapper (only for registry/datapack work) | Custom enchantments, bootstrap datapacks | Med–High: experimental, YAML commands removed |
| 8 | MockBukkit/JUnit + run-paper style dev server (Gradle) | Faster feedback, CI | Med: build-tool change if moving to Gradle |
