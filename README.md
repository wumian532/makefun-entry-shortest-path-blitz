# makefun-entry-shortest-path-blitz

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/wumian532/makefun-entry-shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/wumian532/makefun-entry-shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

High-speed Python 3.13 single-source shortest path solver for large sparse directed graphs with exact arbitrary-precision integer weights. Combines C-level `_json` batch integer parsing, bit-packed `(weight << 15) | node` adjacency representation, fused `_heapq.heappushpop` Dijkstra with adaptive sink pruning and sparse dirty-reset, bitmask-accelerated `0/1/2`-specialized Dial buckets for small-weight graphs, and query-key deduplication for repeated pairs.

## Run it

```sh
python3.13 -P -s main.py
```

Reads `/input/<id>.in` and writes exact minimum directed path weights (or `-1` if unreachable) to `/output/<id>.out`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=z8ekr33r&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
