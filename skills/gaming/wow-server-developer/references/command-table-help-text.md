# TrinityCore `command` Table — Help Text for `.help` Integration

TrinityCore loads help text for `.help` from the `command` table in the **world** database. This is separate from the C++ command registration.

## How It Works

1. C++ `CommandScript` registers command names and handlers in the command table
2. On startup, TC loads the `command` DB table and matches rows to registered commands by name
3. When a player types `.help <command>`, TC displays the `help` column from the matching row
4. If no DB row exists, TC shows "No help available" (or falls back to `trinity_string` enum if one was set in the constructor)

## Table Structure

```sql
DESCRIBE command;
-- name  varchar(50)  PRI  — dot-command name (e.g. "world", "server info", "server restart cancel")
-- help  longtext     YES  — help text shown by .help
```

## Adding Help for Custom Commands

```sql
-- Parent command with subcommand overview
INSERT INTO command (name, help) VALUES
('world', 'Syntax: .world [message]|.world show on|off|.world help\n\nSend a message to the World chat channel, or toggle World chat mode.\n\nWithout arguments, toggles World chat mode — all your /say messages are broadcast realm-wide.\nWith a message, sends a one-time world message without toggling mode.\n\nSubcommands:\n  .world <message>  - Send a one-shot world message\n  .world            - Toggle world chat mode\n  .world show off   - Stop receiving world messages\n  .world show on    - Resume receiving world messages\n  .world help       - Show this usage guide\n  .w <message>      - Alias for .world <message>\n  .woff / .worldoff - Disable world chat mode');

-- Subcommand help
INSERT INTO command (name, help) VALUES
('world show', 'Syntax: .world show on|off\n\nToggle whether you receive World chat messages from other players.\n\n  .world show off - You will NOT see world messages\n  .world show on  - You will see world messages again (default)');
```

## Key Rules

- **Name must match exactly** — `world show` matches `.world show`, not `.world show on` or `.world show off`
- **Subcommands use space-separated names** — `server restart cancel`, not `server_restart_cancel`
- **Use `ON DUPLICATE KEY UPDATE`** for idempotent scripts:
  ```sql
  INSERT INTO command (name, help) VALUES ('mycmd', 'Help text here')
  ON DUPLICATE KEY UPDATE help = VALUES(help);
  ```
- **Newlines in help** — use `\n` in the SQL string (actual newline character in the column)
- **Pipe `|` in syntax** — TC's help display uses `|` to separate alternative syntax forms on the first line

## C++ Subcommand Table Pattern

To register subcommands that show in `.help world`:

```cpp
ChatCommandTable GetCommands() const override
{
    // Subcommand table for .world show on|off
    static ChatCommandTable worldShowCommandTable =
    {
        { "on",  HandleWorldShowCommand, rbac::RBAC_PERM_COMMAND_GM, Console::Yes },
        { "off", HandleWorldShowCommand, rbac::RBAC_PERM_COMMAND_GM, Console::Yes },
    };

    static ChatCommandTable commandTable =
    {
        { "world",    HandleWorldCommand,    rbac::RBAC_PERM_COMMAND_GM, Console::Yes },
        { "world",    worldShowCommandTable },   // registers .world show as a subcommand group
        { "w",        HandleWorldCommand,    rbac::RBAC_PERM_COMMAND_GM, Console::Yes },
    };
    return commandTable;
}
```

**Pitfall:** The same name `"world"` appears twice — once with a handler (leaf command) and once with a subcommand table (group). This is intentional. The TC parser matches the more specific path first (`.world show on` → subcommand table), then falls back to the leaf handler (`.world hello` → HandleWorldCommand).

## Handler Format: Modern vs Deprecated

**Modern (preferred)** — typed handler, no `char const* args`:
```cpp
static bool HandleMyCommand(ChatHandler* handler) { return false; }
```

**Deprecated** — legacy `char const*` signature (compiles with warning):
```cpp
static bool HandleMyCommand(ChatHandler* handler, char const* args) { return false; }
```

Always use the modern format for new code. The deprecation warning is:
```
'ChatCommandBuilder(char const*, bool(&)(ChatHandler*, char const*), ...)' is deprecated
```

## Eluna Delegation Pattern

For commands where C++ registers the structure but Eluna handles the logic, all handlers return `false`:

```cpp
static bool HandleWorldCommand(ChatHandler* /*handler*/)
{
    return false;  // Eluna OnCommand hook (event 42) takes over
}
```

This lets `.help` show the command and its subcommands while Eluna does all the actual work.
