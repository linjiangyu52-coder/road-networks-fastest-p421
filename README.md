# Adaptive-Frontier Multi-Hub Shortest Paths

[![make.fun competition](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/linjiangyu52-coder/road-networks-fastest-p421/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/linjiangyu52-coder/road-networks-fastest-p421/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

A fast Python solver for the
[make.fun competition](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
"32 Road Networks: Fastest Python Shortest Paths": up to 32 directed
weighted maps, each answered with the count of nodes reachable from
the nearest hub and the sum of their shortest distances.

`main.py` reads the single `/input/<id>.in` file and writes
`/output/<id>.out` (the `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`
variables override those directories for local grading; with no input
file mounted it answers the brief's stdin sample on stdout).

How it stays fast:

- one bulk C-speed parse of every integer in the file;
- roads packed into single ints (`target << 20 | length`), adjacency
  built by zipping the strided slices of the integer list, self-loops
  dropped;
- one multi-source Dijkstra per map from all hubs at once, summing
  distances as nodes settle;
- an adaptive frontier chosen by sampling road lengths: short roads
  (grids, zero-length maps) group nodes in distance buckets with the
  heap holding only distinct distances, long roads use a plain
  packed-integer heap (`distance << 13 | node`).

Run the brief's sample with:

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 main.py
# 5 11
```
