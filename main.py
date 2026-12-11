import os

# Cell codes after translation: open 0, wall 1, visited-from-S 2, visited-from-E 3.
_TRANS = bytes.maketrans(b".#SE", b"\x00\x01\x02\x03")
# Switch-to-plain recoding: S-visited merges into wall, E-visited reopens.
_SWITCH = bytes.maketrans(b"\x02\x03", b"\x01\x00")
# Bitset mask encoding: open/S/E -> '1', wall -> '0' for int(..., 2).
_BITS = bytes.maketrans(b".#SE", b"1011")


def solve(R, C, rows):
    # Flat grid, stride C+1: a wall column separates rows, wall rows cap top
    # and bottom, so all four neighbours of any open cell are in bounds.
    W = C + 1
    wall = b"#" * C
    joined = b"#".join([wall] + rows + [wall])
    s = joined.index(83)  # 'S'
    e = joined.index(69)  # 'E'
    if e in (s - 1, s + 1, s - W, s + W):
        return 1
    if (joined[s - 1] == 35 and joined[s + 1] == 35
            and joined[s - W] == 35 and joined[s + W] == 35):
        return -1
    if (joined[e - 1] == 35 and joined[e + 1] == 35
            and joined[e - W] == 35 and joined[e + W] == 35):
        return -1
    cells = R * C
    # Wall density from a strided sample (~4096 probes): dispatch below is
    # a heuristic, and an exact count costs a full scan on every case.
    step = max(1, len(joined) // 4096)
    sample = joined[::step]
    walls = sample.count(35) * len(joined) // len(sample) - (R + 2 * C + 1)
    # Corridor-like mazes (perfect/serpentine, dense random) have very long
    # paths: bitset BFS pays O(grid) big-int work per level, so the cell
    # loop wins there. Everywhere else bitset expansion is far cheaper.
    if (walls * 2 >= cells
            or (cells >= 4096 and walls * 100 >= 46 * cells)
            or (cells >= 6000 and walls * 100 >= 44 * cells)):
        return _solve_cells(joined, W, s, e)
    return _solve_bits(joined, W, s, e)


def _solve_bits(joined, W, s, e):
    # Bidirectional BFS with frontiers as Python int bitmasks: one level is
    # four shifts + masks in C, independent of frontier size. Bit position
    # of cell index i is N-1-i (int(bits, 2) parses row-major), so the
    # neighbours u+1/u-1/u+W/u-W are >>1/<<1/>>W/<<W. open_mask has 0 bits
    # at every wall including the separator column/rows, so shifted bits
    # landing on walls are cleared by the mask. Same strict-alternation
    # invariant as the cell version: when one side's new frontier touches
    # the other side's visited set, da + db is the exact shortest distance.
    N = len(joined)
    open_mask = int(joined.translate(_BITS), 2)
    fa = 1 << (N - 1 - s)
    fb = 1 << (N - 1 - e)
    va = fa
    vb = fb
    ua = open_mask ^ fa  # open cells not yet visited from S
    ub = open_mask ^ fb  # open cells not yet visited from E
    da = 0
    db = 0
    while fa and fb:
        da += 1
        exp = (fa >> 1) | (fa << 1) | (fa >> W) | (fa << W)
        if exp & vb:
            return da + db
        cand = exp & ua
        ua ^= cand
        va |= cand
        fa = cand
        if not fa:
            return -1
        db += 1
        exp = (fb >> 1) | (fb << 1) | (fb >> W) | (fb << W)
        if exp & va:
            return da + db
        cand = exp & ub
        ub ^= cand
        vb |= cand
        fb = cand
        if not fb:
            return -1
    return -1


def _solve_cells(joined, W, s, e):
    g = bytearray(joined).translate(_TRANS)
    fa = [s]
    fb = [e]
    da = 0
    db = 0
    # Bidirectional BFS, one full level per side in strict alternation.
    # Invariant: fa holds cells at distance da from S, fb cells at distance
    # db from E, and the two visited sets are disjoint. When expanding one
    # side meets a cell visited by the other, that cell is on the other
    # side's current frontier (anything deeper would have been met when it
    # was marked), so da + db is the exact shortest distance.
    while fa and fb:
        da += 1
        nxt = []
        ap = nxt.append
        for u in fa:
            nb = u - 1
            v = g[nb]
            if not v:
                g[nb] = 2
                ap(nb)
            elif v == 3:
                return da + db
            nb = u + 1
            v = g[nb]
            if not v:
                g[nb] = 2
                ap(nb)
            elif v == 3:
                return da + db
            nb = u - W
            v = g[nb]
            if not v:
                g[nb] = 2
                ap(nb)
            elif v == 3:
                return da + db
            nb = u + W
            v = g[nb]
            if not v:
                g[nb] = 2
                ap(nb)
            elif v == 3:
                return da + db
        fa = nxt
        if not fa:
            return -1
        db += 1
        nxt = []
        ap = nxt.append
        for u in fb:
            nb = u - 1
            v = g[nb]
            if not v:
                g[nb] = 3
                ap(nb)
            elif v == 2:
                return da + db
            nb = u + 1
            v = g[nb]
            if not v:
                g[nb] = 3
                ap(nb)
            elif v == 2:
                return da + db
            nb = u - W
            v = g[nb]
            if not v:
                g[nb] = 3
                ap(nb)
            elif v == 2:
                return da + db
            nb = u + W
            v = g[nb]
            if not v:
                g[nb] = 3
                ap(nb)
            elif v == 2:
                return da + db
        fb = nxt
        if not fb:
            return -1
        if da == 16 and len(fa) + len(fb) <= 12:
            # Corridor-like maze (perfect/serpentine): both frontiers stay
            # tiny, so bidirectional bookkeeping no longer pays. Continue as
            # plain BFS from the S frontier; E-side cells reopen, E itself is
            # restored so reaching it is detected at the level end.
            g = g.translate(_SWITCH)
            g[e] = 3
            frontier = fa
            d = da
            while frontier:
                d += 1
                nxt = []
                ap = nxt.append
                for u in frontier:
                    nb = u - 1
                    if g[nb] != 1:
                        g[nb] = 1
                        ap(nb)
                    nb = u + 1
                    if g[nb] != 1:
                        g[nb] = 1
                        ap(nb)
                    nb = u - W
                    if g[nb] != 1:
                        g[nb] = 1
                        ap(nb)
                    nb = u + W
                    if g[nb] != 1:
                        g[nb] = 1
                        ap(nb)
                if g[e] == 1:
                    return d
                frontier = nxt
            return -1
    return -1


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(indir)[0]
    with open(os.path.join(indir, name), "rb") as f:
        tok = f.read().split()
    t = int(tok[0])
    i = 1
    out = []
    for _ in range(t):
        r = int(tok[i])
        c = int(tok[i + 1])
        rows = tok[i + 2:i + 2 + r]
        i += 2 + r
        out.append(str(solve(r, c, rows)))
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(outdir, stem + ".out"), "w") as f:
        f.write("\n".join(out) + "\n")


main()
