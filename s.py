import _json
from _collections import deque
from _heapq import heapify, heappop, heappush, heappushpop
from _operator import lshift, or_, rshift, sub
from itertools import repeat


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


_DIAL_SRC = """
def _dial_delta(n, adj, max_w, s):
    b_size = 4
    while b_size <= max_w:
        b_size <<= 1
    bmask = b_size - 1
    bits = [1 << i for i in range(b_size)]
    dist = [4611686018427387904] * n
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
            t0 = 32768 - u
            t1 = 65536 - u
            t2 = 98304 - u
            for e in adj[u]:
                if e < t0:
                    v = e + u
                    if cur_d < dist[v]:
                        dist[v] = cur_d
                        b0_app(v)
                elif e < t1:
                    v = e - t0
                    if d1 < dist[v]:
                        dist[v] = d1
                        b1_app(v)
                elif e < t2:
                    v = e - t1
                    if d2 < dist[v]:
                        dist[v] = d2
                        b2_app(v)
                else:
                    ev = e + u
                    v = ev & 32767
                    nd = cur_d + (ev >> 15)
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

dists = [None] * n
for s in uniq_s:
    if adj[s]:
        dists[s] = _dial_delta(n, adj, max_w, s)
    else:
        d = [4611686018427387904] * n
        d[s] = 0
        dists[s] = d
if len(uniq_s) == 1:
    (s0,) = uniq_s
    vals = map(dists[s0].__getitem__, qt)
else:
    vals = map(list.__getitem__, map(dists.__getitem__, qs), qt)
out = ("\\n".join(map(str, vals)).replace("4611686018427387904", "-1") + "\\n").encode("ascii")
_write_exit(out_path, out, fast_exit)
"""


_BIDIR_SRC = """
def _run_b(n, adj, uniq_pairs, head_pairs, q_lines, line_to_pair, qs, qt, _pop, _push):
    rev = [[] for _ in range(n)]
    for u, au in enumerate(adj):
        if au:
            for e in au:
                ev = e + u
                v = ev & 32767
                rev[v].append((ev - v) + u - v)
    inf = 1 << 60
    res = {}
    for s, t in uniq_pairs:
        if s == t:
            res[(s, t)] = b"0"
            continue
        if not adj[s] or not rev[t]:
            res[(s, t)] = b"-1"
            continue
        df = {s: 0}
        db = {t: 0}
        df_get, db_get = df.get, db.get
        hf = [s]
        hb = [t]
        best = inf
        while hf and hb:
            if (hf[0] >> 15) + (hb[0] >> 15) >= best:
                break
            if len(hf) <= len(hb):
                x = _pop(hf)
                u = x & 32767
                if (x >> 15) != df[u]:
                    continue
                for e in adj[u]:
                    nv = x + e
                    v = nv & 32767
                    nd = nv >> 15
                    if nd < df_get(v, inf):
                        df[v] = nd
                        _push(hf, nv)
                        bv = db_get(v)
                        if bv is not None and nd + bv < best:
                            best = nd + bv
            else:
                x = _pop(hb)
                u = x & 32767
                if (x >> 15) != db[u]:
                    continue
                for e in rev[u]:
                    nv = x + e
                    v = nv & 32767
                    nd = nv >> 15
                    if nd < db_get(v, inf):
                        db[v] = nd
                        _push(hb, nv)
                        fv = df_get(v)
                        if fv is not None and nd + fv < best:
                            best = nd + fv
        res[(s, t)] = b"-1" if best == inf else str(best).encode("ascii")
    if q_lines is not None:
        line_ans = {ln: res[pr] for ln, pr in line_to_pair.items()}
        parts = [res[pr] for pr in head_pairs] if head_pairs else []
        parts.extend(map(line_ans.__getitem__, q_lines))
        return b"\\n".join(parts) + b"\\n"
    return b"\\n".join(map(res.__getitem__, zip(qs, qt))) + b"\\n"

_write_exit(out_path, _run_b(n, adj, uniq_pairs, head_pairs, q_lines, line_to_pair, qs, qt, heappop, heappush), fast_exit)
"""


_MANY_SRC = """
def _run_m(n, q, adj, qs, qt, uniq_s, deque, _pop, _push, _pp):
    idx_by_s = {s: [] for s in uniq_s}
    tgt_by_s = {s: [] for s in uniq_s}
    deque(map(list.append, map(idx_by_s.__getitem__, qs), range(q)), maxlen=0)
    deque(map(list.append, map(tgt_by_s.__getitem__, qs), qt), maxlen=0)
    inf_p = 1 << 75
    ans = ["-1"] * q
    dist = [inf_p] * n
    for s in uniq_s:
        tl = tgt_by_s[s]
        if not adj[s]:
            for qi, t in zip(idx_by_s[s], tl):
                if t == s:
                    ans[qi] = "0"
            continue
        if len(tl) <= 64:
            tgts = set(tl)
            tgts.discard(s)
            if not tgts:
                for qi, t in zip(idx_by_s[s], tl):
                    if t == s:
                        ans[qi] = "0"
                continue
            rem = len(tgts)
        else:
            tgts = None
            rem = -1
        dist[s] = s
        touched = [s]
        ta = touched.append
        h = []
        x = s
        while True:
            u = x & 32767
            if x == dist[u]:
                if rem > 0 and u in tgts:
                    rem -= 1
                    if rem == 0:
                        break
                pending = -1
                for e in adj[u]:
                    nv = x + e
                    v = nv & 32767
                    old = dist[v]
                    if nv < old:
                        if old == inf_p:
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
        if len(tl) <= 64:
            for qi, t in zip(idx_by_s[s], tl):
                dt = dist[t]
                if dt < inf_p:
                    ans[qi] = str(dt >> 15)
        else:
            s_ans = {t: "-1" if dist[t] == inf_p else str(dist[t] >> 15) for t in set(tl)}
            deque(map(ans.__setitem__, idx_by_s[s], map(s_ans.__getitem__, tl)), maxlen=0)
        for v in touched:
            dist[v] = inf_p
    return ("\\n".join(ans) + "\\n").encode("ascii")

_write_exit(out_path, _run_m(n, q, adj, qs, qt, uniq_s, deque, heappop, heappush, heappushpop), fast_exit)
"""


def _dijk_dense(n, adj, s, prune, inf, _pop, _push, _pp, _heapify):
    dist = [inf] * n
    dist[s] = s
    aus = adj[s]
    if not aus:
        return dist
    h = []
    if len(aus) > 128:
        h_app = h.append
        for e in aus:
            nv = s + e
            v = nv & 32767
            if nv < dist[v]:
                dist[v] = nv
                if not prune or adj[v]:
                    h_app(nv)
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
                pending = -1
                for e in adj[u]:
                    nv = x + e
                    v = nv & 32767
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
                pending = -1
                for e in adj[u]:
                    nv = x + e
                    v = nv & 32767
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


def _run(data, n, m, q, nl, out_path, fast_exit, _write_exit):
    tbl = bytes.maketrans(b" \n", b",,")
    scanner = _json.make_scanner(_Ctx())
    end_data = len(data)
    while end_data > nl + 1 and data[end_data - 1] <= 32:
        end_data -= 1

    adj = [[] for _ in range(n)]
    adj_get = adj.__getitem__
    max_w = 0
    pos = nl + 1
    rem_e = m
    q_rem = None
    fallback = False

    try:
        while rem_e > 0:
            nxt = pos + 32768
            cend = end_data if nxt >= end_data else data.find(b"\n", nxt)
            if cend < 0 or cend > end_data:
                cend = end_data
            s_c = "[" + data[pos:cend].translate(tbl).decode() + "]"
            arr, end = scanner(s_c, 0)
            if end != len(s_c):
                raise ValueError
            pos = cend + 1
            take = rem_e * 3
            if len(arr) <= take:
                us = arr[0::3]
                ws = arr[2::3]
                mw = max(ws)
                if mw > max_w:
                    max_w = mw
                deque(
                    map(list.append, map(adj_get, us), map(sub, map(or_, map(lshift, ws, repeat(15)), arr[1::3]), us)),
                    maxlen=0,
                )
                rem_e -= len(us)
            else:
                us = arr[0:take:3]
                ws = arr[2:take:3]
                mw = max(ws)
                if mw > max_w:
                    max_w = mw
                deque(
                    map(
                        list.append,
                        map(adj_get, us),
                        map(sub, map(or_, map(lshift, ws, repeat(15)), arr[1:take:3]), us),
                    ),
                    maxlen=0,
                )
                rem_e = 0
                q_rem = arr[take:]
    except Exception:
        fallback = True

    if fallback:
        nums = list(map(int, data.split()))
        ee = 3 + 3 * m
        adj = [[] for _ in range(n)]
        us = nums[3:ee:3]
        ws = nums[5:ee:3]
        max_w = max(ws)
        deque(
            map(list.append, map(adj.__getitem__, us), map(sub, map(or_, map(lshift, ws, repeat(15)), nums[4:ee:3]), us)),
            maxlen=0,
        )
        qs = nums[ee::2]
        qt = nums[ee + 1 :: 2]
    else:
        if q > 5000 and pos < end_data:
            samp = data[pos : pos + 1024].splitlines()
            if len(samp) >= 16 and len(set(samp[:-1])) * 2 <= len(samp) - 1:
                q_lines = data[pos:end_data].splitlines()
                uniq_ql = dict.fromkeys(q_lines)
                if len(uniq_ql) <= 40:
                    head_pairs = list(zip(q_rem[0::2], q_rem[1::2])) if q_rem else []
                    line_to_pair = {}
                    uniq_pairs = set(head_pairs)
                    for ln in uniq_ql:
                        sp = ln.find(b" ")
                        pr = (int(ln[:sp]), int(ln[sp + 1 :]))
                        line_to_pair[ln] = pr
                        uniq_pairs.add(pr)
                    if len(uniq_pairs) <= 40 and n >= 1000:
                        exec(
                            _BIDIR_SRC,
                            {
                                "n": n,
                                "adj": adj,
                                "uniq_pairs": uniq_pairs,
                                "head_pairs": head_pairs,
                                "q_lines": q_lines,
                                "line_to_pair": line_to_pair,
                                "qs": None,
                                "qt": None,
                                "heappop": heappop,
                                "heappush": heappush,
                                "out_path": out_path,
                                "fast_exit": fast_exit,
                                "_write_exit": _write_exit,
                            },
                        )
                        return

        qs = q_rem[0::2] if q_rem else []
        qt = q_rem[1::2] if q_rem else []
        try:
            while pos < end_data:
                nxt = pos + 32768
                cend = end_data if nxt >= end_data else data.find(b"\n", nxt)
                if cend < 0 or cend > end_data:
                    cend = end_data
                if cend > pos:
                    s_c = "[" + data[pos:cend].translate(tbl).decode() + "]"
                    arr, end = scanner(s_c, 0)
                    if end != len(s_c):
                        raise ValueError
                    qs.extend(arr[0::2])
                    qt.extend(arr[1::2])
                pos = cend + 1
        except Exception:
            tail = list(map(int, data[pos:end_data].split()))
            qs.extend(tail[0::2])
            qt.extend(tail[1::2])

    uniq_s = set(qs)
    num_s = len(uniq_s)
    if num_s > 16:
        exec(
            _MANY_SRC,
            {
                "n": n,
                "q": q,
                "adj": adj,
                "qs": qs,
                "qt": qt,
                "uniq_s": uniq_s,
                "deque": deque,
                "heappop": heappop,
                "heappush": heappush,
                "heappushpop": heappushpop,
                "out_path": out_path,
                "fast_exit": fast_exit,
                "_write_exit": _write_exit,
            },
        )
        return

    if max_w <= 128:
        exec(
            _DIAL_SRC,
            {
                "n": n,
                "adj": adj,
                "max_w": max_w,
                "qs": qs,
                "qt": qt,
                "uniq_s": uniq_s,
                "out_path": out_path,
                "fast_exit": fast_exit,
                "_write_exit": _write_exit,
            },
        )
        return

    if n >= 1000 and q <= 5000:
        upairs = set(zip(qs, qt))
        if len(upairs) <= 32:
            exec(
                _BIDIR_SRC,
                {
                    "n": n,
                    "adj": adj,
                    "uniq_pairs": upairs,
                    "head_pairs": None,
                    "q_lines": None,
                    "line_to_pair": None,
                    "qs": qs,
                    "qt": qt,
                    "heappop": heappop,
                    "heappush": heappush,
                    "out_path": out_path,
                    "fast_exit": fast_exit,
                    "_write_exit": _write_exit,
                },
            )
            return

    inf_p = 1 << 75
    prune = adj.count([]) * 12 > n
    dists = [None] * n
    for s in uniq_s:
        dists[s] = _dijk_dense(n, adj, s, prune, inf_p, heappop, heappush, heappushpop, heapify)
    if num_s == 1:
        (s0,) = uniq_s
        vals = map(rshift, map(dists[s0].__getitem__, qt), repeat(15))
    else:
        vals = map(rshift, map(list.__getitem__, map(dists.__getitem__, qs), qt), repeat(15))
    out = ("\n".join(map(str, vals)).replace("1152921504606846976", "-1") + "\n").encode("ascii")
    _write_exit(out_path, out, fast_exit)


_run(data, n, m, q, nl, out_path, fast_exit, _write_exit)
