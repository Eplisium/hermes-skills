# Tick time: is a spike ours?

Use when a load test shows a high `mspt` maximum and someone has to say whether the plugin caused it.

## Measure with spark (bundled in Paper), over RCON

- Share of tick time under load: `spark profiler start`, run the load, `spark profiler stop`. The report address is
  written to the server log a few seconds later (not into the RCON reply): grep `spark.lucko.me` in `logs/latest.log`.
- What the LONG ticks did: `spark profiler start --only-ticks-over 40 --interval 2`, started before the first player
  joins and stopped after a save. Only samples of ticks over 40 ms are kept, so the report is the spikes and nothing else.
- Fetch a report as JSON: `curl 'https://spark.lucko.me/<id>?raw=1&full=true'`. `?raw=1` alone is metadata only.
  Thread nodes are flat: `threads[0].children[i]` with `childrenRefs` (indexes into the same list) and `times` (one
  entry per time window; sum them). Roots are the nodes nobody refers to. Sum the topmost frame of your package on
  each stack for the plugin's inclusive time, and divide by `MinecraftServer.tickServer` for its share of tick time.
- `metadata.platformStatistics` has `gc` (count and average ms per collector) and `mspt` (mean, max, p95).
- `spark tickmonitor --threshold-tick <ms>` measures the tick INTERVAL: an idle server reports 50 ms every tick.
  Use 60 or more, or it writes thousands of lines. It also reports each garbage collection with its length, which is
  how a GC spike is told from the rest.
- The async sampler counts CPU time only. A tick that waits on disk shows as a long tick in the monitor with few
  samples in the profile: say that, do not call the missing time yours or anyone's.

## Measure the stages apart

No players, players idle, load, `save-all flush`, each with its own `mspt` reading (the 1 m column keeps a spike for a
minute, so wait or read the 5 s / 10 s columns).

## Spikes that are not the plugin (seen on Paper 26.x, 1.5 G heap)

- The first login after a start: 200-330 ms in `ServerLoginPacketListenerImpl` -> `CraftEntityTypes.<clinit>`
  (class loading, once per server start). Every bot suite that joins right after a start shows it.
- G1 young collections: 23-42 ms each on a 1.5 G heap, a few per run.
- `save-all flush`: 80-120 ms.
- A single unexplained long tick with no players, no GC line and no log line on a machine that also runs the live
  server: report it as not reproduced, with the number of quiet runs, rather than guessing.
