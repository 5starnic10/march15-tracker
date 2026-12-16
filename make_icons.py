"""Generate app icons (terracotta square + cream checkmark) with stdlib only."""
import struct, zlib, math, os

BG = (200, 85, 61)
FG = (246, 241, 234)

def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def render(size):
    # checkmark in unit coords, kept inside maskable safe zone (center 60%)
    pts = [(0.30, 0.52), (0.44, 0.66), (0.71, 0.36)]
    half = 0.055
    ss = 3
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            cov = 0
            for sy in range(ss):
                for sx in range(ss):
                    u = (x + (sx + .5) / ss) / size
                    v = (y + (sy + .5) / ss) / size
                    d = min(seg_dist(u, v, *pts[0], *pts[1]), seg_dist(u, v, *pts[1], *pts[2]))
                    if d <= half:
                        cov += 1
            a = cov / (ss * ss)
            row += bytes(round(BG[i] * (1 - a) + FG[i] * a) for i in range(3))
        rows.append(bytes(row))
    raw = b''.join(rows)
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

here = os.path.dirname(os.path.abspath(__file__))
for s in (180, 192, 512):
    with open(os.path.join(here, f'icon-{s}.png'), 'wb') as f:
        f.write(render(s))
    print('wrote', s)
