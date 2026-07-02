# Hermes Skills Hub - Eplisium's Collection

A collection of [Hermes Agent](https://hermes-agent.nousresearch.com/) skills maintained by Eplisium.

## Installation

```bash
hermes skills search <skill-name>
echo "y" | hermes skills install <identifier>
```

## Skills

| Category | Skill | Description |
|----------|-------|-------------|
| **gaming** | [minecraft-server-builder](skills/gaming/minecraft-server-builder/) | Comprehensive Minecraft server builder - all server types, modpacks, Docker, performance tuning, security, networking |
| **gaming** | [wow-server-emulator](skills/gaming/wow-server-emulator/) | Comprehensive WoW private server emulator guide - all emulator cores, expansions, databases, scripting, Docker, repacks, community resources |
| **social** | [hermes-tweet](skills/social/hermes-tweet/) | Native Hermes Agent plugin guidance for Xquik reads and approval-gated actions |

## Structure

```
skills/
├── gaming/
│   ├── minecraft-server-builder/
│   └── wow-server-emulator/
├── social/
│   └── hermes-tweet/
├── <future-category>/
│   └── <future-skill>/
└── ...
```

## Adding Skills

Drop a skill directory into the matching `skills/<category>/` folder. Each
skill needs a `SKILL.md` with YAML frontmatter containing `name`,
`description`, `version`, and `author`. The name must match the directory.
Add the skill to the table above, then validate the catalogue:

```bash
python3 scripts/validate_skills.py
```

## License

Individual skills may have their own licenses. Check each skill's SKILL.md for details.
