# Hermes Skills Hub — Eplisium's Collection

A collection of [Hermes Agent](https://hermes-agent.nousresearch.com/) skills maintained by Eplisium.

## Installation

```bash
hermes skills search <skill-name>
echo "y" | hermes skills install <identifier>
```

## Skills

| Category | Skill | Description |
|----------|-------|-------------|
| **gaming** | [minecraft-server-builder](skills/gaming/minecraft-server-builder/) | Comprehensive Minecraft server builder — all server types, modpacks, Docker, performance tuning, security, networking |
| **gaming** | [wow-server-emulator](skills/gaming/wow-server-emulator/) | Comprehensive WoW private server emulator guide — all emulator cores, expansions, databases, scripting, Docker, repacks, community resources |

## Structure

```
skills/
├── gaming/
│   ├── minecraft-server-builder/
│   └── wow-server-emulator/
├── <future-category>/
│   └── <future-skill>/
└── ...
```

## Adding Skills

Drop a skill directory into the matching `skills/<category>/` folder and push. Each skill needs at minimum a `SKILL.md` with YAML frontmatter.

## License

Individual skills may have their own licenses. Check each skill's SKILL.md for details.
