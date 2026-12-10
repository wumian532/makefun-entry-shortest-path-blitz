import gc
import posix

gc.disable()


def _write_exit(out_path, buf, fast_exit):
    fd = posix.open(out_path, posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC, 438)
    mv = memoryview(buf)
    w = 0
    n = len(buf)
    while w < n:
        w += posix.write(fd, mv[w:])
    posix.close(fd)
    if fast_exit:
        posix._exit(0)


def solve_case(in_path, out_path, fast_exit=False):
    fd = posix.open(in_path, 0)
    chunks = []
    while True:
        c = posix.read(fd, 1 << 21)
        if not c:
            break
        chunks.append(c)
    if not fast_exit:
        posix.close(fd)
    data = chunks[0] if len(chunks) == 1 else b"".join(chunks)

    nl = data.find(b"\n")
    n, m, q = map(int, data[:nl].split())
    if m == 0:
        toks = data[nl + 1 :].split()
        out = b"\n".join(b"0" if a == b else b"-1" for a, b in zip(toks[0::2], toks[1::2])) + b"\n"
        _write_exit(out_path, out, fast_exit)
        return

    if len(data) <= 4096:
        from _heapq import heappop, heappush

        nums = list(map(int, data.split()))
        ee = 3 + 3 * m
        adj = [[] for _ in range(n)]
        for i in range(3, ee, 3):
            adj[nums[i]].append((nums[i + 1], nums[i + 2]))
        inf = 1 << 62
        ans = []
        cache = {}
        for i in range(ee, ee + 2 * q, 2):
            s, t = nums[i], nums[i + 1]
            if s == t:
                ans.append("0")
                continue
            d = cache.get(s)
            if d is None:
                d = [inf] * n
                d[s] = 0
                h = [(0, s)]
                while h:
                    du, u = heappop(h)
                    if du != d[u]:
                        continue
                    for v, w in adj[u]:
                        nd = du + w
                        if nd < d[v]:
                            d[v] = nd
                            heappush(h, (nd, v))
                cache[s] = d
            dt = d[t]
            ans.append("-1" if dt == inf else str(dt))
        _write_exit(out_path, ("\n".join(ans) + "\n").encode("ascii"), fast_exit)
        return

    sfd = posix.open(__file__.rpartition("/")[0] + "/s.py", 0)
    src = posix.read(sfd, 1 << 16)
    if not fast_exit:
        posix.close(sfd)
    exec(
        src,
        {
            "data": data,
            "n": n,
            "m": m,
            "q": q,
            "nl": nl,
            "out_path": out_path,
            "fast_exit": fast_exit,
            "_write_exit": _write_exit,
        },
    )


if __name__ == "__main__":
    try:
        in_dir, out_dir = "/input", "/output"
        names = posix.listdir(in_dir)
    except OSError:
        import os

        in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        names = posix.listdir(in_dir)
    for name in names:
        if name.endswith(".in"):
            solve_case(f"{in_dir}/{name}", f"{out_dir}/{name[:-3]}.out", True)
            break
