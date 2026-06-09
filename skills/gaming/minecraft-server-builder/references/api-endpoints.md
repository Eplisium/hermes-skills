# Minecraft Live API Endpoints & Response Formats

Verified May 2026. Use these to check current versions programmatically.

## Mojang Version Manifest

**Endpoint:** `https://launchermeta.mojang.com/mc/game/version_manifest_v2.json`

|**Response shape:**
```json
{
  "latest": {
    "release": "26.1.2",
    "snapshot": "26.2-pre-2"
  },
  "versions": [
    {"id": "26.2-pre-2", "type": "snapshot", ...},
    {"id": "26.1.2", "type": "release", ...},
    ...
  ]
}
```

| **Key facts as of May 2026:**
- New versioning: dropped the "1." prefix (1.21.x → 26.x)
- Latest release: 26.1.2
- Latest snapshot: 26.2-pre-2
- Fabric loader 0.19.2 is the stable loader for 26.x versions

## PaperMC API

**Base:** `https://api.papermc.io/v2/projects/paper`

**Version groups:** 1.7 through 1.21 (Paper hasn't adopted 26.x versioning yet — still using 1.x scheme)

**Get builds for a version:**
`/v2/projects/paper/versions/1.21.11/builds` → returns builds list (currently builds 34-69 available)

**Download URL pattern:**
`/v2/projects/paper/versions/{VER}/builds/{BUILD}/downloads/paper-{VER}-{BUILD}.jar`

**Latest known:** version 1.21.11, build 69 (as of Dec 2025)

## Purpur API

**Endpoint:** `https://api.purpurmc.org/v2/purpur/{VERSION}`

**Response shape:** `{"builds": {"latest": "1234", ...}}`

**Latest known:** supports up to 26.1.2 (current version)

**Download:** `https://api.purpurmc.org/v2/purpur/{VERSION}/latest/download`

**Latest builds for 26.1.2:** 2569-2587

## Velocity Proxy

**Endpoint:** `https://api.papermc.io/v2/projects/velocity`

**Latest versions:** 3.1.1 (stable, build 98 recommended), 3.4.0-SNAPSHOT (dev)

**Download URL pattern:** `/v2/projects/velocity/versions/{VER}/builds/{BUILD}/downloads/{name}.jar`

## NeoForge

**Maven metadata:** `https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml`

**Format:** XML with `<version>` entries. Latest stable: 21.1.233. Beta builds: up to 26.1.2.68-beta for 26.x support.

## Fabric

**Game versions:** `https://meta.fabricmc.net/v2/versions/game`

**Response:** JSON array of `{"version": "26.2-pre-2", "stable": false}` objects.

**Loader versions:** `https://meta.fabricmc.net/v2/versions/loader/{MC_VERSION}`

**Latest stable loader:** `loader: 0.19.2` (supports 26.x versions)

**Installer download:** `https://maven.fabricmc.net/net/fabricmc/fabric-installer/{VER}/fabric-installer-{VER}.jar`

**Latest stable versions (May 2026):** 26.1.2, 26.1.1, 26.1

## Modrinth API

**Base:** `https://api.modrinth.com/v2/`

**Search:** `/v2/search?query={Q}&facets=[["categories:{TYPE}"]]`
- Types: `mod`, `modpack`, `plugin`, `datapack`, `shader`, `resourcepack`

**No auth for reads** (100 req/min, 300 with auth token).

**Game versions:** `/v2/tag/game_version` — returns all known MC versions.

## CurseForge API

**Base:** `https://api.curseforge.com/`

**Auth:** API key required (apply at docs.curseforge.com). Free for approved apps.

## Key Version → Java Mapping

| MC Version | Java |
|-----------|------|
| ≤ 1.16 | 8 |
| 1.17 | 16+ |
| 1.18 – 1.20.4 | 17+ |
| 1.20.5+ / 26.x | 21+ |
