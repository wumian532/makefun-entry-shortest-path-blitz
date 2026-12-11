import posix


def _w(p, b, fe):
    f = posix.open(p, posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC, 438)
    n = len(b)
    w = posix.write(f, b)
    if w < n:
        mv = memoryview(b)
        while w < n:
            w += posix.write(f, mv[w:])
    posix.close(f)
    if fe:
        posix._exit(0)


def solve_case(ip, op, fe=False):
    f = posix.open(ip, 0)
    d = posix.read(f, 4194304)
    if len(d) == 4194304:
        cs = [d]
        while c := posix.read(f, 4194304):
            cs.append(c)
        d = b"".join(cs)
    if not fe:
        posix.close(f)
    nl = d.find(b"\n")
    n, m, q = map(int, d[:nl].split())
    if m == 0:
        t = d[nl + 1 :].split()
        _w(op, b"\n".join(b"0" if a == b else b"-1" for a, b in zip(t[0::2], t[1::2])) + b"\n", fe)
        return
    if len(d) <= 4096:
        a = list(map(int, d.split()))
        ee = 3 + 3 * m
        g = {}
        for i in range(3, ee, 3):
            g.setdefault(a[i], []).append((a[i + 1], a[i + 2]))
        inf = 1 << 60
        out, mem = [], {}
        for i in range(ee, ee + 2 * q, 2):
            s, t = a[i], a[i + 1]
            if s == t:
                out.append("0")
                continue
            ds = mem.get(s)
            if ds is None:
                ds = {s: 0}
                fr = {s: 0}
                while fr:
                    u = min(fr, key=fr.__getitem__)
                    du = fr.pop(u)
                    au = g.get(u)
                    if au:
                        for v, w in au:
                            nd = du + w
                            if nd < ds.get(v, inf):
                                ds[v] = fr[v] = nd
                mem[s] = ds
            v = ds.get(t)
            out.append("-1" if v is None else str(v))
        _w(op, ("\n".join(out) + "\n").encode("ascii"), fe)
        return
    sf = posix.open(__file__.rpartition("/")[0] + "/s.py", 0)
    src = posix.read(sf, 65536)
    if not fe:
        posix.close(sf)
    exec(src, {"d": d, "n": n, "m": m, "q": q, "nl": nl, "op": op, "fe": fe, "_w": _w})


if __name__ == "__main__":
    try:
        id_, od = "/input", "/output"
        ns = posix.listdir(id_)
    except OSError:
        import os

        id_, od = os.environ.get("MAKEFUN_INPUT_DIR", "/input"), os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        ns = posix.listdir(id_)
    for fn in ns:
        if fn.endswith(".in"):
            solve_case(f"{id_}/{fn}", f"{od}/{fn[:-3]}.out", True)
            break
