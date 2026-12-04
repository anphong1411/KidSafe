"""Minimal pure-Python ISO/IEC 18004 QR Code SVG generator (Byte mode, ECC-M)."""
import base64

# (version, total_data_codewords_M, ec_codewords_per_block_M, num_blocks_g1, data_per_g1, num_blocks_g2, data_per_g2, align_centers)
_VERSIONS = [
    (1, 16, 10, 1, 16, 0, 0, ()),
    (2, 28, 16, 1, 28, 0, 0, (6, 18)),
    (3, 44, 26, 1, 44, 0, 0, (6, 22)),
    (4, 64, 18, 2, 32, 0, 0, (6, 26)),
    (5, 86, 24, 2, 43, 0, 0, (6, 30)),
    (6, 108, 16, 4, 27, 0, 0, (6, 34)),
    (7, 124, 18, 4, 31, 0, 0, (6, 22, 38)),
    (8, 154, 22, 2, 38, 2, 39, (6, 24, 42)),
    (9, 182, 22, 3, 36, 2, 37, (6, 26, 46)),
]

_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    return 0 if a == 0 or b == 0 else _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_gen(degree: int) -> list[int]:
    poly = [1]
    for i in range(degree):
        nxt = [0] * (len(poly) + 1)
        root = _GF_EXP[i]
        for j, coef in enumerate(poly):
            nxt[j] ^= coef
            nxt[j + 1] ^= _gf_mul(coef, root)
        poly = nxt
    return poly


def _rs_encode(data: list[int], ec_len: int) -> list[int]:
    gen = _rs_gen(ec_len)
    buf = [*data, *([0] * ec_len)]
    for i in range(len(data)):
        coef = buf[i]
        if coef != 0:
            for j in range(1, len(gen)):
                buf[i + j] ^= _gf_mul(gen[j], coef)
    return buf[len(data):]


def _select_version(byte_len: int):
    for spec in _VERSIONS:
        ver, data_cw = spec[0], spec[1]
        header_bits = 4 + (8 if ver < 10 else 16)
        if header_bits + byte_len * 8 <= data_cw * 8:
            return spec
    raise ValueError("Payload too long for QR version 1-9")


def _encode_codewords(payload: bytes) -> tuple[tuple, list[int]]:
    spec = _select_version(len(payload))
    ver, data_cw, ec_cw, g1_cnt, g1_len, g2_cnt, g2_len, _ = spec
    bits: list[int] = []

    def push(val: int, width: int):
        for shift in range(width - 1, -1, -1):
            bits.append((val >> shift) & 1)

    push(0b0100, 4)  # Byte mode
    push(len(payload), 8 if ver < 10 else 16)
    for b in payload:
        push(b, 8)
    cap = data_cw * 8
    push(0, min(4, cap - len(bits)))
    while len(bits) % 8:
        bits.append(0)
    codewords = [
        sum(bits[i + k] << (7 - k) for k in range(8))
        for i in range(0, len(bits), 8)
    ]
    pad = (0xEC, 0x11)
    while len(codewords) < data_cw:
        codewords.append(pad[(len(codewords) - (len(bits) // 8)) % 2])

    blocks: list[list[int]] = []
    ecs: list[list[int]] = []
    pos = 0
    for cnt, length in ((g1_cnt, g1_len), (g2_cnt, g2_len)):
        for _ in range(cnt):
            blk = codewords[pos:pos + length]
            pos += length
            blocks.append(blk)
            ecs.append(_rs_encode(blk, ec_cw))

    out: list[int] = []
    max_data = max(len(b) for b in blocks)
    for col in range(max_data):
        for blk in blocks:
            if col < len(blk):
                out.append(blk[col])
    for col in range(ec_cw):
        for ec in ecs:
            out.append(ec[col])
    return spec, out


def _draw_finder(grid, reserved, r0: int, c0: int):
    size = len(grid)
    for dr in range(-1, 8):
        for dc in range(-1, 8):
            r, c = r0 + dr, c0 + dc
            if 0 <= r < size and 0 <= c < size:
                reserved[r][c] = True
                if 0 <= dr <= 6 and 0 <= dc <= 6:
                    on = dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4)
                    grid[r][c] = 1 if on else 0


def _draw_alignment(grid, reserved, cr: int, cc: int):
    for dr in range(-2, 3):
        for dc in range(-2, 3):
            r, c = cr + dr, cc + dc
            reserved[r][c] = True
            grid[r][c] = 1 if (abs(dr) == 2 or abs(dc) == 2 or (dr == 0 and dc == 0)) else 0


def _version_bits(ver: int) -> int:
    val = ver << 12
    for i in range(5, -1, -1):
        if val & (1 << (i + 12)):
            val ^= 0x1F25 << i
    return (ver << 12) | val


def _format_bits(mask: int) -> int:
    # ECC M = 00
    data = mask
    val = data << 10
    for i in range(4, -1, -1):
        if val & (1 << (i + 10)):
            val ^= 0x537 << i
    return ((data << 10) | val) ^ 0x5412


def _apply_format(grid, mask: int):
    size = len(grid)
    bits = _format_bits(mask)
    copy1 = (
        (0, 8), (1, 8), (2, 8), (3, 8), (4, 8), (5, 8), (7, 8), (8, 8),
        (8, 7), (8, 5), (8, 4), (8, 3), (8, 2), (8, 1), (8, 0),
    )
    copy2 = (
        (8, size - 1), (8, size - 2), (8, size - 3), (8, size - 4),
        (8, size - 5), (8, size - 6), (8, size - 7), (8, size - 8),
        (size - 7, 8), (size - 6, 8), (size - 5, 8), (size - 4, 8),
        (size - 3, 8), (size - 2, 8), (size - 1, 8),
    )
    for b in range(15):
        bit = (bits >> b) & 1
        r1, c1 = copy1[b]
        r2, c2 = copy2[b]
        grid[r1][c1] = bit
        grid[r2][c2] = bit


def _penalty(grid) -> int:
    size = len(grid)
    score = 0
    for r in range(size):
        run_c = grid[r][0]
        run_len = 1
        for c in range(1, size):
            if grid[r][c] == run_c:
                run_len += 1
            else:
                if run_len >= 5:
                    score += 3 + (run_len - 5)
                run_c = grid[r][c]
                run_len = 1
        if run_len >= 5:
            score += 3 + (run_len - 5)
    for c in range(size):
        run_c = grid[0][c]
        run_len = 1
        for r in range(1, size):
            if grid[r][c] == run_c:
                run_len += 1
            else:
                if run_len >= 5:
                    score += 3 + (run_len - 5)
                run_c = grid[r][c]
                run_len = 1
        if run_len >= 5:
            score += 3 + (run_len - 5)
    for r in range(size - 1):
        for c in range(size - 1):
            v = grid[r][c]
            if grid[r][c + 1] == v and grid[r + 1][c] == v and grid[r + 1][c + 1] == v:
                score += 3
    dark = sum(sum(row) for row in grid)
    pct = (dark * 100) // (size * size)
    score += min(abs(pct - 50) // 5, 10) * 10
    return score


def qr_matrix(text: str) -> list[list[int]]:
    spec, codewords = _encode_codewords(text.encode("utf-8"))
    ver, _, _, _, _, _, _, centers = spec
    size = ver * 4 + 17
    base = [[0] * size for _ in range(size)]
    reserved = [[False] * size for _ in range(size)]

    _draw_finder(base, reserved, 0, 0)
    _draw_finder(base, reserved, 0, size - 7)
    _draw_finder(base, reserved, size - 7, 0)

    for i in range(8, size - 8):
        reserved[6][i] = reserved[i][6] = True
        base[6][i] = base[i][6] = 1 if i % 2 == 0 else 0

    for cr in centers:
        for cc in centers:
            if not reserved[cr][cc]:
                _draw_alignment(base, reserved, cr, cc)

    reserved[size - 8][8] = True
    base[size - 8][8] = 1

    for i in range(9):
        if i != 6:
            reserved[8][i] = reserved[i][8] = True
    for i in range(8):
        reserved[8][size - 1 - i] = True
    for i in range(7):
        reserved[size - 1 - i][8] = True

    if ver >= 7:
        vbits = _version_bits(ver)
        for i in range(18):
            bit = (vbits >> i) & 1
            r, c = i // 3, size - 11 + (i % 3)
            reserved[r][c] = reserved[c][r] = True
            base[r][c] = base[c][r] = bit

    bit_stream = [(cw >> s) & 1 for cw in codewords for s in range(7, -1, -1)]
    bit_idx = 0
    up = True
    c = size - 1
    while c > 0:
        if c == 6:
            c -= 1
        rows = range(size - 1, -1, -1) if up else range(size)
        for r in rows:
            for dc in (0, -1):
                cc = c + dc
                if not reserved[r][cc] and bit_idx < len(bit_stream):
                    base[r][cc] = bit_stream[bit_idx]
                    bit_idx += 1
        up = not up
        c -= 2

    mask_fns = (
        lambda r, c: (r + c) % 2 == 0,
        lambda r, c: r % 2 == 0,
        lambda r, c: c % 3 == 0,
        lambda r, c: (r + c) % 3 == 0,
        lambda r, c: (r // 2 + c // 3) % 2 == 0,
        lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
        lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
        lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
    )

    best_grid = None
    best_score = 10**9
    for mask_id, fn in enumerate(mask_fns):
        cand = [row[:] for row in base]
        for r in range(size):
            for c in range(size):
                if not reserved[r][c] and fn(r, c):
                    cand[r][c] ^= 1
        _apply_format(cand, mask_id)
        sc = _penalty(cand)
        if sc < best_score:
            best_score = sc
            best_grid = cand
    return best_grid  # type: ignore[return-value]


def qr_svg_data_uri(text: str, *, scale: int = 6, border: int = 4) -> str:
    """Return a CSP-safe data:image/svg+xml;base64 URI for a QR code."""
    matrix = qr_matrix(text)
    size = len(matrix)
    dim = (size + border * 2) * scale
    paths = []
    for r, row in enumerate(matrix):
        for c, bit in enumerate(row):
            if bit:
                paths.append(f"M{(c + border) * scale},{(r + border) * scale}h{scale}v{scale}h-{scale}z")
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {dim} {dim}" width="{dim}" height="{dim}" shape-rendering="crispEdges">'
        f'<rect width="{dim}" height="{dim}" fill="#fffefa"/>'
        f'<path fill="#1f1b16" d="{"".join(paths)}"/>'
        f"</svg>"
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("ascii")).decode("ascii")

