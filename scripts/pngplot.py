"""Mini plotador PNG em Python puro (sem numpy/matplotlib). Linhas, pontos, eixos e texto 5x7 em MAIÚSCULAS."""
import zlib, struct, unicodedata

F = {}
_G = """0:01110 10001 10011 10101 11001 10001 01110
1:00100 01100 00100 00100 00100 00100 01110
2:01110 10001 00001 00010 00100 01000 11111
3:11110 00001 00001 01110 00001 00001 11110
4:00010 00110 01010 10010 11111 00010 00010
5:11111 10000 11110 00001 00001 10001 01110
6:00110 01000 10000 11110 10001 10001 01110
7:11111 00001 00010 00100 01000 01000 01000
8:01110 10001 10001 01110 10001 10001 01110
9:01110 10001 10001 01111 00001 00010 01100
A:01110 10001 10001 11111 10001 10001 10001
B:11110 10001 10001 11110 10001 10001 11110
C:01110 10001 10000 10000 10000 10001 01110
D:11110 10001 10001 10001 10001 10001 11110
E:11111 10000 10000 11110 10000 10000 11111
F:11111 10000 10000 11110 10000 10000 10000
G:01110 10001 10000 10111 10001 10001 01111
H:10001 10001 10001 11111 10001 10001 10001
I:01110 00100 00100 00100 00100 00100 01110
J:00111 00010 00010 00010 00010 10010 01100
K:10001 10010 10100 11000 10100 10010 10001
L:10000 10000 10000 10000 10000 10000 11111
M:10001 11011 10101 10101 10001 10001 10001
N:10001 10001 11001 10101 10011 10001 10001
O:01110 10001 10001 10001 10001 10001 01110
P:11110 10001 10001 11110 10000 10000 10000
Q:01110 10001 10001 10001 10101 10010 01101
R:11110 10001 10001 11110 10100 10010 10001
S:01111 10000 10000 01110 00001 00001 11110
T:11111 00100 00100 00100 00100 00100 00100
U:10001 10001 10001 10001 10001 10001 01110
V:10001 10001 10001 10001 10001 01010 00100
W:10001 10001 10001 10101 10101 10101 01010
X:10001 10001 01010 00100 01010 10001 10001
Y:10001 10001 01010 00100 00100 00100 00100
Z:11111 00001 00010 00100 01000 10000 11111
.:00000 00000 00000 00000 00000 01100 01100
,:00000 00000 00000 00000 01100 00100 01000
-:00000 00000 00000 11111 00000 00000 00000
+:00000 00100 00100 11111 00100 00100 00000
/:00001 00010 00010 00100 01000 01000 10000
(:00010 00100 01000 01000 01000 00100 00010
):01000 00100 00010 00010 00010 00100 01000
%:11001 11010 00010 00100 01000 01011 10011
=:00000 00000 11111 00000 11111 00000 00000
::00000 01100 01100 00000 01100 01100 00000
>:01000 00100 00010 00001 00010 00100 01000
<:00010 00100 01000 10000 01000 00100 00010
?:01110 10001 00001 00010 00100 00000 00100"""
for line in _G.split('\n'):
    k, rows = line[0], line[2:].split()
    F[k] = rows
F[' '] = ['00000'] * 7

PAL = [(31, 119, 180), (214, 39, 40), (44, 160, 44), (148, 103, 189), (255, 127, 14), (140, 86, 75), (227, 119, 194), (127, 127, 127), (23, 190, 207)]


def norm(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().upper()
    return ''.join(ch if ch in F else ' ' for ch in s)


class Canvas:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.px = bytearray([255] * (w * h * 3))

    def set(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h:
            i = (y * s.w + x) * 3
            s.px[i:i + 3] = bytes(c)

    def rect(s, x0, y0, x1, y1, c):
        for y in range(int(min(y0, y1)), int(max(y0, y1)) + 1):
            for x in range(int(min(x0, x1)), int(max(x0, x1)) + 1):
                s.set(x, y, c)

    def line(s, x0, y0, x1, y1, c, t=1, dash=0):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err, k = dx + dy, 0
        while True:
            if not dash or (k // dash) % 2 == 0:
                for a in range(-(t // 2), t - t // 2):
                    for b in range(-(t // 2), t - t // 2):
                        s.set(x0 + a, y0 + b, c)
            k += 1
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy

    def text(s, x, y, txt, c=(0, 0, 0), sc=2, anchor='l', vertical=False):
        txt = norm(txt)
        wpx = len(txt) * 6 * sc
        if vertical:
            yy = y + (wpx // 2 if anchor == 'c' else 0)
            for ch in txt:
                g = F[ch]
                for r in range(7):
                    for col in range(5):
                        if g[r][col] == '1':
                            s.rect(x + r * sc, yy - col * sc, x + r * sc + sc - 1, yy - col * sc - sc + 1, c)
                yy -= 6 * sc
            return
        if anchor == 'c':
            x -= wpx // 2
        elif anchor == 'r':
            x -= wpx
        for ch in txt:
            g = F[ch]
            for r in range(7):
                for col in range(5):
                    if g[r][col] == '1':
                        s.rect(x + col * sc, y + r * sc, x + col * sc + sc - 1, y + r * sc + sc - 1, c)
            x += 6 * sc

    def save(s, path):
        raw = b''.join(b'\x00' + bytes(s.px[y * s.w * 3:(y + 1) * s.w * 3]) for y in range(s.h))
        def chunk(t, d):
            return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
        with open(path, 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', s.w, s.h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def nice_ticks(lo, hi, n=6):
    span = hi - lo
    raw = span / n
    import math
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=mag * 10)
    t = math.ceil(lo / step) * step
    out = []
    while t <= hi + 1e-9:
        out.append(round(t, 6)); t += step
    return out


class Panel:
    """Área de plotagem dentro do canvas."""
    def __init__(s, cv, x, y, w, h, xr, yr, title='', xl='', yl=''):
        s.cv, s.x, s.y, s.w, s.h, s.xr, s.yr = cv, x, y, w, h, xr, yr
        L, B = 70, 50
        s.px0, s.py0, s.pw, s.ph = x + L, y + 30, w - L - 15, h - 30 - B
        grid = (225, 225, 225)
        for t in nice_ticks(*xr):
            X = s.X(t); cv.line(X, s.py0, X, s.py0 + s.ph, grid)
            cv.text(X, s.py0 + s.ph + 6, ('%g' % t), (60, 60, 60), 2, 'c')
        for t in nice_ticks(*yr):
            Y = s.Y(t); cv.line(s.px0, Y, s.px0 + s.pw, Y, grid)
            cv.text(s.px0 - 6, Y - 7, ('%g' % t), (60, 60, 60), 2, 'r')
        cv.line(s.px0, s.py0 + s.ph, s.px0 + s.pw, s.py0 + s.ph, (0, 0, 0))
        cv.line(s.px0, s.py0, s.px0, s.py0 + s.ph, (0, 0, 0))
        cv.text(x + w // 2, y + 6, title, (0, 0, 0), 2, 'c')
        cv.text(s.px0 + s.pw // 2, s.py0 + s.ph + 28, xl, (0, 0, 0), 2, 'c')
        cv.text(x + 4, s.py0 + s.ph // 2, yl, (0, 0, 0), 2, 'c', vertical=True)
        s.leg = 0

    def X(s, v):
        return s.px0 + (v - s.xr[0]) / (s.xr[1] - s.xr[0]) * s.pw

    def Y(s, v):
        return s.py0 + s.ph - (v - s.yr[0]) / (s.yr[1] - s.yr[0]) * s.ph

    def series(s, xs, ys, c, t=2, dash=0, dots=False, label=None):
        pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
        for (a, b), (cc, d) in zip(pts, pts[1:]):
            s.cv.line(s.X(a), s.Y(b), s.X(cc), s.Y(d), c, t, dash)
        if dots:
            for a, b in pts:
                s.cv.rect(s.X(a) - 2, s.Y(b) - 2, s.X(a) + 2, s.Y(b) + 2, c)
        if label:
            s.legend(label, c)

    def legend(s, label, c, corner='tl'):
        lx = s.px0 + 10 if corner == 'tl' else s.px0 + s.pw - 200
        ly = s.py0 + 8 + s.leg * 18
        s.cv.rect(lx, ly + 4, lx + 18, ly + 8, c)
        s.cv.text(lx + 24, ly, label, (0, 0, 0), 2)
        s.leg += 1

    def bar(s, x, y0, y1, c, half=0.4):
        s.cv.rect(s.X(x - half), s.Y(y0), s.X(x + half), s.Y(y1), c)

    def point(s, x, y, c, r=3):
        s.cv.rect(s.X(x) - r, s.Y(y) - r, s.X(x) + r, s.Y(y) + r, c)
