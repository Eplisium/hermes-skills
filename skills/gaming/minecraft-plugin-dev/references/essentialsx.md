# EssentialsX reference (2.22.0 stable vs 2.22.1-dev+27-e70bdb8)

Source: github.com/EssentialsX/Essentials branch `2.x` (GPL-3.0), cloned to
`~/.hermes/cache/scratch/essx/src`. Jars: `~/.hermes/cache/scratch/essx/{stable,dev}/`.
Tags: **[O]** = observed in source/jar, **[I]** = inferred. Analysed 2026-10-20. Not installed on the live server.

## 1. Versions and Paper 26.x support

### Changelog 2.22.0..e70bdb8 (27 commits, 103 files, +4242/-731) [O: `git log 2.22.0..e70bdb8`]
26.x relevant:
- `49a2f10` Update to Minecraft 26.3 (#6624): adds `v26_3_R01` to the VersionUtil supported list
- `ff54e64` Update to 26.2 (#6561), `d2a7e0f` paperVersion 26.2.build.92
- `2dbd63a` **Use PaperLib async teleports and chunk loads on 26.x (#6634)**: new
  `utils/ModernPaperEnvironment`. PaperLib 1.0.6 parses `Bukkit.getVersion()` major as a single digit, so it reads
  26.x as version 0 and **uses its synchronous fallbacks** for chunk loads, teleports and bed lookups. The fix: in
  `Essentials.onEnable`, `if (PaperLib.isPaper() && !PaperLib.isVersion(13) && serverVersion >= 1.13)`, call
  `PaperLib.setCustomEnvironment(new ModernPaperEnvironment())`, which sets AsyncChunksPaper_15,
  AsyncTeleportPaper_13, ChunkIsGeneratedApiExists and BedSpawnLocationPaper.
- `15ec9a2` Fix item components in /give on 26.1+, `26a5447` PatternTypeProvider replaces `PatternType.getByIdentifier()`
- `8013feb` Newbie messages not firing on modern Paper, `c28c654` LuckPerms sync load for online players
Other changes: `e70bdb8` IOOBE in `AlternativeCommandsHandler.getAlternative` (#6609), `382de4f` /back nether-roof
exploit, `e604c9f` teleport-cooldown for `/tp x y z`, `38f1b4d` shutdown executors on disable, `64cfb10` faster cached
online-user lookups, `f6f13fd` socialspy sees muted players' PMs, `d5dc7e3` trade-sign recharge validation,
`cfb6f12` economy lag message, `43cb76a` disposal GUI MiniMessage title, `ee9f6f9` Discord config URLs, Crowdin.

### Does stable 2.22.0 support Paper 26.3? **No.** [O]
- `Essentials/.../utils/VersionUtil.java` @2.22.0 has `v26_1_R01 = "26.1.2-R0.1-SNAPSHOT"` as the newest entry.
  `isSupportedVersion()` accepts an exact match or `equalsBaseVersion` (major.minor.patch), so 26.3 does not match.
  In dev, `supportedVersions = {…, v1_21_11, v26_1, v26_2, v26_3}`.
- On startup `Essentials.java:~236-258` logs `serverUnsupported*` (severe) depending on `VersionUtil.SupportStatus`,
  plus `serverUnsupportedClass`. [I] 26.3 on 2.22.0 gets an "unsupported" severe log. The plugin still loads
  because plugin.yml `api-version: "1.13"` has no upper bound.
- [I] Even on 26.1 the stable build runs sync chunk loads and teleports through PaperLib (the bug fixed by #6634), which
  can lag on /tp, /home and /rtp. **On Paper 26.3 use the dev build (≥ dev+27) or wait for 2.22.1.**

### Jar diff stable → dev (per-entry SHA1, Python zipfile) [O]
| module | dev size | entries | +/−/changed |
|---|---|---|---|
| core | 4707 KB | 2219 | +67 −68 ~721 (mostly relocated kyori/adventure lib bump; AsyncTeleport, AsyncTimedTeleport, RandomTeleport, VersionUtil, VersionCommand changed) |
| AntiBuild | 20 KB | 12 | 0/0/2 |
| Chat | 21 KB | 17 | 0/0/2 |
| Discord | 8391 KB | 4000 | 0/0/13 |
| DiscordLink | 38 KB | 20 | 0/0/6 |
| GeoIP | 1846 KB | 887 | 0/0/1 (plugin.yml version only [I]) |
| Protect | 26 KB | 16 | 0/0/1 |
| Spawn | 18 KB | 10 | 0/0/5 |
| XMPP | 324 KB | 211 | 0/0/3 |
Module changes are rebuilds and version strings. The real code delta is in core.

## 2. Modules

All plugin.yml files: `api-version: 1.13`, **no `folia-supported`** [O]. All modules except core depend on Essentials. The config
for AntiBuild, Chat, Protect and Spawn lives in **core `plugins/Essentials/config.yml`** (sections `antibuild`/`chat`/
`protect`/`newbies`/`spawn-on-join`). Discord, DiscordLink, GeoIP and XMPP have their own config.yml files.

### 2.1 Essentials (core): `com.earth2me.essentials.Essentials`
- softdepend `[Vault, LuckPerms]`. Defines about 130 commands (plugin.yml has 606 top-level-ish lines): home, warp, tpa, back, spawn-less
  tp, eco/bal/pay/baltop, kits, mail, msg/r, nick, vanish, god, fly, gamemode, jail, mute, ban wrappers, sell/worth,
  signs, powertools, etc. Permissions are `essentials.<command>[.sub]`.
- Shaded and relocated (core `build.gradle` shadowJar) [O]: PaperLib→`com.earth2me.essentials.paperlib`, bStats,
  Configurate 4.2.0 (+snakeyaml, geantyref)→`com.earth2me.essentials.libs.*`, Adventure 4.25.0 + MiniMessage +
  adventure-platform-bukkit 4.4.1→`com.earth2me.essentials.libs.kyori`, checker-qual, java-ordered-properties, and the
  bundled providers (BaseProviders, 1_8, 1_12, NMSReflection, PaperProvider).
- Key config: `overridden-commands`, `disabled-commands`, `teleport-safety`, `use-bukkit-permissions`, `backup:`,
  `per-player-locale`, `update-check`, `starting-balance`, `currency-symbol`, `economy-log-*`.

### 2.2 EssentialsAntiBuild: `com.earth2me.essentials.antibuild`
Permission-based build, use and break blacklists (`essentials.build`, `essentials.build.place.<id>`, …). No commands.
Config lives in core config `antibuild:`. GriefPrevention and WorldGuard already cover this.

### 2.3 EssentialsChat: `com.earth2me.essentials.chat`
Chat formatting (`chat.format`, group-formats, radius/local chat, shout = leading exclamation mark, question = leading `?`). Command `/toggleshout`.
It uses the Paper `AsyncChatEvent` via `PaperChatListenerProvider`. Events are in `net.essentialsx.api.v2.events.chat`.

### 2.4 EssentialsDiscord: `net.essentialsx.discord.EssentialsDiscord`
- softdepend `[EssentialsChat, PlaceholderAPI]`. Commands `/discord` (invite) and `/discordbroadcast`.
- Shaded [O]: **JDA 6.0.0**, discord-webhooks 0.8.4, emoji-java 6.1.0, okhttp3/okio, nv-websocket, jackson,
  trove, commons-collections4, org.json, and Kotlin stdlib (relocated to `net.essentialsx.dep.garbage.kotlin`). All of it is relocated under `net.essentialsx.dep.*`. That is about 8.4 MB.
- Config keys: `token`, `guild`, `discord-url`, `channels`, `message-types`, `chat`, `console` (console relay
  channel and command execution), `commands` (slash commands such as execute, msg and list), `show-avatar`, `avatar-url`,
  `presence`, `discord-role-blacklist`, `permit-formatting-roles`, `vanish-*`, `messages`.
- API (other plugins): `net.essentialsx.api.v2.services.discord.DiscordService`, obtained via Bukkit ServicesManager.
  Methods: `sendMessage(MessageType,msg,allowMentions)`, `sendChatMessage(player,msg)`,
  `registerMessageType(plugin,type)`, `getInteractionController()` (register `InteractionCommand` slash commands),
  `getMemberById`, `getRole`, `modifyMemberRoles`, `getInviteUrl`, `getUnsafe()` (raw JDA). Events:
  `DiscordChatMessageEvent`, `DiscordMessageEvent`, `DiscordRelayEvent`.
- **Note (live server):** this would be a second JDA bot next to MyAuth's own JDA bot. It is redundant.

### 2.5 EssentialsDiscordLink: `net.essentialsx.discordlink`
depend `[EssentialsDiscord]`. Commands `/link`, `/unlink`. `AccountLinkManager` stores the links. Config:
`link-policy` (none/message/join gating), `block-unlinked-chat`, `unlink-on-leave`, `relay-mail`, `role-sync`
(Discord role ↔ permission group). API is `net.essentialsx.api.v2.services.discordlink` (DiscordLinkService) [O pkg].
**It overlaps with MyAuth's account linking.**

### 2.6 EssentialsGeoIP: see §3.

### 2.7 EssentialsProtect: `com.earth2me.essentials.protect`
softdepend Essentials only. Toggles for world damage: creeper/TNT/fireball explosions, lava/fire spread, mob
prevention, `essentials.protect.*`. Config is core `protect:`. No commands. WorldGuard supersedes it.

### 2.8 EssentialsSpawn: `com.earth2me.essentials.spawn`
Commands `/setspawn [group]` and `/spawn [player]`. Supports per-group spawns, `spawn-on-join`, `respawn-at-home`, and the newbies
kit and announce. Data is in `plugins/Essentials/spawn.yml`. CMI already provides `/spawn`, first-spawn and newbie kits.

### 2.9 EssentialsXMPP: `com.earth2me.essentials.xmpp`
Jabber bridge. It shades **Smack 3.2.1** unrelocated (`org/jivesoftware/smack/*`) [O]. That version is ancient, from 2011. Commands `/xmpp`,
`/setxmpp`, `/xmppspy`. Config `xmpp: {server,user,password,…}`, `op-users`, `log-*`. It is effectively legacy. **Do not install it**:
an unrelocated old Smack can clash with other plugins.

## 3. GeoIP deep dive
Classes: `EssentialsGeoIP` (enable, logs MaxMind attribution) and `EssentialsGeoIPPlayerListener` [O].
- **Library:** MaxMind `com.maxmind.geoip2:geoip2:2.12.0` and `javatar:2.5` (tar reader), shaded. It adds about 1.8 MB.
- **DB:** GeoLite2-Country (default) or GeoLite2-City (`database.show-cities: true`). It is stored in the plugin folder.
- **Download (config.yml):**
  ```yaml
  database:
    show-cities: false
    download-if-missing: true
    download-url: "https://download.maxmind.com/app/geoip_download?edition_id=GeoLite2-Country&license_key={LICENSEKEY}&suffix=tar.gz"
    download-url-city: "…edition_id=GeoLite2-City&license_key={LICENSEKEY}&suffix=tar.gz"
    license-key: ""
    update: { enable: true, by-every-x-days: 30 }
  show-on-login: true
  show-on-whois: true
  enable-locale: true   # names in Essentials locale via DatabaseReader.locales(...)
  ```
  With an empty `license-key`, the listener (~L197-200) refuses to download and logs an error. **A free MaxMind account
  and GeoLite2 license key are required.** MaxMind has required this since Dec 2019 (CCPA/GDPR change). The listener replaces `{LICENSEKEY}`, opens the URL,
  gunzips the response, extracts the `.mmdb` from the tar, and writes it. The config upgrade path (~L134) rewrites old legacy URLs
  to these values. [I] The download runs on enable/reload with plain `URLConnection`, so a slow network can delay startup.
- **Data flow on join:** `delayedJoin(player)` runs. It skips players with `essentials.geoip.hide` or a null address. It looks up
  `mmreader.country(ip)` or `city(ip)` locally (no network per lookup), builds "City, Region, Country", and then:
  - `show-on-whois` → `User.setGeoLocation(str)`. That **persists to the userdata yml** and is shown in `/whois`.
  - `show-on-login` and the player is not vanished → logs `geoipJoinFormat` to console **and messages every online player with
    `essentials.geoip.show`**.
  - Private or LAN IP → `geoipCantFind` to the show-permission holders.
- **Perms:** `essentials.geoip.show` (see locations) and `essentials.geoip.hide` (exempt). No command of its own. Viewing goes
  through `/whois` (`essentials.whois`).
- **Privacy/GDPR [I]:** IP-derived location is personal data. City mode is more sensitive. It is broadcast to staff and logged in
  `latest.log`, and the userdata yml keeps it indefinitely. If you enable it, use country only, set `show-on-login: false`
  (or restrict `.show` to admins), mention it in the privacy policy, and comply with GeoLite2 EULA attribution and the 30-day refresh.
- **Live server:** CMI already has GeoIP (`plugins/CMI/config.yml` L180-183 `GeoIp: true`, `GeoLiteCity: true`, and
  `GeoIP.dat` and `GeoLiteCity.dat` are present in `plugins/CMI/`) [O], with country placeholders [I: CMI `%cmi_user_country%`-style].
  EssentialsGeoIP adds nothing here.

## 4. Developer API
- Entry point: `Essentials ess = (Essentials) Bukkit.getPluginManager().getPlugin("Essentials")` → `IEssentials`
  (`com.earth2me.essentials.IEssentials`): `getUser(Player|UUID|String|Object)`, `getUsers()` (IUserMap),
  `getSettings()`, `getAlternativeCommandsHandler()`, `provider(Class)`. `net.ess3.api.IEssentials`/`IUser` are the
  stable facade. `User` covers balance, homes, AFK, vanish, mute, jail, mail, nick and geolocation.
- **Events** `net.ess3.api.events` [O]: AfkStatusChange, FlyStatusChange, GodStatusChange, IgnoreStatusChange,
  JailStatusChange, KitClaim, LocalChatSpy, MuteStatusChange, NickChange, PrivateMessagePreSend, PrivateMessageSent,
  Sign{Break,Create,Interact,Transaction}Event, SignEvent, StateChange, StatusChange, TPARequest, UserBalanceUpdate,
  UserRandomTeleport, UserTeleportHome, UserWarp, VanishStatusChange; `teleport/` PreTeleport, Teleport, TeleportWarmup.
  `net.essentialsx.api.v2.events`: AsyncUserDataLoad, HelpopMessageSend, HomeModify, KitPreExpandItems,
  PreTransaction, Transaction, TeleportRequestResponse, TeleportWarmupCancelled, UserAction, UserKick, UserMail,
  WarpModify, `chat/*`. Services: `BalanceTop`, `mail`.
- **Economy:** static `com.earth2me.essentials.api.Economy` (legacy, by name/UUID). `net.ess3.api.Economy` is a thin wrapper.
  The Vault bridge is `economy/vault/VaultEconomyProvider`, registered in **`onLoad`** at `ServicePriority.Normal`. The comment says
  this is because Vault's own Essentials hook is Low. `economy/layers/VaultLayer` lets Essentials *consume* another Vault economy for
  sign and command prices.

## 5. Patterns worth stealing
1. **Provider abstraction** (`providers/BaseProviders/.../net/ess3/provider/*`): about 30 interfaces (KnownCommandsProvider,
   SyncCommandsProvider, PersistentDataProvider, PotionMetaProvider, SerializationProvider, TickCountProvider, …).
   Implementations live in sibling Gradle modules (`1_8Provider`, `1_12Provider`, `NMSReflectionProvider`, `PaperProvider`)
   with Legacy, Modern and Paper variants. `com.earth2me.essentials.ProviderFactory` picks the first impl whose
   requirements match (annotated version and class checks). Call sites only use `ess.provider(X.class)`. Copy this for
   Paper-vs-Spigot code paths in our plugins instead of `if (version…)` scattered everywhere.
2. **Version gate** `VersionUtil`: a `BukkitVersion` regex parser that understands `26.1-rc-3.build.8-alpha`,
   snapshots and `-R0.1`, plus a supported-set check, a `SupportStatus` enum, and startup warnings. It is useful for our own compat checks.
3. **Async teleport** `AsyncTeleport`/`AsyncTimedTeleport`: `PaperLib.teleportAsync` + `getChunkAtAsync`, a CompletableFuture
   chain, safe-location search (`teleport-safety`), warmup with cancel-on-move and `TeleportWarmupCancelledEvent`.
   Lesson from #6634: **PaperLib 1.0.6 misdetects 26.x**. On Paper, call the `Player#teleportAsync` API directly, or
   inject a custom PaperLib environment.
4. **AlternativeCommandsHandler** (`com.earth2me.essentials.AlternativeCommandsHandler`): on plugin enable it scans
   `KnownCommandsProvider` for other plugins' commands with the same label and keeps WeakReferences, preferring
   non-namespaced labels. In `Essentials.onCommand` (~L667/745), if the command is **not** in `overridden-commands`
   and the label isn't an `e`-prefixed alias, it **forwards execution to the other plugin's command** (`getAlternative`).
   EssentialsX therefore yields by default and you have to opt in with `overridden-commands` to take a command back. `/e<cmd>` always
   reaches Essentials. `disabled-commands` makes Essentials fully skip a label.
5. **i18n**: `messages_*.properties` files written in MiniMessage (`<primary>`, `<dark_red>` theme tags), `tl()`/`tlLiteral()`,
   `sendTl`, `per-player-locale`, Crowdin sync, and a relocated Adventure `AdventureFacet.miniToLegacy` for console.
6. **User storage**: one `userdata/<uuid>.yml` per player through Configurate (`config/EssentialsUserConfiguration`,
   typed holders in `config/holders`), `userstorage/ModernUserMap` + `ModernUUIDCache` (name↔uuid cache, `usermap.bin`)
   [O names; file name I], and async batched saves (`ConfigurationSaveTask`). `Backup.java` runs a configurable shell command
   on an interval (`backup.command`). It is a hook, not a built-in zip.
7. **Migrations**: `EssentialsUpgrade` runs one-time, flag-guarded upgrades (mail list→JSON, ignore names→UUIDs, legacy
   config paths). This is a simple, idempotent migration pattern.
8. **Folia**: **not supported** in 2.x. There is no `folia-supported: true` in any plugin.yml and no region scheduler use [O grep].
   Do not copy it for Folia work.

## 6. Coexistence with CMI on the live server
- **Command collisions:** nearly all of them. home/sethome/warp/spawn/tpa/back/msg/r/nick/vanish/god/fly/gm/bal/pay/eco/
  baltop/kit/mail/jail/mute/whois/near/seen/sell/worth/heal/feed/repair/give/item/time/weather/broadcast/afk, and more.
  By default the AlternativeCommandsHandler hands those labels to CMI. That makes EssentialsX mostly dead weight. Using
  `overridden-commands` would pull them away from CMI, which you don't want.
- **Economy:** CMI economy is exposed via CMIEInjector→Vault. Essentials registers its own Vault Economy at **Normal**
  in onLoad. That is a provider race: whichever registers at the higher priority, or last at equal priority, wins `getRegistration`. It
  risks split balances and duplicate `/bal` and `/pay` data. You would need to keep Essentials economy unused or control the priority.
- **Data duplication:** homes, warps, mail, kits, nicks and mutes would exist in both plugins' stores. Two user caches, two AFK systems, two vanish systems.
- **Per module:** Chat → TAB/CMI chat already do this. Spawn → CMI. Protect/AntiBuild → WorldGuard/GriefPrevention.
  Discord/DiscordLink → MyAuth (JDA) already runs a bot and links accounts, so EssX would need a second token or bot.
  GeoIP → CMI GeoIp is already enabled. XMPP → obsolete. Every module requires the 4.7 MB core.
- **Verdict: do not run EssentialsX (or any module) alongside CMI on the live server.** No module adds a capability
  that is missing today, and each one brings the core's command, economy and data overlap. Use EssentialsX only as a **source
  of design patterns** (§5) and as a compile-time API target if a third-party plugin hard-depends on Essentials. Only then
  consider the dev build with `disabled-commands` covering everything and the economy left to CMI. Test it on a staging copy first.

## Evidence / tooling log
- REA (via tool_call): `mcp__rea__open_binary` ✅ ×9 (all dev jars, format zip), `mcp__rea__inspect_artifact`
  (`integrity_policy: record-and-continue`) ✅ ×9 (0 integrity contradictions. Core, Discord and GeoIP outputs hit about 2.0 MB and spilled to
  `~/.hermes/cache/spillover/`), `mcp__rea__close_binary` ✅ ×9. One misstep: a second `open_binary` while Chat was active
  switched the target to Discord. Chat was re-opened and inspected afterwards. Calls are stateful, so run them strictly sequentially.
- Hash diff: Python `zipfile` + sha1 per entry. Source facts come from `git show 2.22.0:<path>` vs HEAD (e70bdb8).
- Vineflower was not needed because the source covers everything.
