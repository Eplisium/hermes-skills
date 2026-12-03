# GUI polish: matching a premium plugin's menus, then beating them

The owner's standard: a menu must look and interact very closely like CMI's version, and be more professional than both
CMI and EssentialsX. "Works" is not done. It has to look right in a screenshot, and every click has to feel smooth.

## Procedure
1. **Capture the reference.** On a scratch server running the premium plugin, have a mineflayer bot open the GUI and dump
   the window: title, type, and per slot the material, count, name, lore, glint and head texture. Render it to a PNG using
   the real client textures (from Mojang's piston-meta client jar) plus a tooltip panel per slot. In MyEssentials this
   is `tools/gui-shot/shot.sh` (`--cmd`, `--click N|r:N|sr:N|m:N|q:N`, `--render`, `--compose cmi.png MyEssentials.png`). Observing a
   running GUI is clean-room; reading the decompiled code is not.
2. **Write down the conventions** per GUI in an index: border/infill pattern, fixed button slots, click meanings,
   confirmations and sounds.
3. **Build one design system first, before any wave of GUI work.** It needs: a theme in menus.yml `common:` (title style,
   border/infill, head buttons), an Icon builder (name, dimmed description, `▸ Left-click to …` hints, red for destructive
   actions, hidden item flags), fixed Layout slots (close top-right, prev/page/next on the bottom row), a ConfirmMenu,
   UiSound, a click cooldown, diff-based in-place redraw (no close/reopen flicker), empty states, and disabled states that
   say why. Rebuild one GUI on it as the worked example and document the API (docs/UI_STYLE.md).
4. **Restyle the rest in parallel waves**, one worker per package group (disjoint files). Each worker:
   - renders a "before" image;
   - matches the reference's layout and clicks, then adds the extras;
   - renders `compare/<gui>.png` (reference | ours) and inspects its own images;
   - adds a bot test that clicks every action and tries theft (shift-click, number key, drag, Q).
   Then one integration and review pass runs every suite.
5. **Before showing the owner, look at the compare images yourself.** Send the before/after and reference/ours PNGs as
   attachments, and only deploy once every menu is done.

## No vts? Use the camera from a bot test
A plugin whose scratch test drives its own mineflayer bots (MyAuth) photographs menus with
`~/projects/MyAuth/test/lib/menu-eyes.js`: `cam = camera(dir)`, `cam.shot(bot, name, label)` on the open window,
`cam.frames(bot, name, n, everyMs)` through an animation, `cam.develop()` renders with gui-shot's `render.py` and writes a
contact sheet. Write one `<feature>-shots.js` per feature that walks every screen and state (empty, filled, mid-animation,
result, error), then view the PNGs yourself. Pick button icons by how they read at 16 px: thin items (lever, stick, arrow)
vanish next to blocks and ingots, and one icon must not mean two things on the same screen.

## Better-than-reference ideas that landed well
Per-item icons from context (biome, world, dimension); a second lore block with coordinates, distance and age; a confirm
screen that shows the item being removed (CMI deletes instantly); action-bar + sound feedback; an admin-viewing header;
a page indicator; an empty-state card that names the command to run.

## Pitfalls
- **Never put the enchant glint on a flat coloured block or dye that carries meaning by colour** (lime "confirm"
  concrete, lime dye): the glint turns it grey-purple and it reads as disabled. Glint only tools, armour and heads.
- **Use only symbols the Minecraft default font draws in item names, lore and titles** (✔ ✘ ⚑ ✦ ▸ ➤ »). Emoji (📍 🔒)
  and rarer symbols (⌖) render as a missing-glyph box, and a bot test that matches on the symbol can still pass. Check
  every new symbol in the rendered PNG, and assert on the reason text, not the icon.
- **Mark a selected option with something besides glint**, for example a lime pane in the border above it: glint
  alone is easy to miss in a row of three.
- **Give each parallel worker its own scratch-server copy on its own ports** (copy the directory, then patch
  server.properties, rcon.port, the control script, the bots and the shot tool). Two workers on one scratch server break
  each other's tests.
- **Re-render after any renderer fix.** A compare PNG rendered by an older renderer showed missing spaces that didn't
  exist in game; check the capture JSON before blaming the GUI.
- **Plan a migration for live menu text.** Config merges only add missing keys, so restyled menu titles and lore never
  reach a live server without the message migrator.
- **Read offline players' limits without permission checks**, or show none. Permission-based limits can't be read for
  offline players and show nonsense (30/1).
