"""Multi-hub shortest paths over up to 32 directed road networks.

Reads the single /input/<id>.in file (MAKEFUN_INPUT_DIR overrides the
directory for local grading) and writes one "reachable sum" line per
map to /output/<id>.out (MAKEFUN_OUTPUT_DIR likewise).  With no input
file mounted it answers the brief's stdin sample on stdout instead.

Design, tuned against the public examples and synthetic maps shaped
like the hidden tests (30k-80k roads per run):

* One bulk parse: every integer in the file becomes a Python int in a
  single C-speed ``map(int, data.split())`` pass.
* Roads are packed into single ints (target << 20 | length) and the
  adjacency lists are built by zipping the three strided slices of
  the integer list, so the build loop unpacks ready triples.
  Self-loops are dropped: they can never shorten a distance.
* One multi-source Dijkstra per map from all hubs at once, summing
  distances as nodes settle and stopping as soon as every node has.
* The frontier adapts to the road lengths, sampled from ~64 roads:
  short roads (grids, zero-length maps) produce many equal distances,
  so nodes are grouped in buckets keyed by distance and the heap
  holds only the distinct distances; long roads make distances
  mostly distinct, so a plain packed-integer heap
  (distance << 13 | node) is leaner.  Both frontiers skip stale
  entries by comparing against the distance array.
"""

import os
from _heapq import heappop, heappush


def solve(data):
    """Return the answer lines for one input file's bytes."""
    nums = list(map(int, data.split()))
    if not nums:
        return []
    pos = 1
    lines = []
    push = heappush
    pop = heappop
    for _ in range(nums[0]):
        n, m, s = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        adj = [[] for _ in range(n)]
        end = pos + 3 * m
        for u, v, w in zip(nums[pos:end:3], nums[pos + 1:end:3],
                           nums[pos + 2:end:3]):
            if u != v:
                adj[u].append((v << 20) | w)
        # Sample about 64 road lengths to pick the frontier structure.
        step = 3 * max(1, m // 64)
        short_roads = m == 0 or max(nums[pos + 2:end:step]) <= 128
        pos = end
        dist = [1 << 62] * n
        for h in hubs:
            dist[h] = 0
        reached = 0
        total = 0
        if short_roads:
            buckets = {0: list(hubs)}
            keys = [0]
            while keys:
                d = pop(keys)
                nodes = buckets.pop(d, None)
                if nodes is None:
                    continue
                for u in nodes:
                    if dist[u] != d:
                        continue
                    reached += 1
                    total += d
                    for e in adj[u]:
                        v = e >> 20
                        nd = d + (e & 1048575)
                        if nd < dist[v]:
                            dist[v] = nd
                            bucket = buckets.get(nd)
                            if bucket is None:
                                buckets[nd] = [v]
                                push(keys, nd)
                            else:
                                bucket.append(v)
                if reached == n:
                    break
        else:
            heap = list(hubs)
            while heap:
                entry = pop(heap)
                d = entry >> 13
                u = entry & 8191
                if d != dist[u]:
                    continue
                reached += 1
                total += d
                if reached == n:
                    break
                for e in adj[u]:
                    v = e >> 20
                    nd = d + (e & 1048575)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        lines.append(f"{reached} {total}")
    return lines


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        text = "\n".join(solve(data)) + "\n"
        try:
            out = open(os.path.join(out_dir, name[:-3] + ".out"), "w")
        except FileNotFoundError:
            os.makedirs(out_dir, exist_ok=True)
            out = open(os.path.join(out_dir, name[:-3] + ".out"), "w")
        with out:
            out.write(text)
    else:
        # No mounted input (the brief's stdin sample): answer on stdout.
        import sys
        data = sys.stdin.buffer.read()
        sys.stdout.write("\n".join(solve(data)) + "\n")


if __name__ == "__main__":
    main()
