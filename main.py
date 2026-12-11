import os

# Cell codes after translation: open 0, wall 1, visited-from-S 2, visited-from-E 3.
_TRANS = bytes.maketrans(b".#SE", b"\x00\x01\x02\x03")
# Switch-to-plain recoding: S-visited merges into wall, E-visited reopens.
_SWITCH = bytes.maketrans(b"\x02\x03", b"\x01\x00")


def solve(R, C, rows):
    # Flat grid, stride C+1: a wall column separates rows, wall rows cap top
    # and bottom, so all four neighbours of any open cell are in bounds.
    W = C + 1
    wall = b"\x01" * C
    g = bytearray(b"\x01".join([wall] + rows + [wall])).translate(_TRANS)
    s = g.index(2)
    e = g.index(3)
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
