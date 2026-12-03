---
name: minecraft-plugin-dev
description: "Use when writing or fixing Paper/Bukkit plugins (26.x). Patterns, pitfalls, testing, GUI polish, plugin swaps, CMI hooks."
version: 1.0.0
author: Eplisium, Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [minecraft, paper, bukkit, plugin, java, maven, cmi, reverse-engineering]
    related_skills: [minecraft-server-builder]
---

# Minecraft plugin development: the master playbook

Everything we learned building eight Paper plugins (an EssentialsX fork plus Auth/Core/Econ/Homes/Pets/Staff/Trees) on Paper 26.3 / Java 25,
plus current Paper API practice and reverse-engineered notes on CMI. Server-specific ops (deploys, ranks, the live server)
belong in a per-server skill of your own; this skill is the **how to write plugin code** layer.

## When to Use
- Writing, refactoring, reviewing or debugging any Paper/Bukkit/Spigot plugin.
- Hooking another plugin (CMI, Vault, LuckPerms, PacketEvents, PAPI, WorldGuard, AxGraves...).
- A behaviour "changed after the 26.x update", or a third-party plugin misbehaves and you need to read its code.
- Planning tests for a plugin feature.

## Load the right reference (read before coding)
- `references/patterns.md`: project layout, pom/shading (asm 9.11 for Java 25), plugin.yml load order, modules, config/messages/menus,
  migrations, soft hooks, reflection hooks, PDC, GUIs, threading, SQLite, money, permissions, Discord bridge.
- `references/paper-26x-pitfalls.md`: every 26.x data/API change that bit us (tags, structure NBT, item format, teams...).
- `references/testing.md`: JUnit scope, scratch servers, Mineflayer puppet bots, RCON quirks, live-test-then-cleanup,
  testing pet/mob AI, deploy flow.
- `references/modern-paper-api.md`: what we have NOT adopted yet (Brigadier, Folia schedulers, Data Components, Dialogs,
  paper-plugin.yml, runtime libraries) with a cited "adopt next" list. Items marked [U] are unverified for 26.x.
- `references/cmi-api.md`: CMI 9.8.11.0 / CMILib 1.6.1.0 reverse-engineered: API entry points, events, command hijacks,
  full bypass-permission list, placeholders, version diff, upgrade checklist.
- `references/gui-polish.md`: the GUI parity workflow (capture the reference GUI to PNG, design system first, parallel
  restyle waves, compare images), better-than-CMI ideas, pitfalls.
- `references/client-side-fake-blocks.md`: per-player fake blocks (cutaway/x-ray/preview views): send queue, the
  three ways the client re-learns real blocks and how to re-hide each, restore on every exit, bot proofs; x-ray from
  above (column trim + per-section sends + packetevents rewrite for no lag, keep-only-built model with ores/plants/
  structures hidden, room-shell outline, pictures from received packets) and hiding the HUD by borrowing
  creative/spectator (what each hides, what input survives, creative hardening, inventory-plugin hook).
- `references/testing.md` also covers bot suites with GrimAC on scratch (look + `tick_end`, aim before placing, raw
  dig FastBreak, read Grim's sqlite store).
- `references/review-checklist.md`: bug classes to hand review children in a debugging round (lifecycle leaks, YAML
  parse-swallow overwrites, cached Locations after world unload, creative pick-block container dupes, potion/fire PvP
  bypasses, offline-farm loot learning, console-forced command bypasses, structure snapshot-restore dupes, job
  runners that treat a failure as complete, ground-dropped deliveries, expiry deleting owned data, minigame/arena
  stash-restore crash windows, crafting-grid kit leaks, queue fight escapes, hide/isolation leaks).
- `references/money-and-bound-items.md`: read before any feature that pays money (jobs, rewards) or gives items that
  must stay with one player: bound-item routes that inventory guards miss, pay models and farm bounds, crash and
  rejoin double-pay, confirm clicks, and the read-only exploit review to run after a merge.
- `references/essentialsx.md`: EssentialsX 2.22.0 vs 2.22.1-dev+27, all 9 modules (GeoIP deep-dive: MaxMind license key,
  privacy), dev API + events, and design patterns worth copying (net.ess3.provider abstraction, VersionUtil, async teleport,
  AlternativeCommandsHandler command yielding, MiniMessage i18n, EssentialsUpgrade migrations). Verdict: don't run it
  alongside CMI (commands yield to CMI, Vault economy race with CMIEInjector); use it as a pattern library.
  On Paper 26.2+ only dev builds list the version as supported (VersionUtil); stable 2.22.0 stops at 26.1.

Anything players SEE (custom items, 3D models, cosmetics, display-entity rigs, core shaders): load `minecraft-modeling` first.

## Golden rules (the short version)
1. **Hooks resolve on the first tick, never in onEnable**, and every optional dependency is `softdepend` + guarded
   (catch `NoClassDefFoundError`/`NoSuchMethodError`). Vault economy via CMIEInjector registers late.
2. **Optional libraries stay off the class path when absent**: one hook class, held in an `Object` field (PacketEvents).
   A `catch (NoClassDefFoundError)` around the call is not enough when the optional type appears in a field, method
   signature or lambda of the class that the plugin loads anyway: that class fails to link and the WHOLE plugin fails to
   enable. Keep every optional type inside a holder class touched only after `isPluginEnabled(...)`, and boot one
   scratch run with the optional plugin removed.
3. **Main thread for Bukkit, off-thread for IO** (DB, HTTP). Console/RCON commands must reply before returning.
4. **Money is long cents and atomic**: take, give, refund on failure. Never trust a balance read twice. For item/money transfers, trace ownership through durable storage, delivery and compensation; queued work or a handled command is not proof of delivery. Require conservation tests for partial failure, retry and shutdown before accepting a transfer fix.
   When you find a LIVE free-value exploit (refund + item both land), pause that feature live right away with its config toggle + reload (backup first), and have the fix's deploy script switch it back on; check the logs for how often it already happened.
5. **Permissions**: LuckPerms `*` grants everything, explicit `false` beats wildcards; check ranks by inheritance (PAPI), not `hasPermission("group.x")`.
   Whenever a third-party plugin adds bypass nodes, add them to the staff deny lists (see cmi-api.md).
   In OUR code, every perk node (`*.free`, `*.bypass*`, `*.unlimited`, `limit.<n>`, `*.exclude`, `*.exempt`) must count only
   when explicitly granted, and declare it `default: false` in plugin.yml. **Caveat (proven 2026-11-04, MyGuilds):**
   under LuckPerms, `isPermissionSet(node)` is TRUE for a `*` holder (`LuckPermsPermissible.isPermissionSet` = result !=
   UNDEFINED), so `isPermissionSet && hasPermission` does NOT exclude `*`. For a real exact-node check, ask the LP API which
   node decided it (MyGuilds `hook/ExactPerm`: `user.getCachedData().getPermissionData().queryPermission(node)`
   result's node key must equal the node), or keep explicit `false` denies on staff groups (below):
   staff with `*` otherwise repair free, skip costs/cooldowns, lift enchant caps and vanish from baltop. When LP reports NO
   deciding node, the exact-node check must return false unless the Bukkit default is `TRUE`: a grant that only comes
   from `default: op` (or an undeclared node, which Bukkit treats as op) has no LP node, so returning true lets ops skip
   every cost. Classify each node before converting it: ADVANTAGE (free/cost/cooldown/warmup bypass, unlimited, limit.N,
   kick/AFK exempt) uses the exact check + `default: false`; STAFF POWER (punishment protection, filter bypass,
   see-vanished, edit others) stays plain `hasPermission`. The owner expects
   staff to pay and wait like players unless they grant a perk on purpose; when staff get a perk they shouldn't, fix it
   live with `lp group <owner|admin|mod> permission set <node> false` (no restart) and save the commands as a repo script.
6. **Config reads**: `getX(path, def)` ignores bundled defaults; versioned, pure, unit-tested migrations with a backup first.
7. **GUIs**: InventoryHolder, cancel every click/drag, PDC-tag display items and purge them, open the next menu next tick.
   The owner expects every GUI to look and click like CMI's (same slots, same click meanings) and to be more polished than
   it. Build on one shared design system and prove the look with rendered screenshots: `references/gui-polish.md`.
   Same gate for anything visual (cosmetics, wings, HUD, holograms): a fix is not done until the owner's eyes are on it
   (real-client before/after shots of the same moves, sent and waited on); this overrides ship-at-once.
8. **Commands others hijack** (CMI: tp, item, kill, give, clear, gamerule, time, weather, msg...): call `minecraft:<cmd>` from code/console.
9. **Prove behavior with the exact built JAR**: unit tests for logic, then real player join/command and explicit permission allow/deny cases on a disposable server. Keep compilation, plugin enablement and gameplay proof separate; assert server-side before/after and clean up in `finally`. Use the lightweight protocol-client recipe in `references/testing.md` for text-only features.
10. **Ship**: bump only the changed plugin +0.0.1 unless the owner explicitly requests a target version; use that exact target for a baseline jump. Create an annotated tag, push, and announce any restart with its reason.

## Plugin inventory and version-only releases
- **Inventory:** query `scripts/rcon.sh "plugins"`, then batch `"version <Plugin>"` for every listed plugin when a complete version list is requested; reconcile the parsed names and count with the live list. README inventory tables and jar filenames can lag behind the running server. Distinguish original plugins from maintained forks, and saved-location homes from portable-building homes.
- **Feature guides:** confirm the running plugin version via RCON; compare the release tag and checkout (`git rev-parse HEAD 'v<version>^{}'`) and identify any uncommitted changes. A matching tag and version is evidence of source alignment, not proof the running jar was built from that source. Read the actual handlers and permission checks alongside the command descriptor, docs, all live configuration files and feature-specific files; old docs, defaults, and plugin names can misrepresent capabilities. Check feature toggles, per-world rules and permission gates before describing commands as available: registration alone does not establish that a feature is enabled. Treat settings read from disk as configured values, not proof of loaded runtime state if a reload is uncertain. For catalogues, enumerate the live entries, prices and enable/visibility rules, including per-entry overrides, before claiming a complete list. Read only the configuration files needed for the guide; exclude player-state stores from bulk output because they may contain private identities, locations and inventories. Explain the player workflow, staff-only actions, storage limitations, costs and integration conditions; label configured, code-inferred and gameplay-tested behavior separately. When asked for improvements, prioritize proposals against observed limitations and existing capabilities, and distinguish untested risks or feature ideas from confirmed defects. When asked for a developer-style explanation, give concrete mechanics in a knowledgeable voice without inventing personal authorship. Deliver the actual requested explanation after collecting evidence, not a final status update in its place; if only partial evidence is available, give the supported answer and identify the gaps.
- **Version-only release:** inspect git status and the build's version source first; keep unrelated work untouched. For Maven plugins with filtered `plugin.yml`, change the project version in `pom.xml`, run `JAVA_HOME=/opt/jdk-25.0.3+9 ~/.local/maven/bin/mvn -B -q clean package`, then open the resulting jar with Python `zipfile` and assert its embedded `plugin.yml` version matches the requested target. Aggregate Surefire XML counts, including skipped tests, rather than treating a successful build as proof every test ran.
- **Publish and stage:** commit only the scoped change, create an annotated release tag, push both, and verify remote refs. Back up the previous plugin jar outside `plugins/`, leave exactly one replacement jar there, and compare its SHA-256 with the build artifact. Record the release through the server's dev-changelog workflow.
- **Separate staged from live:** replacing a jar does not change the plugin already loaded in Java. For a version-only change, avoid an unnecessary interruption and explicitly report 'staged for next restart'; do not call the new version live until RCON reports it after startup. If immediate activation is required, follow the server's announced restart procedure rather than hot-reloading.

## Reading third-party plugin code (CMI and friends)
0. **Check for real source first** (GitHub API `users/<dev>/repos`). Zrips: `Zrips/CMILib` (open source, Apache-2.0),
   `Zrips/CMI-API` (official dev API, Maven via JitPack; compile against this instead of the premium jar), `Zrips/CMI`
   (no source: default configs/translations + the official **issue tracker** for bug reports), `Zrips/Jobs` and `Zrips/Residence` (open).
   CMI itself is closed-source premium, so decompiling stays the only way to read its internals.
   **Read the repo's licence before deciding how to port:** GPL/LGPL/MIT/Apache source may be ported into MyEssentials (GPL-3)
   with a credit line in the class javadoc + the feature doc; premium/closed = behaviour, names, perms and keys only.
   Also list upstream releases (`gh api repos/<o>/<r>/releases`) against the LIVE jar version: when upstream is newer,
   port the newer features too, but read the LIVE jar's decompile for stored data, because value formats can change
   between versions (a PDC string that held a `ClickType` name in one release holds a new enum name in the next).
1. Use a binary-analysis toolkit on the JAR. REA (`mcp__rea__open_binary`,
   `inspect_artifact`) gives the jar inventory and hashes; for a version diff, hash every entry in Python (REA's
   `compare_artifacts` needs both multi-MB evidence blobs inline, impractical).
2. Decompile with Vineflower: `/opt/jdk-25.0.3+9/bin/java -jar ~/.local/share/java/vineflower-1.12.0.jar in.jar outdir/`.
3. Diff old vs new source trees (`diff -rq`, then read the changed classes). Check plugin.yml, bundled configs/locales.
4. Premium plugins (CMI): keep notes and summaries only, never publish their code.
5. **Before installing an update, grep our configs for every command whose code changed.** This is how the 9.8.11.0
   titlemsg regression was found (below).

## Known third-party regressions
- **CMI 9.8.11.0: `/cmi titlemsg <player>` is broken** (leftover debug code shows "tttt / 111 / 2222" instead of the text;
  `commands/list/titlemsg.java`). `titlemsg all` still works. Use vanilla `minecraft:title <player> title|actionbar {json}` instead.
  Our ChatFilter caps rule was switched (backup `ChatFilter.yml.bak-titlemsg`). Reported as **Zrips/CMI#10468** (live repro:
  `~/mc/server/bot/titlemsg-repro.js` captures title packets). On each CMI update rerun the repro; revert when fixed.
- **Reporting upstream:** search issues first (`gh issue list -R Zrips/CMI --state all --search ...`), follow the repo's
  `.github/ISSUE_TEMPLATE/bug_report.yml` fields, include a live packet-level repro, describe the code location but never paste
  decompiled premium source. Ask the account owner before posting (issues are public, under their name).

## Big clean-room clone of a premium plugin (MyEssentials pattern)
Fork the open-source base (EssentialsX, GPL) as a real git fork with `upstream` push disabled. Put all own code in ONE new
module, override commands by registering the same label (upstream stays at `/e<cmd>`). Ship it as ONE plugin under the
owner's brand: one jar whose plugin.yml has the new name plus `provides: [<UpstreamName>, <AddonName>]`, so Vault, PAPI and
`depend:` lists that look up the old name keep resolving. Write an idempotent first-start migration of the old data folders
(copy, rename the old ones to `*.migrated-<date>`, write a marker), and test it on a copy of live data. The owner expects
`/pl` and player-facing text to show only our brand, never the upstream name. Track
the premium plugin with a generated parity manifest (commands, usage, perms, placeholders) and a status per row
(build/done/essentialsx/owned-by-our-plugin). Rows covered by the base still need a per-row gap check against the premium
plugin's usage strings. **Command parity is not full parity:** when every command row is done, scan one level deeper:
every config option in the premium plugin's live config files, every placeholder and every API event from the manifest,
matched against our resources + source (kebab-case and squashed-name match). For MyEssentials this is
`tools/cmi-parity/deep_coverage.py` (writes `parity/deep/{config,placeholder,event}-gaps.md`); rerun it after each merge to
see what's left. With the command matrix at 100% it still found hundreds of missing options and placeholders. The matcher is
heuristic, so each worker greps the code before building an item and reports "already covered (file)" instead.
Make the matcher count every quoted key in the compat/placeholder classes, not only literal `put(...)` calls: keys
registered through `List.of` loops otherwise show as missing and inflate the gap (142 reported vs 17 real). Normalise
event names too (drop `Async`/`Event` suffixes), or built events stay flagged. Treat the config-option count as an upper
bound: options we carry under a different name still show. Every new
option must be read by real code (reject config-only keys), and a changed default on an existing key needs a one-time
in-plugin migration, because live configs keep the old value. Split the gaps into domain workers
(placeholders by user/server, chat, AFK/combat, world QoL, items/misc, admin, event API), default every new option to the
premium plugin's LIVE value, and list new bypass nodes for the staff deny script. Build in parallel waves of workers (see `subagent-driven-development` references/parallel-feature-waves.md),
then one integration worker per wave runs every bot suite on a scratch server. Legal: behaviour, names, perms and config
keys only, never the decompiled premium code; workers must not open it. Import the live data read-only and prove the
import is idempotent (second run = 0 changes). Swap only with the owner's OK, a generated LuckPerms grant script, and a
swap checklist.

## Folding a standalone plugin into a bigger one as a feature (e.g. one of your plugins into your EssentialsX fork)
The owner wants fewer jars: "put plugin X into our Essentials fork, all of it, nicely configurable". Procedure:
1. **Inventory the old plugin's live footprint first:** every `NamespacedKey(plugin, ...)` (chunk, player, item PDC),
   data files (`state.yml` one-time flags, DBs), command labels + aliases, permission nodes, soft hooks, and any other
   plugin/script/bot test that names it (`grep -rIl <Name>\|<name>` over projects, `scripts/`, `bot/`, live configs).
   Diff the live config/messages against the jar's bundled ones (`diff <(unzip -p <jar> config.yml) plugins/<X>/config.yml`)
   to know what the migration really has to carry. Grep for the old plugin's DATA-FOLDER PATH too (another plugin may
   open its DB read-only, which `provides:` does not cover), and remember PDC items also sit in inventory-snapshot
   stores (Multiverse-Inventories json), not only in live inventories. Check who holds its nodes with
   `strings plugins/LuckPerms/luckperms-h2-v2.mv.db | grep -o '<name>\.[a-z.*]*' | sort | uniq -c`.
   For a THIRD-PARTY plugin, also find our own band-aids for it in other plugins (`grep -rn '<plugin-name>'` over
   `~/projects/*/src`: listener wrappers, default-setters, opt-in hooks such as MyCore `ChestSortGuard` /
   `ChestSortDefaults`). Build each band-aid's rule INTO the port (it is a known bug of the original), keep any opt-in
   contract other plugins rely on (e.g. a holder's `chestSortAllowed(HumanEntity)`), and leave the old band-aid in
   place: it looks the old plugin up by name and becomes a no-op once that jar is gone, so no second deploy is needed.
2. **Brief rules for the port (behaviour-identical, then configurable):**
   - Pin every PDC key to the old namespace (`new NamespacedKey("<oldname>", key)`) and unit-test the exact strings;
     the host plugin's namespace would silently drop every placed-block mark and player toggle.
     Parse every stored value leniently across ALL historical formats of the old plugin (unknown -> configured default,
     never an exception thrown on each event), unit-test each form, and don't write PDC until the player changes a
     setting, so defaults stay config-driven.
   - Keep player-facing command labels/aliases (bot suites and players use them); scan live jars for clashes.
   - Give plugin items built on a common vanilla base (keys on tripwire hooks, tokens on paper) their own look
     (`custom_model_data` string + pack art) and re-skin old copies on sight by PDC: the plain base item also drops as
     loot, and players read a renamed vanilla item as "a key that doesn't work". A plain base item with no PDC gets a
     clear refusal line, never a silent no-op.
   - New canonical nodes under the host's prefix, but still honour an explicit NEGATION of the old node, so old deny
     lines keep working.
   - Refuse to start the feature (MyEssentials `FeatureUnavailable`) while the standalone plugin is still enabled: two copies
     act on the same events (double felling, double payouts).
   - Every old option moves into the host's `features.<id>` block with the same defaults; new knobs default to today's
     behaviour and must be read by real code. Messages move into the host's messages file in its house style.
   - Optional hooks: no new hard compile deps in the host; look plugins up by the name they PROVIDE (e.g. a forked
     AuraSkills jar named `MyRPG` that declares `provides: AuraSkills`), resolve on the first tick.
   - Idempotent first-start migration: carry config/message values only where they differ from the old bundled
     defaults, carry one-time flags (so old imports never re-run), rename the old folder `*.migrated-<date>`, write a
     marker; test on a COPY of the live folder, second boot = no changes.
3. **Proof on scratch with the old jar removed:** migration line on boot 1, none on boot 2; a boot with the live host
   config lacking the new block (defaults merge); the old plugin's existing bot suites unchanged; a block/item marked by
   the OLD jar still recognised after the swap; `/<host> reload` twice then one action = exactly one effect.
4. **Deploy:** one jar swap with the old jar moved out in the same stop (PRE_START), DEV-CHANGELOG entry "in progress"
   before dispatching the builder. Delegated builds get a brief file in the host repo's `.hermes/plans/` and a worktree.
   When the ask includes "debug it and make it better", do the reverse-engineering read yourself first and put a
   numbered bug list (B1..Bn, each with the mechanism and the required test) in the brief, plus the paths of the
   decompile/source you already produced so the builder doesn't redo REA. Typical inventory-plugin bugs to check:
   acting on plugin GUI holders, `getHolder()` instead of `getHolder(false)` (block-state snapshot per call), static
   caches never cleared on reload, data only readable from the jar (not owner-editable), spectator/disabled-world
   gaps, bound items moved by bulk transfers, container changes not logged to CoreProtect, update checkers phoning out.

## Replacing a live plugin suite (swap checklist)
Most post-swap breakage came from assumptions, not code. Before the swap, and again on the first day after it:
1. **Prove every command's new owner by reading that plugin's plugin.yml `commands:`.** Never trust a parity row that says
   another plugin owns a feature: a plugin named "Homes" turned out to be house plots, so /home had no owner and no permissions.
2. **Migrate the data into the store the new owner actually reads.** Importing it into a side store doesn't make the
   feature work. Run file migrations with the server stopped.
3. **Grant the new permission nodes for every row the grant generator marks UNMAPPED.** Default-op nodes silently lock
   players out.
4. **Diff the old plugin's module and feature toggles against every `enabled: false` in the new config.** Features left
   off "until the swap" (skins in offline mode, for example) stay off forever otherwise.
5. **Grep every other plugin's configs AND source for the removed plugins' placeholders** (`%cmi_*%`, `%ptm_*%`...).
   Register a compat PAPI expansion under the old identifier for each one still in use, or the ranks and scoreboards that
   read them quietly return 0.
6. **Watch the first restart's log for one-time upgrade code from the base project.** It can rewrite imported data it
   doesn't recognise (an EssentialsX mail upgrade wiped map-format mail). Make the upgrade skip data that's already in the new
   format.
7. **Disable base-project commands that duplicate the premium plugin's** (`disabled-commands:`). Keep only real extras
   (/r, /rtoggle...). Write the keep/disable list from a generated diff, and check nothing else dispatches the disabled
   commands.
8. **Roll new message defaults into live files automatically, inside the plugin.** Ship a generated defaults-history
   (every value each messages/menus key ever had as a default, built from git history by a script re-run at release) and
   at startup replace live values equal to ANY old default, rebuild keys that changed type (string <-> section), drop
   retired default keys, keep owner edits, write one `.pre-<ver>.bak`, stamp version+checksum so it runs once. A unit test
   fails if the history is stale. Without it every GUI/message restyle leaves upgraded servers showing old wording or raw
   `<tags>`, because loaders only add missing keys.
9. **Flip every "off until the swap" default after the swap.** A feature disabled in the bundled config leaves its
   command unregistered on fresh installs and scratch servers (upstream then reports "improperly loaded" /
   ClassNotFoundException for the label), even though live works because someone enabled it by hand.
10. **Script the stopped-server switch, and write it so that every failure leaves a server that starts.** One script,
   run while the server is down, does the backup, the jar swap and the config edits; it lives in the plugin's repo.
   - Order: back up the data folder and the old jar first and verify the copy (file count), and only then move the old
     jar out. If the backup fails, take the NEW jar out again, so the server comes up exactly as it was. Wrap the whole
     switch in a catch that does the same: both jars in `plugins/` load one main class twice, neither loses the feature.
   - Config edits in other plugins' files come after the jar swap and only warn on failure (distinct exit code), and
     each one refuses rather than guesses: change the one line as text, parse the file before and after, and require
     that everything except the added value compares equal. A list written in another YAML style is a refusal.
   - Safe to run twice (second run changes nothing), a `rollback` mode that restores the old jar and renames the data
     folder back with progress kept, path overrides through env so it runs on a copy, and one grep-able prefix on every
     result line.
   - Rehearse on a copy of the live files: the switch, a second run, the rollback, and each failure on purpose (new jar
     missing, backup folder unwritable, data folder missing, the config line in a shape the editor does not handle).
     After every case list the jars: exactly one of the two must be there.

## Pitfalls
- **"Bring back a vanilla mechanic that disappeared" asks: check Paper's `unsupported-settings` before writing code.**
  Paper blocks some vanilla behaviour that Mojang still ships (attribute swapping: `update-equipment-on-player-actions:
  true`, MC-28289 still open in vanilla 26.3). Grep the decompiled server for the flag's readers. When the field is a
  plain public non-final field read on every use (`GlobalConfiguration.get().unsupportedSettings.<x>`), a MyEssentials feature
  can flip it at runtime by reflection, restore Paper's value on disable, and re-check on a timer (`/paper reload`
  rebuilds the config objects). Worked example: MyEssentials `attributeswap/` (0.2.10). Proof: same-flush
  `bot.setQuickBarSlot(1); bot.attack(cow)` on a 1000 HP NoAI cow (sword 8 -> stick: 8 with swapping, 0.21 without).
- **Any tool that shows another plugin's command log (CoreProtect `co_command`, console logs) must redact auth commands.**
  Auth plugins take the password as a command argument (`/login <pw>`, `/register <pw> <pw>`, `/changepassword`), and
  command loggers store the whole line, so a staff lookup prints players' passwords. Redact on the first token, any case,
  with or without a `plugin:` prefix, from a configurable label list seeded from the auth plugin's plugin.yml; unit-test
  it exhaustively. Also add those labels to the logger's own blacklist.
- **Staff money displays read the REAL balance.** Any "test money"/virtual-balance mode that hooks `getMoney()` makes Vault
  report a fake balance; staff views and audits must read the underlying stored value, and staff adjust tools must refuse
  while the fake mode is active for the target.
- **Reloadable features leak `registerEvents(new X(..), plugin)` listeners.** A feature's `disable()` that only does
  `HandlerList.unregisterAll(this)` leaves every inline-constructed helper listener registered, so each `/myess reload`
  (or anything calling `reloadAll()`) stacks one more copy: e.g. 3 identical "Teleporting in 2s" boss bars + 3 "Don't
  move" lines after 2 reloads (MyEssentials 0.1.94, `WarmupInfo`; same leak in `Immortality`, `RespawnPriority`). Hold every
  listener in a field, unregister + clear its state in `disable()`. Guard: MyEssentials `feature/FeatureListenerLeakTest` (source
  scan of every `implements Feature`). Symptom signature: N identical copies of one UI element/message = N listener
  instances, count = reloads since restart + 1. Prove with `bot/warmup-bossbar-test.js --reloads=2` (counts boss_bar adds).
- **Anything that runs commands from a player-writable block or item is a privilege escalation unless provenance is
  checked.** A sign line like `[ic:<name>]` that triggers a configured (often console) command must be refused in
  `SignChangeEvent` for writers without the admin node, and the trigger must require a PDC marker set when a permitted
  player made it. Same for command-bearing items: never merge console commands onto an item without the node.
- **Every tool that edits a world object (armor stands, item frames, paintings, signs via command, spawner editors) needs
  a build/claim check** on the object AND on any destination it moves it to. Fire a synthetic cancellable interact event
  the protection plugins (WorldGuard, GriefPrevention forks) listen to, or query WorldGuard by reflection; "in reach" is
  not permission.
- **After any deploy that edited configs while stopped, re-grep every added line once the server is up**: a
  plugin that regenerates its config on start drops lines silently, and "PRE_START reported added" is not proof.
- **Plugins that move players into another world or game mode (minigames, arenas, events)** collide with every
  inventory/combat/world plugin on the server. Rules (worked example: an in-house duel/minigame plugin):
  1. Stash inventory (armour + offhand), XP, health, food, effects, game mode, flight and location to disk (fsync +
     atomic rename) BEFORE changing anything; archive only after the restore. Restore on finish, quit, onDisable and join.
     Call `p.saveData()` after the restore and BEFORE archiving the stash (or deleting a handed-over pending file):
     with `player-auto-save.rate: -1` players save only every world autosave (5 min), so a hard crash in that window
     reloads the kit `.dat` with no stash left. The stash covers only `getInventory()`: clear the cursor AND the 2x2
     crafting grid (`getOpenInventory().getTopInventory()` type CRAFTING, slots 1-4) on every exit, kit items too,
     because vanilla returns grid items to the inventory on close/logout; also strip kit-tagged items found outside
     the arena (join, inventory click) as a backstop.
  7. Re-run every eligibility check (combat, dead, jailed, mode, zone) for each player at MATCH START, not only at
     enqueue: a queued player can start a fight and use the pairing as an escape. Track combat on `EntityDamageEvent` +
     `DamageSource`, not EDBEE `ignoreCancelled` (skill plugins cancel and re-apply melee). Wrap each player's part of
     the end-of-match loop in try/catch and release the slot/arena reset in `finally`, so one bad restore can't lock
     the arena and strand the rest; guard delayed respawn-kit tasks with "still in this match and not over".
  2. Combat-tag plugins tag duel hits, then block your respawn teleports and kill "combat loggers" after you restored
     their real items. Grant the tag plugin's bypass node through a temporary `PermissionAttachment` for the duel.
  3. Per-gamemode inventory plugins (MyInv, GameModeInventories) swap inventories on any `setGameMode`, so forcing
     survival on a creative player overwrites their survival inventory. Refuse creative/spectator at queue time and add
     the arena world to that plugin's ignore list. Borrowing a game mode in place (no world change) needs a PDC-mark
     hook in that plugin instead: client-side-fake-blocks.md "Hiding the HUD".
  4. Multiverse-Core enforces the destination world's game mode/flight a tick after the world change: re-apply the
     stashed mode/flight a few ticks after the return trip. Skill plugins re-add bonus hearts late too: top health up later.
  5. Exclude the world from pet follow, skill (AuraSkills `disabled_worlds`) and claim-PvP rules via a PRE_START config
     script, dry-run on copies, idempotent. **Some plugins rewrite their per-world config at startup from the worlds
     loaded at that moment** (GriefPrevention and forks): a world your plugin creates later loses its lines on every
     restart and falls back to defaults (PvP rules, logout punish, claims ON). Add `loadbefore: [<that plugin>]` so the
     world exists first, and prove it with 2+ scratch restarts that the lines survive. Live hotfix: edit + `gpreload`.
  6. Zone checks (goals, void) poll positions on a short timer as well as PlayerMoveEvent: server-side teleports and lag
     don't fire move events.
- **Generated structures placed by a plugin (themed arenas, maps from an offline mockup generator):**
  1. Port the generator to a pure-Java layout class (no Bukkit; a map of packed xyz -> block-state string) with a
     `port` flag: `port=true` reproduces the reference generator byte-for-byte, so you can prove the port by dumping
     both and diffing (0 diff), and `port=false` is the live-safe variant. A layout change then goes into BOTH the
     generator and the port, followed by a re-diff.
  2. Make the live variant still: swap gravity blocks (concrete powder, sand) for look-alikes that don't fall
     (snow_block), put ice under and around any water so it can't pour, and cancel BlockFade/FromTo/Form/Spread,
     LeavesDecay and BlockBurn in that world. Otherwise every game starts on a slightly different map.
  3. Place the blocks with a job queue that uses a time budget per tick (a few ms), not a fixed count per tick.
     Prebuild in the background a while after startup, and finish a queued job on the spot when a game needs that
     arena. Store a layout version for each slot and bump it to force a rebuild in place.
  4. Give each variant its own row of slot origins (a different x base), so switching variants never rebuilds anything
     and the original variant keeps its coordinates and tracking keys.
  5. Keep the gameplay geometry identical across variants and pin it with a JUnit test on the layout (lane, goals and
     spawns clear; nothing that can fall or flow). Then re-run the EXISTING gameplay e2e on every variant through an
     origin offset env (`MAP=<id> OX=<x>`, every coordinate wrapped as `X(x)`), instead of writing new suites.
  6. Check the log for lines like "Can't keep up", and render the in-game result yourself before reporting it.
  Worked example: MyMiniGames `pvp/{MapLayouts,MapBuilder,BridgeMap}`.
- **Legacy (plugin.yml) commands never see `execute in` context.** Paper's `BukkitCommandNode` passes only
  `CommandSourceStack.getSender()`, which is the bare console, RCON or player sender. The dimension and position are lost, so
  an overridden vanilla label like `/gamerule` silently acts on the default world. To support `execute in`, read the dimension
  from the raw line in a MONITOR listener for `ServerCommandEvent`, `RemoteServerCommandEvent` (it has its own HandlerList)
  and `PlayerCommandPreprocessEvent`, keyed by sender and current tick. Use the last `in <dim>` before `run`, and drop it
  after `at` or `positioned as`. MyEssentials implements this in `common/WorldArgs`. `execute as` from console stays in the source
  dimension, as vanilla does. The full fix is a Brigadier registration (`LifecycleEvents.COMMANDS`), whose
  `CommandSourceStack.getLocation()` has the dimension.
- **Overriding a vanilla label means owning its vanilla syntax.** Scripts and `execute ... run <label>` keep sending
  vanilla forms: selectors, `effect give/clear`, `item replace`, `tp ~ ~ ~ facing`, `xp query`. Without passthrough these
  fail with confusing errors ("Player @e[...] is not online"). MyEssentials `common/VanillaPassthrough` is the pattern: a pure
  `looksVanilla(label,args)` table, then `Bukkit.dispatchCommand(sameSender, "minecraft:<label> ...")`, wrapped in
  `execute in <dim> run` when the noted context differs. That can't recurse, because dispatchCommand fires no command
  events, and vanilla's own permission check applies. Upstream (EssentialsX) commands reach it through reflection.
- **Per-world state is lost on `mv regen`/new worlds:** gamerules a script or admin set by hand go back to vanilla defaults.
  Keep them in config and re-apply on `WorldLoadEvent` (next tick, after Multiverse finishes its own setup), as MyEssentials
  `worldadmin/GameRuleDefaults` does.
- **Every automatic payout skips bot accounts:** playtime wages, rank-up rewards, schedules, votes and sleep counts. Gate on
  an exact-node check of `myplugin.bot` (MyEssentials `common/ExplicitPerms`) behind a config toggle that defaults to true. An
  always-online bot otherwise collects every timed reward and rank-up, and a staff `*` must not count as a bot.
- **Reward or notice text a player must read goes in chat, not just the action bar:** AuraSkills repaints its idle action
  bar every 5 ticks, which wipes a one-off action bar message within a fraction of a second. Add a chat line, and optionally
  a sound (`execute as <p> at @s run playsound ... @s`).
- **Charge (XP, money, items) and commit irreversible state (inventory swaps on gamemode change) only at MONITOR,
  and only for what the server will really do.** A plugin that loads early runs FIRST among HIGHEST listeners, so a
  later HIGHEST listener can still cancel after your swap; validate at HIGHEST (cancel on failure), commit at MONITOR. Paper often re-checks the
  event's values AFTER all listeners and silently drops the action (26.3 `EnchantmentMenu.clickMenuButton` re-checks
  `getExpLevelCost() <= level` after `EnchantItemEvent`), so a HIGH/NORMAL listener that already took a cost leaves the
  player charged with nothing done. Before writing a listener that charges, decompile the NMS caller (Vineflower on
  `versions/<ver>/paper-<ver>.jar`, `net/minecraft/...Menu*`) and read every refusal path after the event fires. Pattern:
  modify the result at HIGH, keep a per-player "pending" entry, charge at MONITOR (and fold your extra into the event's
  own cost field when the server re-validates it). Bot tests must give the player EXACTLY the shown cost: a rich test
  bot hides this whole class of bug.
- **Plugin storage GUIs (vaults, backpacks) and inventory sorters:** since MyEssentials 0.1.113 chest sorting is the MyEssentials
  `chestsort` feature (chestsort-plus retired; LGPL source folded in, PDC keys pinned to `chestsort-plus:*`, built-in
  real-container guard `chestsort/InvGuard`, docs/CHESTSORT.md); MyCore's ChestSortGuard is inert. The rules below
  still hold for the MyEssentials sorter. Old note: chestsort-plus sorts the clicked inventory and then
  CANCELS the click, so a save-on-click listener with `ignoreCancelled=true` never saves the new order: mark dirty on
  every click (and after open, for auto-sort). On the live server, MyCore `ChestSortGuard` blocks the sorter on all
  plugin holders; real-item storage opts in with a public `boolean chestSortAllowed(HumanEntity)` on its holder (false
  for read-only viewers AND for a locked/withdraw-only view: the sorter's quick transfer (click outside the window)
  deposits, and the holder's own lock guard never sees that click). Prove it with a bot check on a locked container
  plus a control on an unlocked one (the control shows the test can see a deposit). Worked example: MyEcon
  `vault/VaultHolder`.
- Event listeners: `ignoreCancelled=true` on `EntityDamageByEntityEvent` misses real melee when a skill plugin re-applies
  damage. Use `EntityDamageEvent` + `DamageSource` (paper-26x-pitfalls.md).
- Don't trust a subagent's REA/decompile claim for a live config change: confirm the lines in the decompiled source yourself.
- Before a live swap, inspect queued deployments for every plugin, not just the plugin being shipped. An older wait-until-empty job can mistake RCON downtime for an empty server and trigger a second restart during verification. Coordinate or stop a queued job only before its swap begins; never kill it mid-stop/swap/start. Treat failed RCON as unknown, never zero players, and reverify the final JVM PID/version after any overlapping deployment.
- **Teleport-to-a-spot tools (claim visits, staff tp to a saved place) resolve the spot asynchronously:** `World#getChunkAtAsync`,
  then pick the spot and teleport in the callback after re-checking the viewer is online. A `getChunkAt` in a click
  handler loads or generates the chunk on the main thread. In worlds with a ceiling (`hasCeiling()`, the nether)
  `getHighestBlockYAt` returns the bedrock roof, so scan DOWN from below the roof for 2 blocks of air over solid,
  non-hazard ground, and refuse if there is none.
- **Messages captured from a command sender for a web API** carry the chat prefix and status glyph; strip them before
  returning (one helper, unit-tested), or the website shows `✦ Staff » ✖ ...`.
- After `systemctl start`, poll RCON until it answers; `latest.log` still holds the old run's `Done (` line.
- PacketEvents types (EntityDataTypes) need the running server; test those hooks live, not in JUnit.
- **Put JUnit-tested rules in a small class with no Bukkit statics** (validation, strict YAML read, backup-before-save,
  click timing): a class that touches `Material`/`Registry`/server state in its static init can't load in JUnit, so its
  pure helpers go untested. Keep the service class a thin caller (MyEcon `price/PriceFile`,
  `MenuListener.accepts(...)`).
- **Before adding a validation that refuses admin input (price ratios, caps), run it over the live data file.** Enforce
  only what every live entry already satisfies (or say which entries it would reject): a "buy >= 4x sell" rule looked
  like the house convention but one live price was deliberately 2x, so the shipped rule is only NaN/Inf/ceiling/sell>buy.
- **MyEssentials overrides `getConfig()` with an unused dummy** (the real file is `plugin.cfg()`). Any feature
  reading `plugin.getConfig()` silently ignores config.yml: the empowered-enchant `caps:` block was dead for weeks until
  0.1.112. Guard test `feature/NoDummyGetConfigTest` (source scan, so don't even write that call in a comment). When a
  config change "does nothing" after reload, check which config object the feature actually reads before anything else.
- The patch/write_file tools refuse to save MyEssentials `EssentialsCustom/src/main/resources/config.yml`: PyYAML rejects the
  existing flow list `[EMERALD:8]` (SnakeYAML/Bukkit loads it fine). Edit that file with a Python string replace instead.
- **Custom anvil flows (lifting "Too Expensive!", paying with money; MyEssentials `utilitycmds/AnvilPay*` is the working example):**
  build the anvil view with `MenuType.ANVIL` builder (`checkReachable(false)`), then lift the cap with `AnvilView#setMaximumRepairCost` AFTER
  `openInventory` (AuraSkills Anvil Master overwrites it from `InventoryOpenEvent` at MONITOR once the player unlocks it,
  so the bug only shows after a skill level-up). Vanilla clamps rename-only jobs to 39 only when cost >= max, so re-clamp
  yourself. Set the view's repair cost to 0 to hide the client's hard-coded "Too Expensive!" (40+). If you cancel the result
  click and deliver yourself: consume `getRepairItemCountCost()` units of the right item (0 = all of it), fire any API events
  the normal click fired, and grant AuraSkills anvil XP yourself (its AnvilLeveler needs `Result.ALLOW`; reflection via
  `AuraSkillsApi.getSourceManager().getSourcesOfType(AnvilXpSource)` + `AuraSkillsBukkit.getItemManager().passesFilter`).
  **Placed anvils (MyEssentials 0.1.56):** take them over in `InventoryOpenEvent` at MONITOR (`getInventory().getLocation()` +
  `Tag.ANVIL`), set the cap, and re-apply it next tick (AuraSkills also writes at MONITOR; last one wins). Reopen menus
  with the builder's `location(block)` + `checkReachable(true)` so walking away/breaking closes it like vanilla. Cancelling
  the result click also skips vanilla's anvil wear, so roll the 12% yourself (anvil -> chipped -> damaged -> air, keep
  `Directional` facing), and on Cancel check the block still exists before reopening. Bot proof: `parity/batches/bots/anvil-placed.js`.
  **Resync XP whenever you cancel the result click.** The vanilla client runs `AnvilMenu.onTake` on its own side and
  drops the levels before the server answers, so call `player.sendExperienceChange(p.getExp(), p.getLevel())` right after
  `setCancelled(true)`, and again after taking the levels yourself. Otherwise paying with money, Cancel or Esc leaves the bar
  `cost` levels too low until some other XP change fixes it. Show the change in the paid message ("XP 30 → 27 levels"), and
  read the level BEFORE AuraSkills anvil XP is granted, because XP Convert adds vanilla XP on top.
  Bot proof: `anvil-xp-display.js` reads the client `experience` packet.
  Scratch noise: "Expected authority at index 8: https://" on join comes from vts blanking URLs, not from the plugin.
- Bot asserts on items: RCON `data get entity X Inventory` truncates long NBT with `...`; query one path
  (`Inventory[{Slot:0b}].components."minecraft:enchantments"`) and count with `minecraft:clear X <id> 0`.
  `xp set X 0 points` keeps the levels; reset with `0 levels` too. AuraSkills XP Convert can add vanilla XP after any skill XP.
- Live placeholder checks: `papi parse <name> ...` with an OFFLINE player (or `--null`) tests the no-player path; EC-style
  `key_balance` then prints `%key_balance%` literally. Verify against an online player (`rcon.sh list` first) before
  calling a placeholder broken.

- **Renaming a live plugin (plugin.yml `name`) changes every `NamespacedKey(plugin, ...)` namespace and the data folder**:
  PDC-tagged items players already own (boxes, tokens, pets) stop being recognised. For a commercial/rebranded edition, build
  two editions from one codebase (Maven profiles filtering plugin.yml + an edition.properties) so the live server keeps its
  name; prove it on a copy of live data before deploying. Java package renames are data-safe only when no YAML stores `==:` class names.
  When the rename is wanted (a fork shipped under our brand), keep the data instead: pin every key to the old namespace
  as a string (`new NamespacedKey("oldname", key)` in place of `new NamespacedKey(plugin, key)`), declare
  `provides: [OldName]` so hooks and placeholders of other plugins still resolve, and move the old data folder to the
  new name in `onLoad`. Prove on a copy of live data: a player file byte-identical after the move, another plugin's
  hook line, one old placeholder still returning its value. Never leave both jars in `plugins/`: the same main class
  loads twice.

- **Changing how potion effects combine (stacking, caps):** `EntityPotionEffectEvent#getNewEffect` is immutable and
  vanilla merges same-level effects as "keep the longer", so you can't lengthen it in the event. Open a one-tick window
  per player at `PlayerItemConsumeEvent`/`PotionSplashEvent` LOWEST, record per type the FIRST event's `getOldEffect()`
  (the pre-potion state) and the longest `getNewEffect()` at that level, then set the sum next tick with
  `addPotionEffect(cur.withDuration(n))` behind a reentry flag. Count `PLUGIN` causes inside the window: AuraSkills
  (MyRPG) applies Alchemist/Sugar Rush bonus time with `addPotionEffect` at consume HIGH/HIGHEST, BEFORE vanilla's
  POTION_DRINK event. Never stack AREA_EFFECT_CLOUD (re-applies every few ticks) and keep harmful effects from other
  players' splashes out (griefing). Worked example: MyEssentials `potionstack/` (0.1.114); bots drink with
  `bot.activateItem()` + 2.6 s wait (works in creative), splash via `summon splash_potion ... Motion:[0,-0.5,0]`.

## Recovery-path review checks

- **Queued changes to a player (inventory restores, staff-mode recovery, delayed grants) apply exactly once via a PDC
  token.** Give each queued record a unique token; when applying, write the token into the player's PDC in the SAME tick
  as the change, call `player.saveData()`, then delete the record. On every retry (join, timer, restart), a matching PDC
  token means "already applied": delete the record only. The PDC is saved with the player's own data, so the change and
  its marker can't diverge, unlike a DB row deleted before or after the player file is written (replay = dupe, early
  delete = loss). Validate the whole payload before clearing anything.
- **A read error is "Unavailable", never "missing", "empty" or 0.** Code that maps a caught exception to null/empty
  drops queued work, shows wrong totals, lets an escalation ladder restart at step 1, or treats an unreadable exemption
  as "not exempt". Return a distinct error state and refuse or retry; for permission/protection lookups, fail closed.
  The same holds for an absent source plugin in staff views: carry a `missing` list beside the data and print
  "Unavailable" / "Total (Partial)" on every tile and card that reads it, so two screens never disagree (one saying
  "Unavailable", another "none").

- Treat third-party async completion as cached success until persistence is proved. ExcellentCrates 7 virtual `addKey`/`giveKeyAsync` can acknowledge only an in-memory balance, with no shutdown key flush; compare the actual DB before/after periodic save and a full clean restart. Without a supported durable receipt, reject virtual reward delivery before mutation and leave it pending rather than claim success. Test physical keys separately with full-inventory rejection, retry after a later step fails, and exact quantity after restart; never silently switch key type.

- Test command receipts from inside a real command on Paper, not only an idle scheduler callback. Paper 26.3 can enqueue nested Bukkit/Brigadier dispatch until the outer command returns, so a synchronous ThreadLocal receipt closes before the business handler executes. For receipt-aware commands owned by the same core plugin, resolve the registered PluginCommand, verify its owner, and invoke its synchronous execute path with permission checks intact; do not infer delivery from dispatch acceptance.
  The same mechanism breaks "count before/after `dispatchCommand`" delivery checks in shops: typed in chat, the give runs after the shop's check, the shop sees 0 delivered and refunds, and the item still lands (free items; a GUI click path is unaffected, so the bug hides). Deliver through the provider's synchronous API when present; otherwise count the real items (by PDC) a couple of ticks later and settle refund/treasury then. Test the chat-typed path, not only the menu.

- For reward receipts, a false permission/online guard is retryable rejection, never successful delivery. Exercise the real claim feature plus runner, reload its journal, and prove prior successful steps are not replayed while the blocked step remains unclaimed.
- Classify reflective adapter exceptions by whether the mutation boundary was attempted; constructor/lookup InvocationTargetException before mutation is rejection, while delivery/receipt exceptions after attempting mutation remain uncertain. Test both through actual reflection with explicitly test-only API fixtures; do not confuse fixture success with installed-JAR compatibility.
- In receipt-mode slot item delivery, reject oversized quantities and occupied slots before mutation. Test exact empty-slot success and retain nonreceipt compatibility separately; atomic journal replacement alone does not establish power-loss durability or cross-plugin exactly-once delivery.

- Pin every statement in a bulk database transaction to the connection that began it. Public helpers that reacquire a reconnecting store can silently commit a later claim on a replacement autocommit connection while the outer transaction fails; test a connection loss/replacement, not only statement errors.
- Persist whether a queued transfer actually uses a financial/insurance reservation. A free staff transfer must release an obsolete reservation before staging and fail closed if release cannot persist; a matching transfer key alone does not authorize consuming coverage.
- After closing a live inventory, reload its nullable current state in every destructive path, including expiry-drop. Never fall back to the pre-close snapshot if synchronization removed an empty record: that can resurrect already-taken items.

- **Changing a player's own motion (elytra, launch pads, dashes): add velocity, don't set it.** `setVelocity` REPLACES
  the client's motion with a value measured a ping ago and fights steering. Send a `ClientboundExplodePacket` with only
  `playerKnockback` (client `addDeltaMovement`; Grim's ExplosionHandler sums several per tick): `playSound=false`,
  `Holder.direct(SoundEvents.EMPTY)`, empty `WeightedList.of()`, 0 blocks, centre 256 below the player so the particle
  culls. Reflection recipe + setVelocity fallback: MyEssentials `elytra/KnockbackPush`. Measure the client's real motion from
  `PlayerMoveEvent` (`to - from` = one client tick; server `getVelocity()` of a player is stale). Keep every feedback
  term tiny (a vanilla-style 0.5 pull with 2-3 ticks of ping oscillates) and count pushes sent within the last round
  trip (`getPing()/50 + 1` ticks) before applying a ceiling. Prove it with a unit test that runs the vanilla physics
  (`LivingEntity.updateFallFlyingMovement`) with delayed pushes: MyEssentials `ElytraMomentumTest`. Live example:
  `features.elytra.momentum` (MyEssentials 0.1.88; off switch `enabled: false` + `/myess reload`). Don't cancel elytra
  air drag: vanilla's pitch-up lift turns horizontal speed into 3.2x as much climb, so with no drag climbs barely end
  ("infinite flying"). Any drag payback on climbs is net energy gain (it feeds the 3.2x lift); quantify a setting by a
  pattern search over dive/climb loops (height after 5 min: vanilla ~0, `drag-cancel` 1 ~+10k, budgeted
  `climb-assist` 0.75/2 s/0.15 = +491) plus single pull-up height vs vanilla, prototyped in Python (port of
  `vanillaStep`) and pinned in `ElytraClimbAssistTest`.
  **The owner tunes by feel, in quick rounds after each flight.** Apply every round live (one YAML-compared edit +
  backup + `/myess reload` + DEV-CHANGELOG line), reply short with before -> after numbers from the Python glide model,
  and offer the next step. Map their words to the lever:
  - "too fast" / top speed -> `max-speed-kmh` (tried 432 -> 360 -> 288 -> 216).
  - "come up speed" / climbs too fast or high -> the glide's `drag-cancel` (1.0 -> 0.5 roughly halves pull-up height;
    the ceiling barely changes rise rate because lift turns speed into climb).
  - "the little boost when aiming up" -> `climb-assist.push` (kick along the view; 0.01-0.02 is noticeable) and
    `climb-assist.drag-cancel` (above the glide's value, first `seconds` of a climb only).
  - "a little bit less/more" -> move about halfway back toward the previous value, not a full step.
  Numbers for each round: `scripts/elytra_glide_sim.py [start_kmh] [max_kmh]` (pull-up height + peak rise rate).
  Owner-signed-off values (they called them perfect; don't retune without them): `drag-cancel: 0.5`, `max-speed-kmh: 216`,
  rockets 0.15/0.03 stacking, `climb-assist` drag-cancel 0.55 / push 0.005 / 2 s / recharge 0.15, vanilla crash damage.
  Once they sign off, copy the live values into the plugin's bundled default config and commit, so a regenerated config or
  fresh install keeps the tune. A climb-assist drag-cancel at or below the glide's own value does nothing (the code
  takes the max). When they ask for "like before", restore the old
  values live first and state the infinite-flying exposure with its one-line undo; offer engineered limits (e.g. a hard
  max climb speed, which needs code + restart) as options, don't ship them instead.
- **Physics bots can't test movement on 26.3:** a mineflayer 26.1 bot with physics on moves client-side, but through
  ViaBackwards the server never takes its moves (`data get entity <bot> Pos` stays put; chunks stop loading and the bot
  freezes). mineflayer 4.39 `elytraFly()` also sends the pre-26 action id 8 and gets kicked: write
  `entity_action {actionId:'start_fall_flying'}` yourself. A physics-off bot CAN glide and be moved by hand-written
  packets (testing.md "Moving a physics-off bot by hand"), which is enough to show other viewers a gliding or sliding
  player. Keep the physics itself in unit tests, and a real-client flight by the owner for feel and Grim.
- **Server code that mirrors what clients DRAW (display rigs riding a player, anything matched to the body) must pick
  its inputs per viewer.** The wearer's client draws its own body from its own simulation (its flags and real movement,
  a ping ahead of the server); every other client draws it from what the server sent (pose metadata, motion packets =
  the server's `getDeltaMovement`, which for a player is simulated from the look and can be near 0 while the player
  moves). One value fed to both tracks is wrong for one of them. Read the decompiled renderer for the branch order,
  then confirm what others receive with a sniffer bot on raw `entity_velocity` / `entity_metadata` packets.
- **A server tick sees 0, 1 or 2 of a client's move packets** (tick phase, a bunched connection). Never read "no move
  this tick" as "stopped" in anything derived from position deltas (speed, direction, bank): hold the last movement
  for a few move-less ticks, behind a pure helper with a unit test. A real stop still shows after the hold runs out.
- **Any command that takes free text from players needs a Paper dialog path.** Chat input stops at 256 chars, so
  `/cmd <text>` alone can't carry a long report. Use a multiline `DialogInput.text(...).maxLength(n).multiline(...)` (paste
  works), make `/cmd <text>` open that form prefilled instead of posting blind, keep text on a validation re-open, and
  offer Save draft (a dialog closed with Esc returns no inputs, so only a button can keep them). Keep a chat fallback when
  `showDialog` throws. Bot tests answer dialogs per `references/testing.md` "Paper Dialog".
- **"Show X through walls" (x-ray, ore finders, highlight hidden blocks) needs glowing display entities, not particles.**
  Particles are depth-tested: blocks hide them, so a particle marker only shows what the player can already see.
  Per highlighted block spawn a `BlockDisplay` (copy of the block, scale ~0.98 with a 0.01 inset so it never z-fights
  the real block), `setGlowing(true)` + `setGlowColorOverride(colour)`, `setPersistent(false)`,
  `setVisibleByDefault(false)` + `player.showEntity(plugin, d)` for viewer-only, a scoreboard tag for counting. The glow
  outline is drawn over the world, so it shows through rock. Remove each on block change (BlockBreakEvent + a type check
  on the timer), quit, world change, expiry and module disable. Prove it with RCON `execute if entity @e[tag=..]` count
  (reply says `Count:` with a capital C), viewer vs bystander `entitySpawn` names in mineflayer, and a real-client shot.
  Worked example: MyRPG `spell/effect/OreSense` (0.2.6); same pattern MyHomes `EditMode.glow`.
- **Counting a player's drops over RCON: never parse `data get entity <p> Inventory`.** Chat-rendered NBT is cut off
  with `...` after the first long item (an enchanted tool hides everything after it). Use `minecraft:clear <p> <item> 0`
  ("Found N matching item(s)", removes nothing; plain `clear` may be an Essentials override), and read one effect with
  `data get entity <p> active_effects[{id:"minecraft:haste"}].amplifier` (prints `9b`). Before counting, tp the player onto
  the drop spot: items 2 blocks away are only sometimes picked up.
- **AuraSkills Speed Mine (MyRPG fork) only adds Haste `haste_level` (amplifier 9); drops go through vanilla.**
  Real-client probe on scratch 2026-12-01: Fortune III + Lucky Miner drops were identical with and without it, with or
  without Grim (`grim.nomodifypacket.fastbreak` on). Test it with `sk manaability resetcooldown <p> speed_mine true`
  (also fills mana), right-click the pickaxe, break once (that break activates it), then mine inside the duration.
  Haste at low ability level lasts only ~4-10 s, so break several ores in one burst and check the amplifier is still
  `9b` at the end; one probe per few seconds silently runs without it. Make luck deterministic with
  `sk trait add <p> mining_luck <name> 200` (+2 guaranteed drops each), and remove it with `sk trait remove <p> <name>`.
- **"Drops feel wrong" on live: measure them from CoreProtect before changing code.** Copy `plugins/CoreProtect/database.db`
  (+ `-wal`) to scratch. Use `co_block` action 0 for ores broken, and `co_item` action 3 for pickups per material in the
  same window. Speed bursts show up as seconds with 8+ breaks. Compare the per-ore yield with Fortune's expected value
  (level L: multiplier uniform over {1,1,2..L+1}, IV = 2.67) plus the luck trait / 100.
- **A temporary debug log in release-bound code gets one unique tag** (a `// XDBG-TEMP` comment on the line), and the
  step that builds the release asserts the tag is gone from the source. Then compare the sha256 of the dist jar with
  the jar on the scratch server, so the pictures and the shipped build are the same bytes.

## Full debugging round on a plugin (review, then fix lanes)
1. Run 2-3 read-only review children over different concerns (lifecycle/persistence, money/trade/commands, AI/GUI/perf),
   plus the live log and DB for evidence: real counts, players and log spam make the findings concrete. Give each child
   its file list AND the matching sections of `references/review-checklist.md` (bug classes with mechanisms); a bare
   "find bugs" brief returns style nits. Before dispatching, check which hooked plugins have a jar installed (a leftover
   data folder alone = inert hook, its findings are latent) and record a baseline test count. For a read-only review,
   build/test a copy of the repo in the scratch dir so the checked-out `target/` and worktree stay untouched. Tell each
   child which features are gated off live (e.g. a config mode that closes some games) and to rank findings by live
   reachability. Findings that are design choices (anti-farm caps, pay rules) go to the owner as a question, not a fix.
2. Spot-check every HIGH finding in the code yourself before you build on it.
   Before planning fixes, check leftover fix branches/worktrees from earlier rounds (`git merge-base --is-ancestor <b>
   main`, `git diff main...<b> -- src/main`): their fix may already be on main under another commit, or be the only copy.
3. Land schema changes on master first (migration + round-trip test), plus a small **contract commit**: every new
   persisted field, store helper and hook that more than one lane needs (e.g. `pendingDelivery`, `saveNow()`, a task
   `onFailed`), add-only, built green and pushed, then cut one worktree per lane from it. List the contract with exact
   semantics in the shared brief and forbid renaming it. Then split the fixes into lanes **by file
   ownership** (one shared brief file with setup/rules/final-JSON shape + one findings file per lane, each finding with
   severity, file:line and the intended fix, labelled a LEAD the worker re-reads before fixing). Give plugin.yml and the
   staff deny script to ONE permissions lane; the others report nodes via `needs_from_other_lanes`. Parallel lanes next
   to the live server run unit tests only (no scratch servers, no bots: the integrator runs those once after merging)
   and serialise every build through one lock with small limits: `flock <lanes>/gradle.lock ./gradlew --no-daemon
   --max-workers=2 -Dorg.gradle.jvmargs=-Xmx1g ...` (Maven: `flock ... mvn -T1`), iterate with `--tests`, and check
   `free -g` available >= 3 before each build, waiting when lower. Parallel JVMs (servers or daemons) are what runs the
   box out of RAM and takes the live server down. Give each lane a priority order (dupes and data loss first), a time
   box with a wrap-up point, and "commit + push after EACH finding, id first in the message", so a cut-off lane still
   leaves its finished fixes. One lane owns the config schema class; others add their keys via `needs_from_other_lanes`
   and read them with a plain default plus a `TODO(integrator)` marker. Route each finding to the lane that owns the file
   its fix touches. A seam between lanes becomes a
   contract with exact signatures AND semantics. Use `subagent-driven-development` references/parallel-feature-waves.md.
4. Fix ops scripts that the release depends on (e.g. a world-reset script calling the new evacuate command) in the same
   round. An unknown command is harmless until the new jar is live.
5. Integrate: merge lanes one at a time with `--no-ff`. Conflicts land where every lane appended its own `# --- lane X ---`
   block at the END of messages.yml/config.yml; keep both blocks and `yaml.safe_load` every resource file. Then grep
   `TODO.*(lane|integrator)` for temporary stubs and work through every report's `needs_from_other_lanes` list (perm
   checks in another lane's file, softdepend, command wiring) in one integration commit. Tests that assert the schema
   number use the constant, not a literal.
6. Before merging, read every fix that CLEARS or DELETES items/data and ask whose items it removes. Lanes add
   "defence in depth" clears that also destroy legit player items (MyCore 0.2.1: emptying a creative-broken tracked
   chest would have deleted what survival players stored in it; the place-time clear already closed the dupe).
   Bot-test the top dupe fix on scratch with a non-op bot (op holds every bypass node and fakes failures).
7. Prove the migration on real data: boot the scratch server on a `sqlite3 "file:<live db>?mode=ro" ".backup <scratch db>"`
   copy and check the enable line's count, the schema meta and the new columns before running the bot suites. Back up
   the scratch DB first and restore it afterwards.

## Pet / mob AI design rules
- Put the decisions (style, target pick, leash, give-up, catch-up) in a pure `*Rules` class and unit-test it; keep the
  Bukkit service a thin scan loop (one main-thread task every ~10 ticks) that feeds it facts.
- React to hits with `getDamage()`, never `getFinalDamage() > 0`: a hit fully soaked by armour/Resistance is still an attack.
- **Cap every distance-based pet teleport (catch-up, anti-stuck) with a max distance** (~40). Without it, pets get dragged
  across the map when the owner uses /home or /tpa while the old chunk is still ticking. Leave far cases to the plugin's
  follow-on-teleport rules.
- **Drop targets the pet can't path to** (no `canReachFinalPoint` for ~4 s) and ignore that mob for a while, cancelling
  `EntityTargetEvent` for it too. Otherwise vanilla goals lock the pet onto a mob across water/up a cliff forever and it
  stops following and hunting.
- Raising a leash/range past the mob's `FOLLOW_RANGE` does nothing (vanilla drops targets beyond it): add a keyed
  `AttributeModifier` to FOLLOW_RANGE to match.
- A hunter commits to its target and doesn't switch to a better one that appears later; that's intended (no ping-ponging).
- A pet carrying a fetched item must never drop it while the owner is online: turn back, or hand it straight to the
  inventory on any abort. The user notices lost items immediately.
- **Count a pathfinding failure as an ignore.** Put a candidate that fails `findPath` into the pet's ignore map. Walk the
  sorted candidates with a path budget per scan, not a fixed "first 3" cut. Otherwise the pet re-paths every scan to an
  unreachable mob forever (a log full of "can't reach X, skipping"). Short-range "close enough = reachable" shortcuts
  need line of sight and a small |dy| too, or pets stall at glass, fences and bars beside farm mobs.
- **XP orbs merge:** value = `getExperience() * max(1, getCount())`. Using `getExperience()` alone loses most of the XP.
- **Pet XP and bonus-drop rules must exclude farms:** spawner mobs (`fromMobSpawner()` plus the SPAWNER/SPAWNER_EGG spawn
  reasons; keep TRIAL_SPAWNER), BREEDING, small slimes, AFK or offline owners, and repeat player kills (per-victim
  cooldown). Never double drops of `InventoryHolder` mobs: a piglin's picked-up gold is in its drops.
- **Hunters skip other players' stock:** custom-named mobs, persistent mobs (`getRemoveWhenFarAway()==false`) and mobs in
  claims the owner isn't trusted in. Pack defence skips guild mates and cancelled hits.
- **Tools that move SOMEONE ELSE'S pet (staff send-home, land owners clearing their claim, auto-send):** resolve the
  destination through one pure fallback chain (pet home -> owner's homes -> bed -> to the owner, offline = the plugin's
  rescue/hand-over-on-join path), and skip any candidate inside the claim being cleared or inside a third party's claim
  where the owner has no trust, or the pet just moves from one stranger's base to another. Land owners may move only
  pets of players untrusted in their claim, never while either side is combat tagged. Every move writes an audit row
  and tells the pet's owner who moved it and why (offline = notice on join): a pet that silently vanishes reads as
  theft or a bug. Background auto-moves scan LOADED entities only; never load chunks from a timer.

## Virtual item storage (vaults, backpacks, stash menus) checks
Apply to any plugin-backed container that is not a real block. Each rule closes a dupe or loss route:
- **One live `Inventory` per container, shared by every viewer** (owner + staff editor), kept in a registry by id and
  dropped only when the last viewer closes. Two copies of one vault let two viewers each take the same stack.
- **Persist at the end of the tick after any change** (debounced, `ItemStack.serializeItemsAsBytes`), plus on close,
  quit, kick, world change and `onDisable` (close the view for all viewers first, then save). A failed save keeps the
  instance dirty and retries; it never discards the in-memory copy.
- **Refuse opening in creative/spectator and outside the survival worlds** (reuse the trade world list): creative items
  stored in a vault come out in survival. Also refuse arena/limbo worlds.
- **Read-only or locked containers must block EVERY insert path**: cursor click into the top, shift-click from the
  bottom, number-key hotbar swap, offhand swap (F), drag over top slots. Taking out stays allowed.
- **Resize (row upgrades) only after closing the view for all viewers and saving**; sizes only grow, so no item is cut.
- Bulk moves (quick stash, sort) happen on the live instance and save in the same tick; on a save failure, put the
  items back where they came from.

## Pet / stored-entity durability review checks
Run these whenever a plugin keeps entities in snapshots (stables, rescue, death/revive) next to the world copy. Each rule
keeps one copy authoritative across crashes, cancelled spawns and chunk reloads:
- **Taking a pet out of storage:** keep the snapshot in the DB (`out_snapshot` + `out_at`) until the spawned entity is on
  disk. That is the next `WorldSaveEvent` after the take, or an `EntitiesUnloadEvent` containing its UUID. On startup,
  locate each pending row and respawn from the snapshot if the entity is missing. Nulling the snapshot at take time
  loses the pet if the server crashes before the chunk saves.
- **Putting a pet into storage, and death:** a crash before the chunk saves brings the old entity back on reload.
  `EntitiesLoadEvent` and the enable-time sweep must remove any entity whose UUID is a stored or fallen pet's.
  Respawning from the snapshot also needs the original UUID: remove the stale copy first, never spawn a new-UUID copy and
  rebind (that's a dupe).
- **Release:** persist the released entity UUIDs (capped list). Untame those entities when their chunk loads; don't adopt
  them. Forgetting the pet's DB record alone lets the next chunk load adopt the still-tamed entity as a fresh pet.
- **Plugin spawns can be cancelled** (WorldGuard `mob-spawning deny` blocks plugin spawns). After `spawnEntity` or
  `deserializeEntity`, require non-null + `isValid()` + `!isDead()` before you charge or clear state. Otherwise refund
  (checked) and say so.
- **World resets and regens delete every pet left inside.** The reset script must call the plugin's evacuate command
  first. Evacuation teleports pets to online owners and serializes the rest into a rescue blob for delivery on the next
  join. As a safety net, store each reset world's UID in meta; a changed UID on load marks the pets still recorded there
  as lost (free revive), so none are silently gone.
- **`EntityDeathEvent` can be cancelled** (totems, other plugins): `ignoreCancelled=true` for both the death record and
  kill credit. Remove the saddle from a pet horse's drops when revive restores it, or each death dupes a saddle.
- **Every async `locate()`/chunk-load callback re-checks state** (still indexed, not dead, not stored, same owner).
  The pet can change hands or die while the chunk loads.
- **A queued DB write that times out must not still commit later.** The plugin refunds the player and reports failure
  while the row lands anyway. Give `sync()` a contract: an exception always means "didn't happen". Don't rely on
  `FutureTask.cancel(false)` for this: it returns true while the task is RUNNING (the state stays NEW until it
  completes), so the write can still commit. Wrap the work with your own queued/started/cancelled flag (CAS): on
  timeout, cancel only if not started and throw "not run"; if it started, wait for its real result (MyPets `DbSync`).
- **Trade/offer chat buttons carry the offer id** (`/x accept <id>`), and a bare accept opens the offer GUI instead of
  settling. Otherwise a seller can swap the offer between your reading it and clicking Accept. A missing price is a
  usage error; only an explicit `free`/`0` is a gift.
- **Off-hand items count:** interaction guards (name tags, armour) must check the item in `e.getHand()`, not only the
  main hand. A non-owner's off-hand name tag renames the pet otherwise.
- **Duplicate pet names per owner:** name lookups return "ambiguous" and list `#number` choices; never silently pick the
  first match. New pets get a name no other living pet of that owner has.
