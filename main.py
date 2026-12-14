import os
import sys

# '#' -> '0', every other byte -> '1': translating a maze to a binary
# string lets int(..., 2) build the open-cell bitmask in C.
TAB = bytes(48 if i == 35 else 49 for i in range(256))


def solve_bit(data, stride):
    """Bit-parallel BFS: one bit per cell, expand the whole frontier
    with four big-int shifts per distance level."""
    n = len(data)
    unvisited = int(data.translate(TAB), 2)
    frontier = 1 << (n - 1 - data.find(83))  # S
    target = 1 << (n - 1 - data.find(69))  # E
    unvisited ^= frontier
    d = 0
    while True:
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << stride)
            | (frontier >> stride)
        ) & unvisited
        d += 1
        if frontier & target:
            return d
        if not frontier:
            return -1
        unvisited ^= frontier


def solve_bfs(data, stride):
    """Plain queue BFS on a wall-padded bytearray. Better than the
    bit-parallel form when walls are dense and the path winds a lot
    (many levels, few open cells)."""
    pad = b"#" * stride
    grid = bytearray(pad + data + pad)
    start = grid.find(83)
    goal = grid.find(69)
    grid[start] = 35
    queue = [start]
    head = 0
    d = 0
    append = queue.append
    while head < len(queue):
        for _ in range(len(queue) - head):
            i = queue[head]
            head += 1
            if i == goal:
                return d
            j = i - 1
            if grid[j] != 35:
                grid[j] = 35
                append(j)
            j = i + 1
            if grid[j] != 35:
                grid[j] = 35
                append(j)
            j = i - stride
            if grid[j] != 35:
                grid[j] = 35
                append(j)
            j = i + stride
            if grid[j] != 35:
                grid[j] = 35
                append(j)
        d += 1
    return -1


def solve(raw):
    tokens = raw.split()
    if not tokens:
        return ""
    t = int(tokens[0])
    pos = 1
    out = []
    append = out.append
    for _ in range(t):
        r = int(tokens[pos])
        c = int(tokens[pos + 1])
        pos += 2
        # '#' separators make stride c+1 and block left/right wrap.
        data = b"#".join(tokens[pos:pos + r])
        pos += r
        stride = c + 1
        if data.count(35) * 20 > len(data) * 7:  # walls over 35%
            append(str(solve_bfs(data, stride)))
        else:
            append(str(solve_bit(data, stride)))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            raw = fh.read()
        result = solve(raw)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        try:
            fh = open(os.path.join(out_dir, out_name), "w")
        except OSError:
            os.makedirs(out_dir, exist_ok=True)
            fh = open(os.path.join(out_dir, out_name), "w")
        with fh:
            fh.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
