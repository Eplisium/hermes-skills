# Hermes Skills Hub — Eplisium's Collection

A collection of [Hermes Agent](https://hermes-agent.nousresearch.com/) skills maintained by Eplisium.
Every skill here is built from real deployments: commands were run, servers were booted, and version
numbers come from live APIs rather than memory.

**Last refreshed:** 2026-12-03

## Installation

```bash
# One skill, with all its references/scripts/templates
hermes skills install Eplisium/hermes-skills/skills/gaming/minecraft-server-builder
hermes skills install Eplisium/hermes-skills/skills/gaming/wow-server-emulator

# Or add the whole repo as a skill source
hermes skills tap add Eplisium/hermes-skills
```

## Skills

| Category | Skill | Version | Description |
|----------|-------|---------|-------------|
| **gaming** | [minecraft-server-builder](skills/gaming/minecraft-server-builder/) | 2.2.0 | Build, upgrade, tune and fix any Minecraft Java server (Paper, Purpur, Folia, Velocity, Fabric, NeoForge, Forge, Docker, modpacks). Live-version + checksum-verified download script, stdlib RCON, hot/restic backups, 26.x upgrade playbook and gotchas, plugin compat for 26.3, perf tuning, security, UDP/voice port proofs. Verified on Minecraft 26.3 (Java 25). |
| **gaming** | [wow-server-emulator](skills/gaming/wow-server-emulator/) | 1.7.0 | WoW private server guide: every emulator core (TrinityCore, AzerothCore, MaNGOS, CMaNGOS, SkyFire, Cata Preservation Project), Vanilla through Midnight (TC master 12.1.5), TDB releases, building from source, MariaDB shims, bit-exact SRP6 account creation, Eluna scripting, web admin panels, WSL2 networking, 41 hard-won pitfalls. |

## What changed in this refresh

**minecraft-server-builder 1.0 → 2.2**
- Rewritten as a workflow hub for the 26.x era (Mojang dropped the `1.` prefix; Java 25 is enforced).
- New `scripts/mc.py`: live versions from Mojang/PaperMC Fill v3/Purpur/Fabric/NeoForge/Forge, sha-verified downloads, Modrinth plugin compat lookup filtered by loader, and a dependency-free RCON client. Replaces `check-latest-mc.sh` (the old PaperMC v2 API now returns HTTP 410).
- New scripts: `backup.sh` (hot backups, zstd, restic dedup mode), `config-defaults.py`, `render_region.py`, `svcping.py`/`svcsustain.py`, elytra texture previewer; new `templates/external-port-probe.yml`.
- New references: 26.3 plugin compat matrix, 1.21.x → 26.x upgrade playbook, annotated performance tuning, ops templates (systemd/firewall/backups), dedicated-host sizing, datapack custom items on 26.x.
- Current facts: Folia went STABLE on 2026-11-15, 26.4 is at RC, `pvp` is a gamerule, gamerules are snake_case, new single-folder world layout.

**wow-server-emulator 1.6 → 1.7**
- **Bug fix:** `scripts/create_tc_account.py` and the SRP6 references had a typo in the N constant and used big-endian byte order, so accounts created with the old script could never log in. Now little-endian with the correct N, proven byte-for-byte against TrinityCore's own `SRP6::MakeRegistrationData` (via the bundled `srp6_gen`).
- Retail tracking: 12.x is **Midnight**, not The War Within; TrinityCore master allows build 12.1.5.70961.
- New TDBs: master 1210.26091, 3.3.5 335.26091, cata_classic 442.26081. Star counts and module list refreshed.
- Machine-specific paths and realm names removed so every example is portable.
- **Installs again:** the old copy tripped Hermes's skill scanner (verdict DANGEROUS on two `rm -rf` doc lines,
  so `hermes skills install` refused it). Both skills now scan SAFE and install with all their files.

## Structure

```
skills/
└── gaming/
    ├── minecraft-server-builder/
    │   ├── SKILL.md  README.md
    │   └── scripts/  references/  templates/
    └── wow-server-emulator/
        ├── SKILL.md  README.md
        └── scripts/  references/  templates/
```

## Adding Skills

Drop a skill directory into the matching `skills/<category>/` folder and push. Each skill needs at minimum a
`SKILL.md` with YAML frontmatter (`name`, `description`). Keep host-specific paths, credentials and realm/server
names out of public skills; those belong in a private operational skill.

## License

Individual skills may have their own licenses. Check each skill's SKILL.md for details.
