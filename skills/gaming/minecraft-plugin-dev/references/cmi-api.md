# CMI / CMILib developer reference (9.8.10.5 → 9.8.11.0, CMILib 1.6.0.1 → 1.6.1.0)

CMI is PREMIUM. This file is our own notes; never commit or publish decompiled CMI source.
Evidence tags: **[O]** observed in jar/decompile/live config, **[I]** inferred.
Work dir: `~/.hermes/cache/scratch/cmi-rea/` (unzipped `old/ new/ oldlib/ newlib/`, Vineflower `src-old/ src-new/ src-newlib/`).
Method: REA `open_binary` + `inspect_artifact` on CMI-9.8.11.0.jar (zip, sha256 e9d8174e…6e09, ~1774 entries,
inline result 2 MB spilled to `~/.hermes/cache/spillover/`). `compare_artifacts` needs both full Evidence blobs
inline (~2 MB each), so we skipped it. The diff was done with a sha1 per-entry inventory in Python, then Vineflower 1.12.0.

## 1. Version diff

### plugin.yml [O]
- CMI: only `version:` changed (9.8.10.5 → 9.8.11.0). Still `api-version: 1.13`, `folia-supported: true`,
  `depend: [CMILib]`, single declared command `cmi`, no softdepend/loadbefore. Permission block identical.
- CMILib: only `version:` changed (1.6.0.1 → 1.6.1.0). `softdepend: [PlaceholderAPI, MVdWPlaceholderAPI]`, command `cmil`.
- So load order is unchanged. Our MyAuth `loadbefore: [CMI]` and CMIEInjector still work the same way [I].

### CMI classes (1771 → 1774 entries; +4, −1, 45 changed incl. inner) [O]
- Added: `Modules/Display/CMIFloatingItemDisplay`, `Modules/Holograms/Java9Timeout`,
  `CMIHologramProcessorDisplay$2/$3`. Removed: `Modules/Holograms/CMIHologramUpdator$Request`.
- `CMIDisplayType` enum: new `FloatingItem` after `Interaction` (new hologram/display line type).
- `HologramManager`: `CMIHologramUpdator.start()` now always runs (before, it only started if holograms existed). Range tracking moved to `addToUpdateRange/addToVisibilityRange`.
- `commands/list/kill`: target is now resolved as a `CMIUser` (`getUser`), and it no-ops if that user is offline. Still fires
  `EntityDamageEvent` (32767 dmg). The `cmi.command.kill.byforce` override is still there.
- `commands/list/inv`: blocked on Canvas servers (`Version.isCanvas()`). Paper is not affected.
- `commands/list/viewdistance`: tab format changed to `update [playername]` / `[ViewRange],reset [worlds],[playername] view,simulation`.
- `Modules/PlayTime/CMIPlayTime.getForSave()` now returns a copy (`new HashSet<>`). This is a concurrency fix for playtime saving.
- `Containers/CMIUser`: player ref is nulled on test servers only.
- `AllListeners/TeleportWithListener`: removed a stray `CMIDebug.d("?")` (console spam fix).
- `CMI.s3`/`VersionChecker.s3`: rotated license/update tokens (per-download).
- ⚠ **REGRESSION `commands/list/titlemsg` (lines ~92-96 of the decompile)** [O]: when a single target player is given, the real
  `CMITitleMessage.send(...)` was replaced with leftover debug code: `CMIDebug.d("do")` plus two
  `RawMessage().addText("tttt\n111")` / `("\n2222").showTitle(...)` calls. So `/cmi titlemsg <player> ...`
  shows "tttt/111/2222" instead of your text and prints a debug line to the console. The `all`-players path still works.
  Anything that calls `cmi titlemsg <player>` (CMI EventCommands, PlaytimeRewards, Schedules, CustomAlias, our plugins
  via dispatchCommand) will break [I]. Workaround: use vanilla `minecraft:title`, or `/cmi titlemsg all`.
  Check `grep -rn titlemsg ~/mc/server/plugins/CMI` before upgrading.
- Unchanged: `Config.java` key set (same `cfg.get*` paths) and `Locale/*` — **no new config.yml or locale keys** [O].
  Bundled resources (`CustomText/ Dialogs/ Kits/ Saves/ Settings/`) have identical hashes. The only changed non-class file is plugin.yml.

### CMILib (368 → 372; +4, 0 removed, 25 changed) [O]
- New `RawMessages/RawMessageBackend`, `PaperRawMessage`, `LegacyRawMessage`, `RawMessageParser`. RawMessage now has a
  Paper/Adventure backend.
- New config key in `CMILibConfig` (~line 181): `LegacyRawMessage` (default false). It is written only on Paper ≥1.16 and is
  described as "Recommended to keep it disabled if you are running Paper 1.16+". It goes into `plugins/CMILib/config.yml`.
- Changed: ActionBar, TitleMessages, Chat editor, CMIItemSerializer, CMITrimPattern, CMISkin, Reflections, ShadowCommand,
  Scoreboards, Time, version checker.

### Risk for our stack
- Paper 26.3: CMI keeps working through CMILib `Version`/`Reflections`. The new Paper RawMessage backend is the
  biggest behavior change. Watch chat/hover/clickable output, titles and actionbars [I].
- CMIEInjector 1.0.2.4 (Vault economy bridge), VaultUnlocked, LuckPerms: no change in `EconomyManager`/`Permissions`
  classes (not in the changed list) [O], so the hooks should behave the same [I].
- MyAuth (`loadbefore: [CMI]`): unaffected, since plugin.yml load metadata is identical [O].
- Bypass permission enum: the 140 matched strings are identical between versions [O].

## 2. Developer API (`com.Zrips.CMI`)
- Entry point: `CMI.getInstance()` (static, `CMI.java` ~l.275) [O]. Managers (all `public` getters on `CMI`) [O]:
  `getPlayerManager()` (→ `PlayerManager`, `getUser(Player|UUID|String)` → `Containers.CMIUser`),
  `getEconomyManager()`, `getHologramManager()`, `getWarpManager()`, `getKitsManager()`, `getPortalManager()`,
  `getHomeManager()`, `getAfkManager()`, `getVanishManager()`, `getNickNameManager()`, `getPlayTimeRewardManager()`,
  `getTeleportManager()`, `getJailManager()`, `getWarningManager()`, `getPermissionsManager()`, `getCooldownManager()`,
  `getWorthManager()`, `getAliasManager()`, `getTabListManager()`, `getSkinManager()`, `getChatFormatManager()`,
  `getSignManager()`, `getRegionManager()` (WorldManager), `getCTextManager()`, `getEventActionManager()`, `getDialogManager()`.
- `CMIUser` (common): `getPlayer()`, `isOnline()`, `getNickName()`, `getDisplayName()`, `isAfk()`, `getBalance()`,
  `deposit/withdraw` [I: names are the usual ones; verify in `src-new/com/Zrips/CMI/Containers/CMIUser.java`].
  Prefer Vault (through CMIEInjector) for money rather than CMIUser balance calls.
- Events (`com.Zrips.CMI.events`, 58 files) [O]: CMIAfkEnter/Kick/LeaveEvent, CMIAnvilItemRename/RepairEvent,
  CMIArmorChangeEvent, CMIAsyncConsoleMessageEvent, CMIAsyncPlayerTeleportEvent, CMIBackpackOpenEvent,
  CMIChequeCreation/UsageEvent, CMIChunkChangeEvent, CMIConfigReloadEvent, CMIEventCommandEvent, CMIIpBan/IpUnBanEvent,
  CMIPlayerBan/UnBan/Kick/Jail/Unjail/Warn/Warp/Sit/Vanish/UnVanishEvent, CMIPlayerChatFilter(Caps)Event,
  CMIPlayerFakeEntityInteractEvent, CMIPlayerItemsSellEvent, CMIPlayerNickNameChangeEvent,
  CMIPlayerOpenArmorStandEditorEvent, CMIPlayerTeleportRequestEvent, CMIPortalCreate/UseEvent,
  CMIPvE/PvPStart/EndEventAsync (async!), CMISelection(Visualization)Event, CMIStaffMessageEvent,
  CMIUserBalanceChangeEvent, CMIUserHomeCreate/RemoveEvent, CMIUserKitAcquireEvent, CMIWarpCreate/RemoveEvent.
  Bases: CMIEvent, CMICancellableEvent, CMIPlayerEvent, CMIUserEvent (+Cancellable variants). No events added/removed in 9.8.11.0 [O].
- Safe hook pattern [I]: `softdepend: [CMI]` (never hard depend), and compile against the jar as `compileOnly` from a local
  path (not redistributed). Check `Bukkit.getPluginManager().isPluginEnabled("CMI")` in `onEnable`, then resolve
  `CMI.getInstance()` on the first tick (`Bukkit.getScheduler().runTask`). CMI finishes loading data async after its enable.
  Wrap every call in `try { } catch (NoClassDefFoundError | NoSuchMethodError e)`, because the API shifts between builds.
  Register CMI event listeners in a separate class that is only loaded when CMI is present. Don't touch CMIUser off the main thread.
  Re-fetch managers after `CMIConfigReloadEvent`. MyAuth uses `loadbefore: [CMI]`, so it must not call CMI
  in its `onEnable`.

## 3. Commands overriding vanilla
CMI declares only `/cmi` in plugin.yml. Short commands come from **aliases** in `plugins/CMI/Settings/Alias.yml`
(322 enabled on our server) and `CustomAlias/CustomAlias.yml`. CMI registers them into the command map, so they shadow the
vanilla command of the same name. 307 command classes exist in `commands/list` [O].
Vanilla names with an alias **enabled on our server** [O]:
`ban banlist clear effect enchant gamerule give item kick kill list me msg recipe ride schedule tp time weather`
Plus Paper/Bukkit or vanilla-adjacent ones: `tps`, `gm` (also `day night sun fly god heal r reply spawn tpa`).
Command classes that exist but whose alias is off here: `reload`, `version` (keep them off).
Fallback: use the namespaced vanilla form `minecraft:<cmd>` (e.g. `minecraft:tp`, `minecraft:give`, `minecraft:kill`,
`minecraft:clear`, `minecraft:gamerule`, `minecraft:item`, `minecraft:effect`, `minecraft:enchant`, `minecraft:time`,
`minecraft:weather`, `minecraft:msg`, `minecraft:me`, `minecraft:kick`, `minecraft:ban`, `minecraft:list`,
`minecraft:recipe`, `minecraft:ride`, `minecraft:schedule`, `minecraft:title`). For Paper's own commands use `bukkit:`/`paper:`
(e.g. `bukkit:tps`, `paper:…`). In our plugins, call `Bukkit.dispatchCommand(console, "minecraft:…")` for vanilla semantics.
`/cmi <cmd>` always reaches CMI even if an alias is disabled.

## 4. Permission model
- Command nodes: `cmi.command.<classname>` (class = file in `commands/list`, e.g. `cmi.command.tp`), sub-nodes
  `cmi.command.<class>.<sub>` (e.g. `cmi.command.kill.byforce`) [O enum names; dot form I from the enum→node convention].
- Enum `Modules/Permissions/PermissionsManager$CMIPerm`: constant names map `_` → `.` under `cmi.` [I].
  `$1` = variable segment (group/command name).
- All nodes matching bypass|free|keep|unlimited|exempt|ignore (identical in 9.8.10.5 and 9.8.11.0) [O], as `cmi.` + dotted:
  anvil_bypassitalic, anvil_itemrename_bypass, chat_rangebypass, chatfilter_bypass_$1, chatfilter_capbypass, chatfilter_spambypass,
  command_afk_kickbypass, command_armorstand_movebypass, command_back_worldbypass, command_ban_bypass, command_banip_bypass,
  command_chat_joinbypass, command_chat_seebypass, command_clearchat_bypass, command_commandspy_bypass, command_cuff_bypass,
  command_donate_bypass, command_ender_preventmodify_bypass, command_enchant_bypassinvalid, command_enchant_bypasslimit,
  command_giftpet_bypass, command_home_bypassprivate, command_ignore_bypass, command_inv_preventmodify_bypass, command_jail_bypass,
  command_jail_bypasscmd, command_kick_bypass, command_maintenance_bypass, command_msg_togglebypass, command_mute_bypass,
  command_mutechat_bypass, command_nick_bypass_length, command_nick_bypassblacklist, command_nick_bypassinuse,
  command_nick_bypassrealname, command_patrol_bypass, command_releasepet_bypass, command_removewarp_bypass, command_repair_bypass,
  command_repair_repairshare_bypass, command_sendall_bypass, command_sethome_bypass, command_sethome_bypasslimit,
  command_sethome_unlimited, command_setwarp_unlimited, command_silence_bypass, command_sudo_bypass, command_tempban_bypass,
  command_tempban_max_unlimited, command_tpa_warmupbypass, command_tpahere_warmupbypass, command_tptoggle_bypass,
  command_warn_bypass, commandfilter_bypass, cooldownbypass_$1, costbypass_$1, elytra_freeflight, fullserver_bypass,
  hunger_keepafterdeath, inventoryhat_bypass, keepexp, keepinventory, kit_bypass_exp, kit_bypass_money, kit_bypass_onetimeuse,
  kit_bypass_time, kit_bypass_usetime, netherportalbypass, openshulker_free, pve_godBypass, pvp_MFlyBypass, pvp_PFlyBypass,
  pvp_cmdBypass, pvp_godBypass, randomteleport_cooldownbypass, safeteleport_bypass_$1, signs_shifteditbypass, sleepignore,
  spawners_charge_bypass, spawners_proximity_bypass, spawnonjoin_bypass, teleport_bypassblacklist, warmupbypass_$1,
  worldlimit_elytra_bypass, worldlimit_fly_bypass, worldlimit_gamemode_bypass, worldlimit_god_bypass.
- Staff wildcard: grant `cmi.*`, then deny the above (especially keepinventory, keepexp, fullserver_bypass, command_*_bypass on
  ban/kick/mute/jail/warn/sudo, maintenance_bypass, teleport_bypassblacklist, worldlimit_*). There are no new nodes to add for 9.8.11.0.
- Regenerate the list: `strings -n 4 new/com/Zrips/CMI/Modules/Permissions/PermissionsManager\$CMIPerm.class | grep -iE 'bypass|free|keep|unlimit|exempt|ignore'`.

## 5. Placeholders (`Modules/Placeholders/Placeholder.java`, PAPI prefix `cmi_`) [O]
- Name: `%cmi_user_nickname%`, `%cmi_user_display_name%`
- AFK: `%cmi_user_afk%`, `_afk_symbol`, `_afk_msg`, `_afk_for`, `_afk_in`
- Money: `%cmi_user_balance%`, `_balance_formatted` (also misspelled `_formated`)
- Playtime: `%cmi_user_playtime_formatted%`, `_days/_hours/_minutes/_seconds` (+ `t` = total and `f` = fractional variants:
  `_dayst _hourst _hoursf _minutest _secondst`), `%cmi_user_playtimetop_<n>%`
- Misc: `%cmi_user_online%`, `_ping`, `_gamemode`, `_maxhomes`, `_sneaking`, `_charges_*`. No placeholder changes in 9.8.11.0.

## 6. Upgrade checklist (9.8.11.0 + CMILib 1.6.1.0)
0. Decide on the titlemsg regression first: `grep -rn "titlemsg" ~/mc/server/plugins/CMI ~/mc/server/plugins/*/config.yml`.
   If any single-player titlemsg is in use, switch it to `minecraft:title` or wait for 9.8.11.1+.
1. Stop the server cleanly (CMI flushes `cmi.sqlite.db` on disable).
2. Back up: `plugins/CMI-9.8.10.5.jar`, `plugins/CMILib.jar`, the whole `plugins/CMI/` folder (config.yml, Settings/*.yml,
   CustomAlias, Kits, Saves, Translations, **cmi.sqlite.db**, security.key), and `plugins/CMILib/`.
3. Remove the old jars and copy in `CMI-9.8.11.0.jar` + `CMILib1.6.1.0.jar`. Keep exactly ONE of each, because duplicate CMILib = load failure.
   Leave CMIEInjector-1.0.2.4.jar in place.
4. Start, then grep latest.log:
   `grep -nE "CMI|CMILib|CMIEInjector|Vault|LuckPerms|MyAuth" logs/latest.log | grep -iE "error|exception|warn|disabl|enabled|version|hook"`
   Expect: CMILib 1.6.1.0 enabled before CMI, "CMI 9.8.11.0" enabled, Vault/economy hooked (CMIEInjector), LuckPerms handler
   (`LuckPermsHandler5`), and MyAuth enabling before CMI. Also grep `NoSuchMethod|NoClassDef|Reflections|RawMessage`.
5. Re-check our customizations (all observed in the live config):
   - `config.yml` `Skins.AutoApply: true` (~l.772)
   - `Newbie.Kit: ''` (~l.1300, intentionally empty; we use our own first-join kit)
   - `Settings/Modules.yml`: `tablist: false`, `ranks: false`, `namePlates: false`
   - `PlaytimeRewards.Enabled: true` (~l.492) plus `Settings/PlayTimeRewards.yml` commands (look for titlemsg here!)
   - Alias.yml vanilla collisions are unchanged (aliases are a live file and are not overwritten).
   - New `plugins/CMILib/config.yml` key `LegacyRawMessage: false`. Leave it false on Paper. Set it true only if hover/click
     chat or titles render wrong.
6. Smoke test in game: /balance, /pay (Vault), /tpa, /home, /warp, /kit, /afk placeholder in chat/TAB, a hologram,
   `/cmi titlemsg all t s` (works) vs `/cmi titlemsg <you> t s` (expected broken), nickname placeholder.
7. Rollback: stop, restore both old jars + the `plugins/CMI` backup (DB included).
