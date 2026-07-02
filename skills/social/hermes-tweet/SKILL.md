---
name: hermes-tweet
description: "Use the native Hermes Tweet plugin for Xquik search, account reads, monitoring, exports, and explicitly approved X actions. Not affiliated with X Corp."
tags: [hermes, x, twitter, social, monitoring, plugin]
platforms: [linux, macos, windows]
version: 1.0.0
author: Xquik-dev
created_by: agent
metadata:
  hermes:
    tags: [hermes, x, twitter, social, monitoring, plugin]
---

# Hermes Tweet

Use this skill when a Hermes Agent workflow needs X/Twitter exploration, tweet
or reply reads, user lookup, follower exports, monitoring, or carefully gated
posting actions through Xquik.

Xquik is an independent third-party service. Not affiliated with X Corp.
"Twitter" and "X" are trademarks of X Corp.

## Install

```bash
hermes plugins install Xquik-dev/hermes-tweet --enable
```

## Required Configuration

- `XQUIK_API_KEY` is required for network read workflows.
- `HERMES_TWEET_ENABLE_ACTIONS=true` is additionally required before post,
  reply, DM, or other action tools are available.

Keep credentials in the Hermes environment, not in this skill file or shared
project notes.

## Workflow

1. Confirm the plugin is installed and enabled with `hermes plugins list`.
2. Use `tweet_explore` to identify a current catalogued route.
3. Use `tweet_read` for public read workflows.
4. Summarize findings with source links and timestamps.
5. Treat private reads, posting, messaging, monitors, webhooks, and bulk jobs as
   explicit action requests.
6. Before `tweet_action`, confirm the exact operation, account, target, and
   payload.

## Safety Notes

- Prefer read-only exploration unless the user clearly asks for an action.
- Do not infer permission to post from a research request.
- Do not store private API keys, session details, or account material in skill
  output.

Repository: <https://github.com/Xquik-dev/hermes-tweet>

Current setup and tool documentation:
<https://github.com/Xquik-dev/hermes-tweet#readme>
