import os
import sys

# '#' -> '0', every other byte -> '1': a translated maze reads directly
# as a binary number with one bit per cell.
_BITS = bytes(48 if i == 35 else 49 for i in range(256))
# '#' -> 0 (wall), every other byte -> 1 (open), for the cell-by-cell path.
_CELLS = bytes(0 if i == 35 else 1 for i in range(256))


def _corridor_answer(blob, w, s_pos, e_pos):
    """Bidirectional BFS over individual cells.

    Used for corridor mazes (serpentine/spiral), where the frontier is a
    single cell and bit-parallel levels would shift the whole grid mask
    once per step. State per cell: 0 wall, 1 open, 2 reached from S,
    3 reached from E. A wall row padded above and below, plus the '#'
    separator after every row in blob, keeps every neighbour offset
    inside the array. Levels alternate between the sides, so the sums
    ds+de checked on each meeting run 1, 2, 3, ... and the first
    meeting is the shortest distance.
    """
    state = bytearray(b"\x00" * w + blob.translate(_CELLS) + b"\x00" * w)
    s = s_pos + w
    e = e_pos + w
    state[s] = 2
    state[e] = 3
    qs = [s]
    qe = [e]
    hs = he = 0
    ds = de = 0
    while True:
        ds += 1
        end = len(qs)
        while hs < end:
            p = qs[hs]
            hs += 1
            q = p - 1
            v = state[q]
            if v == 1:
                state[q] = 2
                qs.append(q)
            elif v == 3:
                return ds + de
            q = p + 1
            v = state[q]
            if v == 1:
                state[q] = 2
                qs.append(q)
            elif v == 3:
                return ds + de
            q = p - w
            v = state[q]
            if v == 1:
                state[q] = 2
                qs.append(q)
            elif v == 3:
                return ds + de
            q = p + w
            v = state[q]
            if v == 1:
                state[q] = 2
                qs.append(q)
            elif v == 3:
                return ds + de
        if hs >= len(qs):
            return -1
        de += 1
        end = len(qe)
        while he < end:
            p = qe[he]
            he += 1
            q = p - 1
            v = state[q]
            if v == 1:
                state[q] = 3
                qe.append(q)
            elif v == 2:
                return ds + de
            q = p + 1
            v = state[q]
            if v == 1:
                state[q] = 3
                qe.append(q)
            elif v == 2:
                return ds + de
            q = p - w
            v = state[q]
            if v == 1:
                state[q] = 3
                qe.append(q)
            elif v == 2:
                return ds + de
            q = p + w
            v = state[q]
            if v == 1:
                state[q] = 3
                qe.append(q)
            elif v == 2:
                return ds + de
        if he >= len(qe):
            return -1


def solve(data):
    toks = data.split()
    if not toks:
        return b""
    t = int(toks[0])
    idx = 1
    out = []
    for _ in range(t):
        r = int(toks[idx])
        c = int(toks[idx + 1])
        idx += 2
        rows = toks[idx:idx + r]
        idx += r
        w = c + 1
        # Joining with '#' puts one wall bit after every row. That padding
        # bit absorbs left/right shifts at the row edges, so a step can
        # never wrap into the neighbouring row. The trailing '#' gives
        # the last row its padding bit too, making the blob exactly
        # r*w characters: character p is bit (r*w - 1 - p).
        blob = b"#".join(rows) + b"#"
        open_mask = int(blob.translate(_BITS), 2)
        s_pos = blob.find(83)  # 'S'
        e_pos = blob.find(69)  # 'E'
        # Branch cells (3+ open neighbours), counted bit-parallel in one
        # pass. A maze with almost none is a pure corridor: its frontier
        # stays one cell wide for thousands of levels, and walking the
        # cells beats shifting the whole mask per level. Every other
        # shape (open, random walls, rooms, perfect/braided) has
        # hundreds of branch cells and a wide frontier.
        a = open_mask << 1
        b = open_mask >> 1
        u = open_mask << w
        d = open_mask >> w
        branches = open_mask & ((a & b & (u | d)) | (u & d & (a | b)))
        if branches.bit_count() <= 8:
            out.append(str(_corridor_answer(blob, w, s_pos, e_pos)))
            continue
        n = r * w
        fs = 1 << (n - 1 - s_pos)
        fe = 1 << (n - 1 - e_pos)
        # avail_x = open cells side x has not reached yet. A new frontier
        # meeting the other side is frontier & ~avail_other, since the
        # frontier itself only holds open cells.
        avail_s = open_mask ^ fs
        avail_e = open_mask ^ fe
        ds = 0
        de = 0
        ans = -1
        # Bidirectional BFS, one level from each side in turn, expanding
        # the whole frontier with four shifts of the grid mask. The sums
        # ds+de checked after each expansion run 1, 2, 3, ... so the
        # first meeting is exactly the shortest distance; an empty
        # frontier means that side's whole component was searched
        # without meeting the other side (the pocket case ends in a
        # few levels from the pocket side).
        while True:
            fs = ((fs << 1) | (fs >> 1) | (fs << w) | (fs >> w)) & avail_s
            ds += 1
            if not fs:
                break
            if fs & ~avail_e:
                ans = ds + de
                break
            avail_s ^= fs
            fe = ((fe << 1) | (fe >> 1) | (fe << w) | (fe >> w)) & avail_e
            de += 1
            if not fe:
                break
            if fe & ~avail_s:
                ans = ds + de
                break
            avail_e ^= fe
        out.append(str(ans))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = None
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        result = solve(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "wb") as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
