# Features that pay money or hand out bound items: design rules and exploit checklist

Read before building or reviewing anything that creates money (jobs, wages, rewards) or gives a player an item that must
stay theirs (spell focus, key, token), and before shipping custom tradeable items (seasoned food, upgraded gear).
Worked example: an in-house RPG plugin (`MyRPG`).

## Bound items (must never change hands, must never be worth anything)
1. **Never build a free bound item on a material that has a sell price.** A PDC tag is only as good as every other
   plugin's respect for it; one command that reads the held item turns a free item into money, repeatable. Use one
   worthless base material for all of them and carry the look separately (item-model component; check the component on
   the running server, and keep per-item cooldown overlays apart when they share a material).
2. **Two PDC namespaces: one for tradeable things, one for bound things.** Add the bound namespace to every economy
   plugin's blocked-namespace list in BOTH its source default and the live config: a key that already exists in a live
   config never picks up a new default.
3. **An inventory-event guard misses two whole classes of routes:**
   - Commands that take the held item fire no inventory event (`/sell hand`, `/ah sell`, `/donate`, `/hat`, mail
     attachments, kits and saved items made from the hand). Refuse a configurable list of commands in
     `PlayerCommandPreprocessEvent` while a bound item is in a hand.
   - Menus of other plugins that move the clicked stack themselves ignore your cancelled flag (a sell chest that pulls
     a shift-clicked stack). Guard clicks in the player's own inventory while a foreign menu is open.
4. **Keep a periodic sweep as the backstop:** a bound item with the wrong holder, a duplicate, or one whose owner lost
   the right to it is deleted. Staff tools that copy items then cost nothing.
5. **Test by route list, not by event list.** For every installed plugin, list the commands and hotkeys a plain player
   has that take the held item or move items without a normal click (trade, donate, mail, guild or pet storage, chest
   sort and dump hotkeys, graves, shulker in hand, ender chest). One bot check per route with the same assertion: the
   owner still has exactly one, nobody else has any. Commands a plain player lacks are listed as such, not skipped
   silently.

## Tradeable custom items
- They sell to the shop at the plain item's price (no bonus money from a free upgrade), list on the auction house with
  their PDC intact, and stack only with items carrying the same tags. Prove buy-by-another-player and use-by-the-buyer.
- **A custom item whose base material drops naturally where the activity happens looks like the reward.** Crate keys
  are renamed tripwire hooks and fishing junk is tripwire hooks, so anglers think they caught keys. Give such items
  their own model (`custom_model_data` string + resource-pack override that falls back to the vanilla look), and
  remove the look-alike from that spot's loot (datapack override with a location condition, plus a plugin backstop).
  A datapack that narrows one sub-table (fish) leaves the sibling tables (junk, treasure) vanilla.

## Money from activity (jobs, wages)
1. **Pay from the skill engine's XP event** so its own protections (placed blocks, disabled worlds) apply, then check
   each source yourself: XP given by command or without a source must pay nothing, and spawner marks must be inherited
   by split children (slimes), or a spawner farm pays in full.
2. **A per-gain clip makes pay depend on click style when a source books a whole stack as one gain.** Size the clip for
   a full stack of the highest-XP item, or clip per item. Test "32 at once pays the same as 32 one by one".
3. **Write the pay model down and label it an estimate.** Per job: modelled XP per active hour, pay per XP, pay per
   hour at the lowest and highest rank, caps. Generate the tables from the live XP and price files with a script that
   fails when a target is missed, and make it list sources it could not price instead of skipping them (a silent skip
   reported "0 over the limit" when 13 were).
4. **Add a "fastest method" table before trusting a daily cap.** Farms beat an on-foot model by 5 to 25 times, so the
   cap alone hands out a day's pay, and ranks meant to take weeks, in minutes. Bound the pace as well (counted XP per
   hour as a multiple of the model, for pay and for progression alike).
5. **An AFK plugin does not stop auto-clickers:** hits, bow shots and fishing casts count as activity, so a macro at a
   grinder or a fishing spot is "active". Read how the AFK plugin decides before relying on it, and say in the balance
   notes what the guard does and does not stop.
6. **Check the buy loop:** pay per $1 of shop-bought inputs, per job and rank. Above $1 back it is a money printer up to
   the cap; lower that source's multiplier until it is well under, and name the loops no multiplier can fix (the job's
   core action, e.g. logs from bought saplings).
7. **Close the crash window:** when money leaves a record (pending pay, one-time reward), queue that player's save right
   after the wallet deposit succeeds, not at the next autosave. And make store reads see queued writes (keep the newest
   unsaved text per player and serve reads from it), or a player who rejoins before the write lands gets the old file
   and is paid twice.
8. **One-time rewards need a ledger** keyed by player, job and rank, with tests for leave and re-join, relog, restart,
   and an admin setting the level down and up again. Admin level-setting that pays rewards logs one audit line per
   payment and offers a no-rewards flag.
9. **A per-job daily cap with "hold N jobs at once" is bypassed by rotating jobs** (cap one job, leave, join another).
   Make the all-jobs ceiling rotation-aware: allowed today = the N largest per-job caps among jobs held now OR earned
   from today. Test that rotating through more jobs than N never exceeds it.
10. **Wall-clock refills are AFK income.** A resource that refills by time since a stamp (energy, stamina, daily
   charges) feeds pay while the player idles: settle the stamp on AFK start and keep it at now while AFK; settle on quit
   and onDisable too, so a restart doesn't lose online refill time.
11. **A pay rule that matches "the vanilla event on the same tick" breaks when another plugin defers the action**
   (an anvil pay-chooser that grants the XP several ticks later): record a pending mark at the original click and let
   the later gain consume it within a time window, or the job silently pays $0.

## Creative-mode money and redeemable tokens
Servers that give creative players a fake balance (MyEssentials `CreativeMoney`: spend is a no-op, balance reads a huge test
value, income is refused) turn every path that converts a balance into something durable into a mint.
1. **Refuse every balance-to-value conversion while creative money is active:** cheques, mail/post money attachments
   (including staff send paths that skip the player path's check), shop deposits, trades. A config switch that allows
   cheques in creative must not override this, because the creative withdrawal took nothing.
2. **Never refund a charge taken while creative money was active.** The refund deposits real money (or overflows the
   max balance, and the overflow fallback mails it as a letter).
3. **Automatic income (wages, votes) must pause for creative players, not retry.** A refused deposit retried on a timer
   loops forever and floods the log; skip the claim while in creative (pending keeps accruing) and rate-limit the
   "pending" warning to once per state change.
4. **Redeemable tokens (cheques, vouchers, keys) need an issue ledger.** Checking only that a token id is unused accepts
   any item forged with the same PDC keys (creative, NBT editors). Record id + amount + issuer at creation, redeem only
   an issued id whose amount matches, and give legacy tokens a bounded, logged fallback so existing ones keep working.
5. **A balance ceiling meant to stop creative leaks must apply only to creative writes.** Applied to every write it
   freezes any real balance above it (can't receive or spend).
6. **Cash-on-delivery: once paid, the parcel is the recipient's.** Mark it non-returnable in the same transaction, or a
   later expiry/return sends the seller the items as well as the money.
7. **Creative ITEMS are a mint too, not only creative money.** Builders spawn items in creative or in build worlds and
   then sell them (or walk them into survival). Every sell path (command, hand, hub button, sell chest, the last line of
   the bulk-sell loop) asks ONE shared refusal: game mode creative/spectator, or a world on a `sell.blocked-worlds` list.
   Paid purchases (shop, auto-renewing rent) refuse while creative money is active, or the test balance buys real
   goods and pays the treasury real money.

## One gate per concern, shared by every entry point
A money rule fixed in the one path someone reported leaves the rest open. Put each rule in one static helper and call
it from every path, then grep for each path that skips it:
- Sell eligibility: one `sellRefusal(player, item)`; AH and trade item rules: one `blocked(item)` that recurses into
  shulker and bundle contents (refuse nesting deeper than ~6) and matches exact `ns:key` entries as well as namespaces.
  The AH blocked list must be at least the sell list: an item the shop refuses is otherwise sold to a player instead.
- Advantage nodes (bypass, free) through one exact-node helper, so `*` and op never grant them.
- Price edits through one validator: refuse NaN/Infinity, a ceiling (1e9), and sell > buy (an instant loop); read the
  price file strictly (a YAML error throws, never "empty book") and write a `.bak` before every save, so a typo can't
  wipe it.
- After any `wallet().give(...)`, check the result and roll back the item side on failure; grep `give(` for unchecked
  calls before shipping.

## Items handed over by dispatching another plugin's command
A dispatched command (`crate key give`, `give`) "succeeds" even when the item never arrives (full inventory, wrong key
type, a plugin that silently refuses). Verify delivery, refund only what did not arrive, and skip the treasury/seller
share for it. In order of preference:
1. **Call the target plugin's API directly** (by reflection when it is a soft dependency) with a method that returns how
   many it gave or stored durably. One synchronous call has no timing window and no count to get wrong; keep the
   command path only as the fallback when the API is absent.
2. **Otherwise count the ITEMS, a couple of ticks later, not in the same tick.** Paper queues a command dispatched while
   another command is running (a player-typed `/shop buy` that dispatches `cratekey give`) and runs it after the outer
   one returns, and some plugins give asynchronously. A same-tick before/after count sees +0, refunds, and the item
   lands anyway: free items on every chat purchase, while the menu path (not nested) looks fine. Count by the item's
   PDC tag across storage, offhand and cursor in a `runTaskLater(…, 2)` and settle there; a balance placeholder can lag
   the same way, so prefer the tag count for physical items.
3. First read the item's config to learn whether it is physical or virtual (ExcellentCrates `keys/<id>.yml`
   `Virtual:`); a virtual key needs the plugin's balance read instead.
Test both entry points (typed command AND menu button) with the assertion "balance dropped by exactly the price, item
received, no refund line"; the nested-dispatch bug only shows on the typed one.

## When a money/item exploit is found on the live server
1. Stop it now with the feature's own kill switch (`keyshop.enabled: false` + the plugin's reload), backing up the
   config first; don't wait for the fixed jar.
2. Measure real use from the logs (grep the plugin's own audit/refund lines across `logs/*.log.gz` + `latest.log`) so
   the owner hears how often it happened and who, not a guess.
3. Ship the fix with a unit test for the pure part and a bot check of the exploited route, then turn the switch back on
   in the same deploy and tell the owner both steps.

## Menus and casts
- **Arm-then-confirm buttons need a minimum gap** (about 500 ms) between the two clicks. A double-click arrives as
  click, click, DOUBLE_CLICK: drop the third packet in the menu listener, and the gap handles the second. Buy buttons
  without a confirm need a per-player same-slot debounce (~250 ms) in the shared menu listener, or one double-click
  buys two ranks. Also ignore clicks in the first ~300 ms after a menu opens (the second click of the double-click that
  opened it lands on the new menu's confirm slot). Decide accept/drop in the listener BEFORE scheduling the next-tick
  handler, with the rule as a pure `accepts(doubleClick, openedAt, lastPress, now, grace, gap)` and both times in config.
- **A menu that shows a price must re-read it when the button is pressed** and refuse with "price changed" if it
  differs from what was shown; an admin `setprice` while the menu is open otherwise charges the old number.
- **Kill switches (`shop.enabled`, `ah.enabled`) hide the hub and menu buttons too**, not only the commands.
- **A cast that changed nothing must not charge the full price:** a potion spell on a player who already has an equal or
  stronger effect reports "not cast" and takes no mana and no full cooldown; only the short failure cooldown (next
  rule) applies, which still stops spam.
- **A failed action must still cost something.** A cast that "did nothing" with no mana and no cooldown lets an
  auto-clicker run an expensive scan or fire protection-denied events several times a second. Give failures a short
  cooldown.
- **A buff whose duration grows with level must stay shorter than its cooldown at the top level,** or the last ranks
  make it permanent. Cap duration at a fraction of the cooldown (about three quarters) in the rules class and unit-test
  every level, with cooldown-reduction talents applied.
- Never walk all effective permissions on a hot event; cache the result per player for a few seconds.

## Feature modules in one plugin
- Register module commands at runtime (`Bukkit.getCommandMap().register`), not in plugin.yml, so a module that is
  switched off leaves its labels with whoever had them (another plugin's alias keeps working until the module is on).
- A module that throws while starting must leave nothing behind: record its listeners and commands when they are
  registered and unregister them in the catch.
- A typo in config (non-numeric rate, unknown material, bad operation name) logs one clear line and switches that entry
  off. It must never read as 0 or "no limit".

## Review after the build
Passing bot suites do not find these. After separately built modules are merged, run a read-only review by an agent
that wrote none of the code, with this order of search: ways to create money or items, griefing and protection bypass,
work on hot events, data loss in the player store, bad config, stat inflation, and the balance document checked against
the config. Ask for file and line, trigger steps, the smallest fix, and "confirmed by reading the path" kept apart from
"suspected". Give it the sources of the economy and essentials plugins too: the worst hole was in how another plugin
treated our item.
