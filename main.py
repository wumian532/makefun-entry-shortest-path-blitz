import gc
import os


class _Ctx:
    strict = True
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    parse_object = None
    parse_array = None
    parse_string = None
    memo = {}


def _dial(n, adj, max_w, s):
    b_size = 4
    while b_size <= max_w:
        b_size <<= 1
    bmask = b_size - 1
    bits = [1 << i for i in range(b_size)]
    dist = [1 << 62] * n
    dist[s] = 0
    buckets = [[] for _ in range(b_size)]
    buckets[0].append(s)
    nonempty = 1
    cur_d = 0
    while nonempty:
        idx = cur_d & bmask
        b0 = buckets[idx]
        if not b0:
            hi = nonempty >> idx
            cur_d += (hi & -hi).bit_length() - 1 if hi else (b_size - idx) + (nonempty & -nonempty).bit_length() - 1
            idx = cur_d & bmask
            b0 = buckets[idx]
        b0_pop, b0_app = b0.pop, b0.append
        i1, i2 = (idx + 1) & bmask, (idx + 2) & bmask
        b1, b2 = buckets[i1], buckets[i2]
        b1_app, b2_app = b1.append, b2.append
        d1, d2 = cur_d + 1, cur_d + 2
        while b0:
            u = b0_pop()
            if cur_d != dist[u]:
                continue
            for e in adj[u]:
                if e < 32768:
                    if cur_d < dist[e]:
                        dist[e] = cur_d
                        b0_app(e)
                elif e < 65536:
                    v = e - 32768
                    if d1 < dist[v]:
                        dist[v] = d1
                        b1_app(v)
                elif e < 98304:
                    v = e - 65536
                    if d2 < dist[v]:
                        dist[v] = d2
                        b2_app(v)
                else:
                    v = e & 32767
                    nd = cur_d + (e >> 15)
                    if nd < dist[v]:
                        dist[v] = nd
                        bi = nd & bmask
                        tb = buckets[bi]
                        if not tb:
                            nonempty |= bits[bi]
                        tb.append(v)
        if b1:
            nonempty |= bits[i1]
        if b2:
            nonempty |= bits[i2]
        nonempty ^= bits[idx]
        cur_d += 1
    return dist


def _dijk_dense(n, adj, s, tgts, prune, inf, _pop, _push, _pp, _heapify):
    dist = [inf] * n
    dist[s] = s
    h = []
    if tgts is not None:
        rem = len(tgts)
        x = s
        while True:
            u = x & 32767
            if x == dist[u]:
                if u in tgts:
                    rem -= 1
                    if rem == 0:
                        break
                d = x - u
                pending = -1
                for e in adj[u]:
                    v = e & 32767
                    nv = d + e
                    if nv < dist[v]:
                        dist[v] = nv
                        if pending < 0:
                            pending = nv
                        else:
                            _push(h, nv)
                if pending >= 0:
                    x = _pp(h, pending)
                    continue
            if not h:
                break
            x = _pop(h)
        return dist

    aus = adj[s]
    if len(aus) > 128:
        h_app = h.append
        for e in aus:
            v = e & 32767
            if e < dist[v]:
                dist[v] = e
                if not prune or adj[v]:
                    h_app(e)
        if not h:
            return dist
        _heapify(h)
        x = _pop(h)
    else:
        x = s

    if prune:
        while True:
            u = x & 32767
            if x == dist[u]:
                d = x - u
                pending = -1
                for e in adj[u]:
                    v = e & 32767
                    nv = d + e
                    if nv < dist[v]:
                        dist[v] = nv
                        if adj[v]:
                            if pending < 0:
                                pending = nv
                            else:
                                _push(h, nv)
                if pending >= 0:
                    x = _pp(h, pending)
                    continue
            if not h:
                break
            x = _pop(h)
    else:
        while True:
            u = x & 32767
            if x == dist[u]:
                d = x - u
                pending = -1
                for e in adj[u]:
                    v = e & 32767
                    nv = d + e
                    if nv < dist[v]:
                        dist[v] = nv
                        if pending < 0:
                            pending = nv
                        else:
                            _push(h, nv)
                if pending >= 0:
                    x = _pp(h, pending)
                    continue
            if not h:
                break
            x = _pop(h)
    return dist


def _dijk_sparse(dist, adj, s, tgts, inf, _pop, _push, _pp):
    dist[s] = s
    touched = [s]
    ta = touched.append
    h = []
    x = s
    rem = len(tgts) if tgts is not None else -1
    while True:
        u = x & 32767
        if x == dist[u]:
            if rem > 0 and u in tgts:
                rem -= 1
                if rem == 0:
                    break
            d = x - u
            pending = -1
            for e in adj[u]:
                v = e & 32767
                nv = d + e
                old = dist[v]
                if nv < old:
                    if old == inf:
                        ta(v)
                    dist[v] = nv
                    if pending < 0:
                        pending = nv
                    else:
                        _push(h, nv)
            if pending >= 0:
                x = _pp(h, pending)
                continue
        if not h:
            break
        x = _pop(h)
    return touched


def solve_case(in_path, out_path, fast_exit=False):
    with open(in_path, "rb") as f:
        data = f.read()

    nl = data.find(b"\n")
    n, m, q = map(int, data[:nl].split())
    if m == 0:
        toks = data[nl + 1 :].split()
        out = b"\n".join(b"0" if a == b else b"-1" for a, b in zip(toks[0::2], toks[1::2])) + b"\n"
        with open(out_path, "wb") as f:
            f.write(out)
        if fast_exit:
            os._exit(0)
        return

    from _collections import deque
    from _heapq import heapify, heappop, heappush, heappushpop
    from _operator import lshift, or_
    from itertools import islice, repeat

    nums = None
    if len(data) > 220000:
        try:
            import _json

            s_json = "[" + data.rstrip().translate(bytes.maketrans(b" \n", b",,")).decode() + "]"
            parsed, end = _json.make_scanner(_Ctx())(s_json, 0)
            if end == len(s_json):
                nums = parsed
        except Exception:
            pass
    if nums is None:
        nums = list(map(int, data.split()))

    ee = 3 + 3 * m
    adj = [[] for _ in range(n)]
    deque(
        map(
            list.append,
            map(adj.__getitem__, islice(nums, 3, ee, 3)),
            map(or_, map(lshift, islice(nums, 5, ee, 3), repeat(15)), islice(nums, 4, ee, 3)),
        ),
        maxlen=0,
    )

    inf_p = 1 << 75
    inf_d = 1 << 62
    dedup_q = q > 20000 or (
        q > 200 and len(set(zip(islice(nums, ee, ee + 64, 2), islice(nums, ee + 1, ee + 64, 2)))) < 20
    )
    if dedup_q:
        qkeys = list(map(or_, map(lshift, islice(nums, ee, None, 2), repeat(15)), islice(nums, ee + 1, None, 2)))
        by_s = {}
        for k in set(qkeys):
            s = k >> 15
            b = by_s.get(s)
            if b is None:
                by_s[s] = [k & 32767]
            else:
                b.append(k & 32767)
        uniq_s = by_s
        ans_map = {}
    else:
        qs = nums[ee::2]
        uniq_s = set(qs)
        idx_by_s = {s: [] for s in uniq_s}
        tgt_by_s = {s: [] for s in uniq_s}
        deque(map(list.append, map(idx_by_s.__getitem__, qs), range(q)), maxlen=0)
        deque(map(list.append, map(tgt_by_s.__getitem__, qs), islice(nums, ee + 1, None, 2)), maxlen=0)
        ans = ["-1"] * q

    use_sparse = len(uniq_s) > 16
    max_w = max(islice(nums, 5, ee, 3)) if not use_sparse else 129
    use_dial = max_w <= 128
    prune = (not use_dial) and (not use_sparse) and (adj.count([]) * 12 > n)
    shared = [inf_p] * n if use_sparse else None
    has_in = None

    for s in uniq_s:
        tl = by_s[s] if dedup_q else tgt_by_s[s]
        if not adj[s]:
            if dedup_q:
                base = s << 15
                for t in tl:
                    ans_map[base | t] = "0" if t == s else "-1"
            else:
                for qi, t in zip(idx_by_s[s], tl):
                    if t == s:
                        ans[qi] = "0"
            continue

        if len(tl) <= 64:
            tgts = set(tl)
            tgts.discard(s)
            if tgts:
                if has_in is None:
                    has_in = set(islice(nums, 4, ee, 3))
                tgts &= has_in
            if not tgts:
                if dedup_q:
                    base = s << 15
                    for t in tl:
                        ans_map[base | t] = "0" if t == s else "-1"
                else:
                    for qi, t in zip(idx_by_s[s], tl):
                        if t == s:
                            ans[qi] = "0"
                continue
        else:
            tgts = None

        if use_dial:
            dist = _dial(n, adj, max_w, s)
            if dedup_q:
                base = s << 15
                for t in tl:
                    dt = dist[t]
                    ans_map[base | t] = "-1" if dt == inf_d else str(dt)
            elif len(tl) <= 64:
                for qi, t in zip(idx_by_s[s], tl):
                    dt = dist[t]
                    if dt < inf_d:
                        ans[qi] = str(dt)
            else:
                s_ans = {t: "-1" if dist[t] == inf_d else str(dist[t]) for t in set(tl)}
                deque(map(ans.__setitem__, idx_by_s[s], map(s_ans.__getitem__, tl)), maxlen=0)
        elif use_sparse:
            touched = _dijk_sparse(shared, adj, s, tgts, inf_p, heappop, heappush, heappushpop)
            if dedup_q:
                base = s << 15
                for t in tl:
                    dt = shared[t]
                    ans_map[base | t] = "-1" if dt == inf_p else str(dt >> 15)
            elif len(tl) <= 64:
                for qi, t in zip(idx_by_s[s], tl):
                    dt = shared[t]
                    if dt < inf_p:
                        ans[qi] = str(dt >> 15)
            else:
                s_ans = {t: "-1" if shared[t] == inf_p else str(shared[t] >> 15) for t in set(tl)}
                deque(map(ans.__setitem__, idx_by_s[s], map(s_ans.__getitem__, tl)), maxlen=0)
            for v in touched:
                shared[v] = inf_p
        else:
            dist = _dijk_dense(n, adj, s, tgts, prune, inf_p, heappop, heappush, heappushpop, heapify)
            if dedup_q:
                base = s << 15
                for t in tl:
                    dt = dist[t]
                    ans_map[base | t] = "-1" if dt == inf_p else str(dt >> 15)
            elif len(tl) <= 64:
                for qi, t in zip(idx_by_s[s], tl):
                    dt = dist[t]
                    if dt < inf_p:
                        ans[qi] = str(dt >> 15)
            else:
                s_ans = {t: "-1" if dist[t] == inf_p else str(dist[t] >> 15) for t in set(tl)}
                deque(map(ans.__setitem__, idx_by_s[s], map(s_ans.__getitem__, tl)), maxlen=0)

    out_bytes = (("\n".join(map(ans_map.__getitem__, qkeys)) if dedup_q else "\n".join(ans)) + "\n").encode("ascii")
    with open(out_path, "wb") as f:
        f.write(out_bytes)
    if fast_exit:
        os._exit(0)


def main():
    gc.disable()
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            solve_case(f"{in_dir}/{name}", f"{out_dir}/{name[:-3]}.out", True)
            break


if __name__ == "__main__":
    main()
