import gc, _json
from _collections import deque
from _heapq import heapify, heappop, heappush, heappushpop
from _operator import add, lshift, rshift, sub
from itertools import repeat

gc.disable()


class _C:
    strict = True
    object_hook = object_pairs_hook = parse_constant = parse_object = parse_array = parse_string = None
    parse_float = float
    parse_int = int
    memo = {}


_DIAL = """
def _dial(n, adj, mw, us, qs, qt):
 bs = 4
 while bs <= mw: bs <<= 1
 bm = bs - 1
 bits = [1 << i for i in range(bs)]
 dists = [None] * n
 for s in us:
  dist = [4611686018427387904] * n
  dist[s] = 0
  if not adj[s]:
   dists[s] = dist
   continue
  bks = [[] for _ in range(bs)]
  bks[0].append(s)
  ne = 1
  cd = 0
  while ne:
   ix = cd & bm
   b0 = bks[ix]
   if not b0:
    hi = ne >> ix
    cd += (hi & -hi).bit_length() - 1 if hi else (bs - ix) + (ne & -ne).bit_length() - 1
    ix = cd & bm
    b0 = bks[ix]
   p0, a0 = b0.pop, b0.append
   i1, i2 = (ix + 1) & bm, (ix + 2) & bm
   b1, b2 = bks[i1], bks[i2]
   a1, a2 = b1.append, b2.append
   d1, d2 = cd + 1, cd + 2
   while b0:
    u = p0()
    if cd != dist[u]: continue
    t0 = 32768 - u; t1 = 65536 - u; t2 = 98304 - u
    for e in adj[u]:
     if e < t0:
      v = e + u
      if cd < dist[v]: dist[v] = cd; a0(v)
     elif e < t1:
      v = e - t0
      if d1 < dist[v]: dist[v] = d1; a1(v)
     elif e < t2:
      v = e - t1
      if d2 < dist[v]: dist[v] = d2; a2(v)
     else:
      ev = e + u; v = ev & 32767; nd = cd + (ev >> 15)
      if nd < dist[v]:
       dist[v] = nd; bi = nd & bm; tb = bks[bi]
       if not tb: ne |= bits[bi]
       tb.append(v)
   if b1: ne |= bits[i1]
   if b2: ne |= bits[i2]
   ne ^= bits[ix]
   cd += 1
  dists[s] = dist
 if len(us) == 1:
  (s0,) = us
  vals = map(dists[s0].__getitem__, qt)
 else:
  vals = map(list.__getitem__, map(dists.__getitem__, qs), qt)
 return ("\\n".join(map(str, vals)) + "\\n").encode("ascii").replace(b"4611686018427387904", b"-1")
_w(op, _dial(n, adj, mw, us, qs, qt), fe)
"""

_BIDIR = """
def _bidir(n, adj, ups, hp, ql, l2p, qs, qt, _pop, _push):
 rev = [[] for _ in range(n)]
 for u, au in enumerate(adj):
  if au:
   for e in au:
    ev = e + u; v = ev & 32767
    rev[v].append((ev - v) + u - v)
 inf = 1 << 60
 res = {}
 for s, t in ups:
  if s == t: res[(s, t)] = b"0"; continue
  if not adj[s] or not rev[t]: res[(s, t)] = b"-1"; continue
  df = {s: 0}; db = {t: 0}; fg, bg = df.get, db.get
  hf = [s]; hb = [t]; best = inf
  while hf and hb:
   if (hf[0] >> 15) + (hb[0] >> 15) >= best: break
   if len(hf) <= len(hb):
    x = _pop(hf); u = x & 32767
    if (x >> 15) != df[u]: continue
    for e in adj[u]:
     nv = x + e; v = nv & 32767; nd = nv >> 15
     if nd < fg(v, inf):
      df[v] = nd; _push(hf, nv); bv = bg(v)
      if bv is not None and nd + bv < best: best = nd + bv
   else:
    x = _pop(hb); u = x & 32767
    if (x >> 15) != db[u]: continue
    for e in rev[u]:
     nv = x + e; v = nv & 32767; nd = nv >> 15
     if nd < bg(v, inf):
      db[v] = nd; _push(hb, nv); fv = fg(v)
      if fv is not None and nd + fv < best: best = nd + fv
  res[(s, t)] = b"-1" if best == inf else str(best).encode("ascii")
 if ql is not None:
  la = {ln: res[pr] for ln, pr in l2p.items()}
  ps = [res[pr] for pr in hp] if hp else []
  ps.extend(map(la.__getitem__, ql))
  return b"\\n".join(ps) + b"\\n"
 return b"\\n".join(map(res.__getitem__, zip(qs, qt))) + b"\\n"
_w(op, _bidir(n, adj, ups, hp, ql, l2p, qs, qt, heappop, heappush), fe)
"""

_MANY = """
def _many(n, q, adj, qs, qt, us, deque, _pop, _push, _pp):
 ib = {s: [] for s in us}; tb = {s: [] for s in us}
 deque(map(list.append, map(ib.__getitem__, qs), range(q)), maxlen=0)
 deque(map(list.append, map(tb.__getitem__, qs), qt), maxlen=0)
 inf = 1 << 70
 ans = ["-1"] * q
 dist = [inf] * n
 for s in us:
  tl = tb[s]
  if not adj[s]:
   for qi, t in zip(ib[s], tl):
    if t == s: ans[qi] = "0"
   continue
  if len(tl) <= 64:
   tg = set(tl); tg.discard(s)
   if not tg:
    for qi, t in zip(ib[s], tl):
     if t == s: ans[qi] = "0"
    continue
   rem = len(tg)
  else:
   tg = None; rem = -1
  dist[s] = s; td = [s]; ta = td.append; h = []; x = s
  while True:
   u = x & 32767
   if x == dist[u]:
    if rem > 0 and u in tg:
     rem -= 1
     if rem == 0: break
    nxt = None
    for e in adj[u]:
     nv = x + e; v = nv & 32767; old = dist[v]
     if nv < old:
      if old == inf: ta(v)
      dist[v] = nv
      if nxt is None: nxt = nv
      else: _push(h, nv)
    if nxt is not None: x = _pp(h, nxt); continue
   if not h: break
   x = _pop(h)
  if len(tl) <= 64:
   for qi, t in zip(ib[s], tl):
    dt = dist[t]
    if dt < inf: ans[qi] = str(dt >> 15)
  else:
   sa = {t: "-1" if dist[t] == inf else str(dist[t] >> 15) for t in set(tl)}
   deque(map(ans.__setitem__, ib[s], map(sa.__getitem__, tl)), maxlen=0)
  for v in td: dist[v] = inf
 return ("\\n".join(ans) + "\\n").encode("ascii")
_w(op, _many(n, q, adj, qs, qt, us, deque, heappop, heappush, heappushpop), fe)
"""


def _dijk(n, adj, s, prune, inf, _pop, _push, _pp, _heapify):
    dist = [inf] * n
    dist.append(None)
    dist[s] = s
    aus = adj[s]
    if not aus:
        return dist
    h = [inf]
    if len(aus) > 128:
        ha = h.append
        for e in aus:
            nv = s + e
            v = nv & 32767
            if nv < dist[v]:
                dist[v] = nv
                if not prune or adj[v]:
                    ha(nv)
        if len(h) == 1:
            return dist
        _heapify(h)
        x = _pop(h)
    else:
        x = s
    if prune:
        while True:
            u = x & 32767
            if x == dist[u]:
                nxt = None
                for e in adj[u]:
                    nv = x + e
                    v = nv & 32767
                    if nv < dist[v]:
                        dist[v] = nv
                        if adj[v]:
                            if nxt is None:
                                nxt = nv
                            else:
                                _push(h, nv)
                if nxt is not None:
                    x = _pp(h, nxt)
                    continue
            elif u == n:
                break
            x = _pop(h)
    else:
        while True:
            u = x & 32767
            if x == dist[u]:
                nxt = None
                for e in adj[u]:
                    nv = x + e
                    v = nv & 32767
                    if nv < dist[v]:
                        dist[v] = nv
                        if nxt is None:
                            nxt = nv
                        else:
                            _push(h, nv)
                if nxt is not None:
                    x = _pp(h, nxt)
                    continue
            elif u == n:
                break
            x = _pop(h)
    return dist


def _run(d, n, m, q, nl, op, fe, _w):
    tbl = bytes.maketrans(b" \n", b",,")
    sc = _json.make_scanner(_C())
    ed = len(d)
    while ed > nl + 1 and d[ed - 1] <= 32:
        ed -= 1
    adj = [[] for _ in range(n)]
    ag = adj.__getitem__
    mw = 0
    pos = nl + 1
    rem = m
    qr = None
    fb = False
    r15 = repeat(15)
    try:
        while rem > 0:
            nx = pos + 32768
            ce = ed if nx >= ed else d.find(b"\n", nx)
            if ce < 0 or ce > ed:
                ce = ed
            s_c = "[" + d[pos:ce].translate(tbl).decode() + "]"
            arr, end = sc(s_c, 0)
            if end != len(s_c):
                raise ValueError
            pos = ce + 1
            tk = rem * 3
            if len(arr) > tk:
                qr = arr[tk:]
                arr = arr[:tk]
            us = arr[0::3]
            ws = arr[2::3]
            if mw <= 128:
                cm = max(ws)
                if cm > mw:
                    mw = cm
            deque(map(list.append, map(ag, us), map(sub, map(add, map(lshift, ws, r15), arr[1::3]), us)), maxlen=0)
            rem -= len(us)
    except Exception:
        fb = True

    if fb:
        nums = list(map(int, d.split()))
        ee = 3 + 3 * m
        adj = [[] for _ in range(n)]
        us = nums[3:ee:3]
        ws = nums[5:ee:3]
        mw = max(ws)
        deque(map(list.append, map(adj.__getitem__, us), map(sub, map(add, map(lshift, ws, r15), nums[4:ee:3]), us)), maxlen=0)
        qs = nums[ee::2]
        qt = nums[ee + 1 :: 2]
    else:
        if q > 5000 and pos < ed:
            sp = d[pos : pos + 1024].splitlines()
            if len(sp) >= 16 and len(set(sp[:-1])) * 2 <= len(sp) - 1:
                ql = d[pos:ed].splitlines()
                uql = dict.fromkeys(ql)
                if len(uql) <= 40:
                    hp = list(zip(qr[0::2], qr[1::2])) if qr else []
                    l2p, ups = {}, set(hp)
                    for ln in uql:
                        k = ln.find(b" ")
                        pr = (int(ln[:k]), int(ln[k + 1 :]))
                        l2p[ln] = pr
                        ups.add(pr)
                    if len(ups) <= 40 and n >= 1000:
                        exec(_BIDIR, {"n": n, "adj": adj, "ups": ups, "hp": hp, "ql": ql, "l2p": l2p, "qs": None, "qt": None, "heappop": heappop, "heappush": heappush, "op": op, "fe": fe, "_w": _w})
                        return
        qs = qr[0::2] if qr else []
        qt = qr[1::2] if qr else []
        try:
            while pos < ed:
                nx = pos + 32768
                ce = ed if nx >= ed else d.find(b"\n", nx)
                if ce < 0 or ce > ed:
                    ce = ed
                if ce > pos:
                    s_c = "[" + d[pos:ce].translate(tbl).decode() + "]"
                    arr, end = sc(s_c, 0)
                    if end != len(s_c):
                        raise ValueError
                    qs.extend(arr[0::2])
                    qt.extend(arr[1::2])
                pos = ce + 1
        except Exception:
            tl = list(map(int, d[pos:ed].split()))
            qs.extend(tl[0::2])
            qt.extend(tl[1::2])

    us = set(qs)
    ns = len(us)
    if ns > 16:
        exec(_MANY, {"n": n, "q": q, "adj": adj, "qs": qs, "qt": qt, "us": us, "deque": deque, "heappop": heappop, "heappush": heappush, "heappushpop": heappushpop, "op": op, "fe": fe, "_w": _w})
        return
    if mw <= 128:
        exec(_DIAL, {"n": n, "adj": adj, "mw": mw, "qs": qs, "qt": qt, "us": us, "op": op, "fe": fe, "_w": _w})
        return
    if n >= 1000 and q <= 5000:
        ups = set(zip(qs, qt))
        if len(ups) <= 32:
            exec(_BIDIR, {"n": n, "adj": adj, "ups": ups, "hp": None, "ql": None, "l2p": None, "qs": qs, "qt": qt, "heappop": heappop, "heappush": heappush, "op": op, "fe": fe, "_w": _w})
            return

    inf = (1 << 70) | n
    prune = adj.count([]) * 12 > n
    dists = [None] * n
    if ns == 1:
        (s0,) = us
        dists[s0] = _dijk(n, adj, s0, prune, inf, heappop, heappush, heappushpop, heapify)
        vals = map(rshift, map(dists[s0].__getitem__, qt), r15)
    else:
        roots = {}
        for s in us:
            cur, acc, pref = s, 0, {s: 0}
            while len(adj[cur]) == 1:
                ev = adj[cur][0] + cur
                v = ev & 32767
                if v in pref:
                    dd = [inf] * n
                    for k, pv in pref.items():
                        dd[k] = pv << 15
                    dists[s] = dd
                    cur = -1
                    break
                acc += ev >> 15
                cur = v
                pref[cur] = acc
            if cur >= 0:
                roots.setdefault(cur, []).append((s, acc, pref))
        for cur, grp in roots.items():
            if len(grp) == 1:
                s = grp[0][0]
                dists[s] = _dijk(n, adj, s, prune, inf, heappop, heappush, heappushpop, heapify)
            else:
                dc = _dijk(n, adj, cur, prune, inf, heappop, heappush, heappushpop, heapify)
                for s, acc, pref in grp:
                    if s == cur:
                        dists[s] = dc
                    else:
                        acs = acc << 15
                        dd = [inf if x == inf else x + acs for x in dc[:n]]
                        for k, pv in pref.items():
                            dd[k] = pv << 15
                        dists[s] = dd
        vals = map(rshift, map(list.__getitem__, map(dists.__getitem__, qs), qt), r15)
    out = ("\n".join(map(str, vals)) + "\n").encode("ascii").replace(b"36028797018963968", b"-1")
    _w(op, out, fe)


_run(d, n, m, q, nl, op, fe, _w)
