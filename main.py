"""Shortest Path Blitz: fastest exact Python solver.

Reads one case from /input/<id>.in and writes one answer per query to
/output/<id>.out: the least total weight of a directed path from s to t,
or -1 when t cannot be reached from s. A query with s == t is 0.

Queries are grouped by source and Dijkstra (heapq) runs once per
distinct source, stopping as soon as every target of that source is
settled. Distances live in one versioned array, so a run never pays
for a fresh N-entry list: a node's distance counts only when its
stamp matches the current run. Exact integers throughout (path totals
pass 2**53), stdlib only; no network, no randomness, no clock: two
runs on the same input write the same bytes.
"""

import os
import sys
from heapq import heappop, heappush


def solve(data):
    """data: raw input bytes. Returns the answers as one string."""
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(n)]
    p = 3
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        adj[u].append((v, w))
    ans = [-1] * q
    # Group queries by source; each target maps to its query indices,
    # so repeated pairs are answered by one Dijkstra run.
    by_src = {}
    for qi in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        if s == t:
            ans[qi] = 0
        else:
            tgt = by_src.get(s)
            if tgt is None:
                by_src[s] = {t: [qi]}
            else:
                lst = tgt.get(t)
                if lst is None:
                    tgt[t] = [qi]
                else:
                    lst.append(qi)
    if not by_src:
        return "\n".join(map(str, ans)) + "\n"
    dist = [0] * n
    mark = [0] * n
    stamp = 0
    for src, tgt in by_src.items():
        stamp += 1
        left = len(tgt)
        dist[src] = 0
        mark[src] = stamp
        heap = [(0, src)]
        while heap:
            d, u = heappop(heap)
            if mark[u] != stamp or d != dist[u]:
                continue
            lst = tgt.get(u)
            if lst is not None:
                # Early-stop rule: a node popped from the heap is settled
                # (its distance can only grow from here), so once every
                # target of this source is popped, the run is done — the
                # rest of the graph is never touched.
                for qi in lst:
                    ans[qi] = d
                left -= 1
                if left == 0:
                    break
            for v, w in adj[u]:
                nd = d + w
                if mark[v] != stamp or nd < dist[v]:
                    dist[v] = nd
                    mark[v] = stamp
                    heappush(heap, (nd, v))
    return "\n".join(map(str, ans)) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_path = None
    case_id = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = os.path.join(in_dir, name)
            case_id = name[:-3]
            break
    if in_path is None:
        # Outside the grader (e.g. the listing's sample check): stdin/stdout.
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    with open(in_path, "rb") as fh:
        data = fh.read()
    result = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
