"""Generates the toolbar icons (grey = idle, green = counting). No dependencies.

VERSION MARK: a small amber dot in the lower-right corner so you can tell at a glance
that the extension is the newer build. It is only changed when you ask for a new
mark, not on every release. To change it, edit MARK below and run:  python3 tools/make_icons.py

  ''       no mark (the original icon, used up to 1.4.x)
  'dot'    amber dot, lower right            <- current (1.5.0)
  'dot-tr' amber dot, upper right
  'bar'    amber bar along the bottom
"""
import math, os, struct, zlib

MARK = 'dot'
MARK_COLOR = (251, 191, 36)
WHITE = (255, 255, 255)

def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def mark_color(u, v):
    if MARK in ('dot', 'dot-tr'):
        cy = .74 if MARK == 'dot' else .26
        d = math.hypot(u - .74, v - cy)
        if d <= .115: return MARK_COLOR
        if d <= .16: return WHITE
    elif MARK == 'bar':
        if .80 <= v <= .90 and .30 <= u <= .70: return MARK_COLOR
        if .77 <= v <= .93 and .27 <= u <= .73: return WHITE
    return None

def sample(u, v, base):
    r = math.hypot(u - .5, v - .5)
    if r > .47:
        return None
    m = mark_color(u, v)
    if m:
        return m
    ring = abs(r - .33) < .035
    hands = (seg_dist(u, v, .5, .5, .5, .26) < .05 or seg_dist(u, v, .5, .5, .66, .5) < .05)
    return WHITE if (ring or hands) else base

def render(size, base):
    ss = 4
    rows = []
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            tot = [0, 0, 0]
            cnt = 0
            for sy in range(ss):
                for sx in range(ss):
                    c = sample((x + (sx + .5) / ss) / size, (y + (sy + .5) / ss) / size, base)
                    if c:
                        cnt += 1
                        for i in range(3):
                            tot[i] += c[i]
            a = cnt / (ss * ss)
            col = [round(t / cnt) for t in tot] if cnt else [0, 0, 0]
            row += bytes(col + [round(255 * a)])
        rows.append(bytes(row))
    return rows

def write_png(path, size, base):
    raw = b''.join(render(size, base))
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) \
        + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    open(path, 'wb').write(png)

out = os.path.join(os.path.dirname(__file__), '..', 'icons')
os.makedirs(out, exist_ok=True)
for name, rgb in (('idle', (92, 98, 110)), ('active', (22, 163, 74))):
    for s in (16, 32, 48, 128):
        write_png(os.path.join(out, f'{name}-{s}.png'), s, rgb)
