#!/usr/bin/env python3
"""Generate 77 crude MS-Paint-style images for a YouTube script.

Every image: white background, thick uneven hand-drawn lines, stick figures,
no 3D, no realism, no text (symbols like $ ? X ! are drawn as strokes).
Files are named by voiceover timestamp, e.g. 0.00.png, 0.07.png ... 8.52.png
"""
import math
import os
import random

from PIL import Image, ImageDraw

W, H = 1280, 720
OUT = os.path.dirname(os.path.abspath(__file__))

BLACK = (25, 25, 25)
GREEN = (30, 140, 50)
RED = (210, 45, 35)
ORANGE = (240, 140, 30)
YELLOW = (240, 200, 60)
YFILL = (250, 228, 130)
BLUE = (50, 90, 200)
GRAY = (130, 130, 130)
BROWN = (150, 100, 50)
PINK = (235, 140, 175)
PALEGREEN = (210, 240, 210)
DARK = (70, 70, 70)

R = random.Random(0)


# ---------------------------------------------------------------- primitives
def _seg(d, p0, p1, w, c):
    d.line([p0, p1], fill=c, width=w)
    r = w / 2
    for p in (p0, p1):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=c)


def wline(d, pts, w=7, c=BLACK, amp=3.0):
    """Wobbly polyline with uneven thickness."""
    path = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 14))
        for k in range(n):
            t = k / n
            path.append((x0 + (x1 - x0) * t + R.uniform(-amp, amp),
                         y0 + (y1 - y0) * t + R.uniform(-amp, amp)))
    path.append(pts[-1])
    for i in range(len(path) - 1):
        _seg(d, path[i], path[i + 1], max(2, int(w + R.uniform(-1.8, 1.8))), c)


def wellipse(d, cx, cy, rx, ry, w=7, c=BLACK, fill=None, amp=3.0):
    n = min(48, max(12, int((rx + ry) / 4)))
    a0 = R.uniform(0, 6.28)
    pts = []
    for k in range(n + 1):
        a = a0 + 2 * math.pi * k / n
        pts.append((cx + (rx + R.uniform(-amp, amp)) * math.cos(a),
                    cy + (ry + R.uniform(-amp, amp)) * math.sin(a)))
    if fill:
        d.polygon(pts, fill=fill)
    for i in range(len(pts) - 1):
        _seg(d, pts[i], pts[i + 1], max(2, int(w + R.uniform(-1.6, 1.6))), c)


def wcircle(d, cx, cy, r, w=7, c=BLACK, fill=None, amp=3.0):
    wellipse(d, cx, cy, r, r, w, c, fill, amp)


def wrect(d, x0, y0, x1, y1, w=7, c=BLACK, fill=None, amp=3.0):
    if fill:
        d.polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=fill)
    wline(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], w, c, amp)


def arcpts(cx, cy, rx, ry, deg0, deg1, n=14):
    a0, a1 = math.radians(deg0), math.radians(deg1)
    return [(cx + rx * math.cos(a0 + (a1 - a0) * k / n),
             cy + ry * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def warc(d, cx, cy, rx, ry, deg0, deg1, w=6, c=BLACK):
    wline(d, arcpts(cx, cy, rx, ry, deg0, deg1), w, c)


def arrow(d, p0, p1, w=8, c=BLACK, head=26):
    wline(d, [p0, p1], w, c)
    a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for da in (math.radians(150), math.radians(-150)):
        wline(d, [p1, (p1[0] + head * math.cos(a + da),
                       p1[1] + head * math.sin(a + da))], w, c)


# ------------------------------------------------------------------- symbols
def dollar(d, cx, cy, s, c=GREEN, w=None):
    w = w or max(3, int(s / 7))
    pts = [(0.32, -0.40), (-0.05, -0.50), (-0.34, -0.30), (-0.10, -0.05),
           (0.20, 0.05), (0.34, 0.30), (0.02, 0.50), (-0.32, 0.40)]
    wline(d, [(cx + px * s, cy + py * s) for px, py in pts], w, c, amp=1.5)
    wline(d, [(cx, cy - 0.66 * s), (cx, cy + 0.66 * s)], w, c, amp=1.5)


def qmark(d, cx, cy, s, c=BLACK, w=None):
    w = w or max(4, int(s / 6))
    pts = arcpts(cx, cy - s * 0.35, s * 0.38, s * 0.38, 180, 405, 12)
    pts += [(cx + s * 0.1, cy + s * 0.05), (cx, cy + s * 0.22)]
    wline(d, pts, w, c, amp=1.5)
    wcircle(d, cx, cy + s * 0.55, max(3, s * 0.07), w, c, fill=c, amp=1)


def xmark(d, cx, cy, s, c=RED, w=9):
    wline(d, [(cx - s, cy - s), (cx + s, cy + s)], w, c)
    wline(d, [(cx + s, cy - s), (cx - s, cy + s)], w, c)


def excl(d, cx, cy, s, c=RED, w=None):
    w = w or max(4, int(s / 5))
    wline(d, [(cx, cy - s * 0.6), (cx, cy + s * 0.25)], w, c)
    wcircle(d, cx, cy + s * 0.55, max(3, s * 0.08), w, c, fill=c, amp=1)


def coin(d, cx, cy, r, c=BLACK):
    wcircle(d, cx, cy, r, max(3, int(r / 5)), c, fill=YFILL)
    if r >= 14:
        dollar(d, cx, cy, r * 0.72, DARK, w=max(2, int(r / 8)))


def moneybag(d, cx, cy, r, c=BLACK):
    wellipse(d, cx, cy, r, r * 0.92, max(4, int(r / 6)), c, fill=(245, 245, 245))
    wline(d, [(cx - r * 0.35, cy - r * 0.85), (cx - r * 0.18, cy - r * 1.15)], 5, c)
    wline(d, [(cx + r * 0.35, cy - r * 0.85), (cx + r * 0.18, cy - r * 1.15)], 5, c)
    wline(d, [(cx - r * 0.3, cy - r * 0.9), (cx + r * 0.3, cy - r * 0.9)], 5, c)
    dollar(d, cx, cy + r * 0.05, r * 0.6)


def bill(d, cx, cy, bw=110, bh=60, c=BLACK):
    wrect(d, cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2,
          max(3, int(bh / 12)), c, fill=PALEGREEN)
    dollar(d, cx, cy, bh * 0.42)


def glow(d, cx, cy, r, c=ORANGE, n=10, w=5):
    for k in range(n):
        a = 2 * math.pi * k / n + R.uniform(-0.1, 0.1)
        wline(d, [(cx + (r + 8) * math.cos(a), cy + (r + 8) * math.sin(a)),
                  (cx + (r + 34) * math.cos(a), cy + (r + 34) * math.sin(a))], w, c)


def motion(d, cx, cy, ang=0, n=3, ln=30, gap=12, c=GRAY, w=4):
    ca, sa = math.cos(ang), math.sin(ang)
    for k in range(n):
        ox = cx - sa * (k - (n - 1) / 2) * gap
        oy = cy + ca * (k - (n - 1) / 2) * gap
        wline(d, [(ox, oy), (ox - ca * ln, oy - sa * ln)], w, c)


# --------------------------------------------------------------------- faces
def eyes(d, cx, cy, r, kind):
    ex, ey = r * 0.42, cy - r * 0.18
    if kind == 'dot':
        for s in (-1, 1):
            wcircle(d, cx + s * ex, ey, max(3, r * 0.09), 3, BLACK, fill=BLACK, amp=1)
    elif kind == 'wide':
        for s in (-1, 1):
            wcircle(d, cx + s * ex, ey, r * 0.24, 4, BLACK, amp=1.5)
            wcircle(d, cx + s * ex, ey, max(2, r * 0.07), 3, BLACK, fill=BLACK, amp=1)
    elif kind == 'x':
        for s in (-1, 1):
            xmark(d, cx + s * ex, ey, r * 0.16, BLACK, 4)
    elif kind == 'dollar':
        for s in (-1, 1):
            dollar(d, cx + s * ex, ey, r * 0.32, GREEN, 4)
    elif kind == 'sleep':
        for s in (-1, 1):
            wline(d, [(cx + s * ex - r * 0.18, ey), (cx + s * ex + r * 0.18, ey)], 4, BLACK)
    elif kind == 'spiral':
        for s in (-1, 1):
            spiral(d, cx + s * ex, ey, r * 0.22, turns=2, w=3)


def spiral(d, cx, cy, r, turns=3, w=4, c=BLACK):
    pts = []
    n = int(turns * 14)
    for k in range(n + 1):
        t = k / n
        a = turns * 2 * math.pi * t
        pts.append((cx + r * t * math.cos(a), cy + r * t * math.sin(a)))
    wline(d, pts, w, c, amp=1)


def mouth(d, cx, cy, r, kind):
    if kind == 'smile':
        warc(d, cx, cy + r * 0.12, r * 0.5, r * 0.42, 25, 155, max(4, int(r / 8)))
    elif kind == 'grin':
        warc(d, cx, cy + r * 0.08, r * 0.55, r * 0.5, 15, 165, max(4, int(r / 8)))
        wline(d, [(cx - r * 0.53, cy + r * 0.2), (cx + r * 0.53, cy + r * 0.2)],
              max(4, int(r / 8)), BLACK)
    elif kind == 'frown':
        warc(d, cx, cy + r * 0.72, r * 0.45, r * 0.38, 205, 335, max(4, int(r / 8)))
    elif kind == 'open':
        wellipse(d, cx, cy + r * 0.42, r * 0.2, r * 0.26, max(3, int(r / 9)), BLACK)
    elif kind == 'squiggle':
        pts = [(cx + (t / 6 - 0.5) * r * 0.9,
                cy + r * 0.42 + (r * 0.1 if t % 2 else -r * 0.1)) for t in range(7)]
        wline(d, pts, max(3, int(r / 9)), BLACK, amp=1)
    elif kind == 'flat':
        wline(d, [(cx - r * 0.3, cy + r * 0.42), (cx + r * 0.3, cy + r * 0.42)],
              max(3, int(r / 9)), BLACK)


FACES = {
    'smile': ('dot', 'smile'), 'grin': ('dot', 'grin'), 'frown': ('dot', 'frown'),
    'shock': ('wide', 'open'), 'confused': ('dot', 'squiggle'),
    'wide': ('wide', 'flat'), 'sleep': ('sleep', 'flat'), 'cry': ('dot', 'frown'),
    'dollar': ('dollar', 'grin'), 'xeyes': ('x', 'flat'),
    'squiggle': ('wide', 'squiggle'), 'hypno': ('spiral', 'flat'),
}


def face(d, cx, cy, r, kind='smile'):
    ek, mk = FACES[kind]
    eyes(d, cx, cy, r, ek)
    mouth(d, cx, cy, r, mk)
    if kind == 'cry':
        for s in (-1, 1):
            wline(d, [(cx + s * r * 0.42, cy + r * 0.05),
                      (cx + s * r * 0.5, cy + r * 0.9)], 4, BLUE)


def sweat(d, x, y, n=3):
    for k in range(n):
        ox, oy = x + R.uniform(-30, 30), y + R.uniform(-20, 20)
        wline(d, [(ox, oy), (ox - 4, oy + 16)], 4, BLUE)


# -------------------------------------------------------------------- actors
def stick(d, x, y, h=180, fk='smile', arms=None, arms_abs=None, legs='stand',
          c=BLACK, lw=None):
    """Stick figure standing on ground line y, total height h. Returns key points."""
    lw = lw or max(4, int(h * 0.042))
    r = h * 0.15
    hc = (x, y - h + r)
    wcircle(d, hc[0], hc[1], r, lw, c)
    face(d, hc[0], hc[1], r, fk)
    neck = (x, y - h + 2 * r)
    hip = (x, y - h * 0.32)
    wline(d, [neck, hip], lw, c)
    sh = (x, neck[1] + h * 0.07)
    ends = []
    if arms_abs:
        for p in arms_abs:
            wline(d, [sh, p], lw, c)
            ends.append(p)
    else:
        arms = arms or ((-0.22, 0.22), (0.22, 0.22))
        for dx, dy in arms:
            p = (x + dx * h, sh[1] + dy * h)
            wline(d, [sh, p], lw, c)
            ends.append(p)
    if legs == 'stand':
        wline(d, [hip, (x - h * 0.17, y)], lw, c)
        wline(d, [hip, (x + h * 0.17, y)], lw, c)
    elif legs == 'run':
        wline(d, [hip, (x - h * 0.30, y - h * 0.10)], lw, c)
        wline(d, [hip, (x + h * 0.22, y)], lw, c)
    elif legs == 'sit':
        wline(d, [hip, (x + h * 0.24, hip[1] + h * 0.02), (x + h * 0.24, y)], lw, c)
        wline(d, [hip, (x + h * 0.30, hip[1] + h * 0.06), (x + h * 0.30, y)], lw, c)
    elif legs == 'lie':  # horizontal body to the right
        pass
    return {'head': hc, 'r': r, 'sh': sh, 'hip': hip, 'hands': ends, 'lw': lw}


def tophat(d, cx, top_y, w_=70):
    wrect(d, cx - w_ * 0.8, top_y - 6, cx + w_ * 0.8, top_y + 6, 5, BLACK, fill=BLACK)
    wrect(d, cx - w_ * 0.45, top_y - w_ * 0.85, cx + w_ * 0.45, top_y - 2, 5,
          BLACK, fill=BLACK)


def crown(d, cx, top_y, w_=70, c=YELLOW):
    pts = [(cx - w_ / 2, top_y), (cx - w_ / 2, top_y - w_ * 0.35),
           (cx - w_ * 0.25, top_y - w_ * 0.12), (cx, top_y - w_ * 0.45),
           (cx + w_ * 0.25, top_y - w_ * 0.12), (cx + w_ / 2, top_y - w_ * 0.35),
           (cx + w_ / 2, top_y)]
    d.polygon(pts, fill=(250, 220, 90))
    wline(d, pts + [(cx - w_ / 2, top_y)], 5, c)


def bank(d, cx, gy, bw=360, bh=240, fk=None, fat=False, c=BLACK, lw=8,
         sign=True, door=True, cols=True):
    x0, x1, y0 = cx - bw / 2, cx + bw / 2, gy - bh
    if fat:
        wline(d, [(x0, y0), (x0 - bw * 0.13, (y0 + gy) / 2), (x0, gy)], lw, c)
        wline(d, [(x1, y0), (x1 + bw * 0.13, (y0 + gy) / 2), (x1, gy)], lw, c)
        wline(d, [(x0, gy), (x1, gy)], lw, c)
        wline(d, [(x0, y0), (x1, y0)], lw, c)
    else:
        wrect(d, x0, y0, x1, gy, lw, c)
    wline(d, [(x0 - bw * 0.07, y0), (cx, y0 - bh * 0.42), (x1 + bw * 0.07, y0),
              (x0 - bw * 0.07, y0)], lw, c)
    if sign:
        dollar(d, cx, y0 - bh * 0.16, bh * 0.16)
    if cols and not fk:
        for fx in (0.22, 0.5, 0.78):
            wline(d, [(x0 + bw * fx, y0 + bh * 0.12), (x0 + bw * fx, gy - bh * 0.06)],
                  lw - 2, c)
    if fk:
        face(d, cx, y0 + bh * 0.42, bw * 0.16, fk)
    if door and not fk:
        wrect(d, cx - bw * 0.1, gy - bh * 0.28, cx + bw * 0.1, gy, lw - 2, c)
    return x0, y0, x1, gy


def piggy(d, cx, cy, r, fk=None, c=BLACK):
    wellipse(d, cx, cy, r, r * 0.72, max(5, int(r / 9)), c, fill=(250, 215, 225))
    wellipse(d, cx - r * 0.95, cy, r * 0.28, r * 0.22, 5, c, fill=(250, 215, 225))
    wcircle(d, cx - r * 1.0, cy - r * 0.05, 4, 4, c, fill=c, amp=1)
    wcircle(d, cx - r * 0.9, cy + r * 0.06, 4, 4, c, fill=c, amp=1)
    for s in (-0.5, 0.45):
        wline(d, [(cx + s * r, cy + r * 0.65), (cx + s * r, cy + r * 0.95)], 6, c)
    wline(d, [(cx - r * 0.4, cy - r * 0.72), (cx + r * 0.05, cy - r * 0.72)], 6, c)
    wline(d, [(cx - r * 0.55, cy - r * 0.55), (cx - r * 0.4, cy - r * 0.85)], 5, c)
    if fk == 'xeyes':
        for s in (-1, 0.2):
            xmark(d, cx + s * r * 0.55, cy - r * 0.2, r * 0.12, BLACK, 5)
    else:
        wcircle(d, cx - r * 0.45, cy - r * 0.2, max(3, r * 0.06), 3, c, fill=c, amp=1)


def phone(d, cx, cy, pw=90, ph=160, c=BLACK):
    wrect(d, cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2, 6, c, fill='white')
    wline(d, [(cx - pw * 0.2, cy + ph * 0.38), (cx + pw * 0.2, cy + ph * 0.38)], 4, c)


def magnifier(d, cx, cy, r, ang=45, c=BLACK):
    wcircle(d, cx, cy, r, 7, c)
    a = math.radians(ang)
    wline(d, [(cx + r * math.cos(a), cy + r * math.sin(a)),
              (cx + r * 2.1 * math.cos(a), cy + r * 2.1 * math.sin(a))], 9, c)


def chest(d, cx, cy, cw=160, ch=100, qm=False, c=BLACK):
    wrect(d, cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2, 7, c, fill=(225, 190, 140))
    warc(d, cx, cy - ch / 2, cw / 2, ch * 0.42, 180, 360, 7, c)
    wline(d, [(cx - cw / 2, cy - ch / 2), (cx + cw / 2, cy - ch / 2)], 6, c)
    wrect(d, cx - 12, cy - 14, cx + 12, cy + 14, 5, c, fill=YFILL)
    if qm:
        qmark(d, cx, cy - ch * 0.95, ch * 0.5, c)


def folder(d, cx, cy, fw=240, fh=160, lock=True, c=BLACK):
    wrect(d, cx - fw / 2, cy - fh / 2, cx + fw / 2, cy + fh / 2, 7, c,
          fill=(245, 222, 160))
    wline(d, [(cx - fw / 2, cy - fh / 2), (cx - fw / 2 + 14, cy - fh / 2 - 22),
              (cx - fw * 0.1, cy - fh / 2 - 22), (cx - fw * 0.1 + 14, cy - fh / 2)], 6, c)
    if lock:
        padlock(d, cx, cy + fh * 0.05, 44)


def padlock(d, cx, cy, s, c=BLACK):
    wrect(d, cx - s / 2, cy - s * 0.1, cx + s / 2, cy + s * 0.55, 6, c, fill=GRAY)
    warc(d, cx, cy - s * 0.1, s * 0.32, s * 0.4, 180, 360, 6, c)
    wcircle(d, cx, cy + s * 0.22, s * 0.08, 4, BLACK, fill=BLACK, amp=1)


def desk(d, cx, cy, dw=260, c=BLACK):
    wline(d, [(cx - dw / 2, cy), (cx + dw / 2, cy)], 8, c)
    wline(d, [(cx - dw * 0.42, cy), (cx - dw * 0.42, cy + 90)], 7, c)
    wline(d, [(cx + dw * 0.42, cy), (cx + dw * 0.42, cy + 90)], 7, c)


def bed(d, cx, cy, bw_=420, c=BLACK):
    """Side-view bed, cy = mattress top."""
    wrect(d, cx - bw_ / 2, cy, cx + bw_ / 2, cy + 70, 7, c, fill='white')
    wline(d, [(cx - bw_ / 2, cy - 90), (cx - bw_ / 2, cy + 110)], 8, c)
    wline(d, [(cx + bw_ / 2, cy - 40), (cx + bw_ / 2, cy + 110)], 8, c)
    wellipse(d, cx - bw_ * 0.32, cy - 18, 55, 22, 5, c, fill='white')  # pillow


def sleeper(d, cx, cy, bw_=420):
    """Figure lying in bed; head on pillow at left."""
    hx, hy = cx - bw_ * 0.32, cy - 48
    wcircle(d, hx, hy, 30, 6, BLACK)
    face(d, hx, hy, 30, 'sleep')
    wline(d, [(hx + 60, cy - 8), (cx + bw_ * 0.30, cy - 8),
              (cx + bw_ * 0.38, cy + 4)], 6, BLACK)  # blanket bump


def flame(d, cx, base_y, s=60):
    for col, sc in ((RED, 1.0), (ORANGE, 0.62)):
        pts = [(cx - s * 0.5 * sc, base_y)]
        pts += [(cx - s * 0.3 * sc, base_y - s * 0.5 * sc),
                (cx - s * 0.45 * sc, base_y - s * 0.7 * sc),
                (cx, base_y - s * 1.25 * sc),
                (cx + s * 0.4 * sc, base_y - s * 0.65 * sc),
                (cx + s * 0.28 * sc, base_y - s * 0.45 * sc),
                (cx + s * 0.5 * sc, base_y)]
        wline(d, pts, 6, col, amp=2)


def clockface(d, cx, cy, r):
    wcircle(d, cx, cy, r, 7, BLACK)
    for k in range(12):
        a = k * math.pi / 6
        wline(d, [(cx + r * 0.82 * math.cos(a), cy + r * 0.82 * math.sin(a)),
                  (cx + r * 0.94 * math.cos(a), cy + r * 0.94 * math.sin(a))], 4, BLACK)
    wline(d, [(cx, cy), (cx + r * 0.45, cy - r * 0.2)], 6, BLACK)
    wline(d, [(cx, cy), (cx - r * 0.2, cy - r * 0.6)], 5, BLACK)
    wline(d, [(cx, cy), (cx + r * 0.15, cy + r * 0.8)], 3, RED)


def lightning(d, p0, s=70, ang=0.5, c=ORANGE):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(0, 0), (0.5, 0.9), (0.15, 0.95), (0.7, 1.9), (0.35, 1.85), (0.75, 2.6)]
    wline(d, [(p0[0] + (px * ca - py * sa) * s * 0.5,
               p0[1] + (px * sa + py * ca) * s * 0.5) for px, py in pts], 6, c, amp=1.5)


def barchart(d, x, gy, heights, bw_=46, gap=22, c=BLACK, fills=None):
    total = len(heights) * (bw_ + gap)
    wline(d, [(x - 20, gy), (x + total + 20, gy)], 7, c)
    wline(d, [(x - 14, gy), (x - 14, gy - max(heights) - 50)], 7, c)
    for i, hh in enumerate(heights):
        fx = x + i * (bw_ + gap)
        f = fills[i] if fills else None
        wrect(d, fx, gy - hh, fx + bw_, gy, 6, c, fill=f)


def vaultdoor(d, cx, cy, r, sign=True):
    wrect(d, cx - r * 1.3, cy - r * 1.3, cx + r * 1.3, cy + r * 1.3, 8, BLACK,
          fill=(200, 205, 215))
    wcircle(d, cx, cy, r, 8, BLACK, fill=(225, 228, 235))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        wline(d, [(cx + r * 0.25 * math.cos(a), cy + r * 0.25 * math.sin(a)),
                  (cx + r * 0.7 * math.cos(a), cy + r * 0.7 * math.sin(a))], 6, BLACK)
    wcircle(d, cx, cy, r * 0.25, 6, BLACK)
    if sign:
        dollar(d, cx, cy - r * 0.78, r * 0.34)


def ground(d, y=620):
    wline(d, [(60, y), (W - 60, y)], 6, BLACK, amp=4)


# -------------------------------------------------------------------- scenes
def s_0_00(d):  # smiling bank with dollar-sign eyes
    bank(d, W / 2, 600, 480, 300, fk='dollar', sign=True)
    ground(d, 600)


def s_0_07(d):  # figure hands money bag through bank window, banker grins
    x0, y0, x1, gy = bank(d, 880, 620, 420, 300, sign=True, door=False, cols=False)
    wrect(d, 700, 420, 840, 540, 7, BLACK, fill='white')  # window
    bx, by = 805, 478
    wcircle(d, bx, by, 36, 6, BLACK)
    face(d, bx, by, 36, 'grin')
    wline(d, [(bx - 20, by + 40), (740, 520)], 6, BLACK)  # banker arm
    st = stick(d, 420, 620, 220, 'smile', arms_abs=[(560, 500), (550, 520)])
    moneybag(d, 620, 500, 48)
    ground(d, 620)


def s_0_14(d):  # giant magnet with $ pulls coins from tiny figure
    # horseshoe magnet opening left, on right side
    cx, cy = 950, 330
    for rr, w_ in ((150, 34),):
        warc(d, cx, cy, rr, rr, -90, 90, w_, RED)
    wline(d, [(cx, cy - 150), (cx - 130, cy - 150)], 34, RED)
    wline(d, [(cx, cy + 150), (cx - 130, cy + 150)], 34, RED)
    wrect(d, cx - 190, cy - 175, cx - 130, cy - 125, 7, BLACK, fill='white')
    wrect(d, cx - 190, cy + 125, cx - 130, cy + 175, 7, BLACK, fill='white')
    dollar(d, cx + 95, cy, 70, 'white')
    st = stick(d, 230, 620, 150, 'frown', arms=((-0.25, -0.1), (0.3, -0.15)))
    for i, (mx, my) in enumerate([(380, 420), (520, 380), (660, 340), (760, 310)]):
        coin(d, mx, my, 26)
        motion(d, mx - 35, my, 0, 2, 22)
    ground(d, 620)


def s_0_21(d):  # treadmill chase, bills out of reach
    base_y = 560
    wline(d, [(380, base_y), (900, base_y)], 10, BLACK)
    wcircle(d, 395, base_y, 22, 7, BLACK)
    wcircle(d, 885, base_y, 22, 7, BLACK)
    wline(d, [(900, base_y), (980, 330)], 8, BLACK)  # console post
    wrect(d, 940, 290, 1030, 340, 7, BLACK)
    stick(d, 600, base_y - 10, 230, 'frown', legs='run',
          arms=((0.3, -0.05), (0.28, 0.1)))
    bill(d, 1090, 420, 120, 65)
    motion(d, 1030, 420, 0, 3, 26)
    ground(d, 640)


def s_0_28(d):  # banker on coin pile, tiny people below
    wellipse(d, W / 2, 480, 330, 130, 8, BLACK, fill=YFILL)
    for k in range(16):
        coin(d, W / 2 + R.uniform(-280, 280), 480 + R.uniform(-80, 80), 22)
    st = stick(d, W / 2, 380, 200, 'grin', legs='sit')
    tophat(d, st['head'][0], st['head'][1] - st['r'] - 4, 60)
    for fx in (200, 320, 990, 1110):
        stick(d, fx, 660, 110, 'frown', arms=((-0.2, -0.3), (0.2, -0.3)))
    ground(d, 660)


def s_0_35(d):  # savings jar on fire, sad face
    jx, jy = W / 2, 580
    wrect(d, jx - 130, jy - 280, jx + 130, jy, 9, BLACK)
    wrect(d, jx - 145, jy - 320, jx + 145, jy - 280, 8, BLACK, fill=GRAY)
    for cy_ in (jy - 60, jy - 100):
        coin(d, jx + R.uniform(-60, 60), cy_, 26)
    face(d, jx, jy - 180, 60, 'frown')
    for fx in (jx - 190, jx - 120, jx + 120, jx + 190, jx - 40, jx + 50):
        flame(d, fx, jy + 8, R.uniform(55, 90))
    ground(d, 620)


def s_0_42(d):  # rich figure escapes through secret door in bank wall
    x0, y0, x1, gy = bank(d, 420, 620, 460, 310, sign=True, door=False, cols=False)
    # secret door ajar on right wall
    wrect(d, x1 - 20, gy - 180, x1 + 70, gy, 7, BLACK, fill='white')
    wline(d, [(x1 + 70, gy - 180), (x1 + 130, gy - 210), (x1 + 130, gy - 20),
              (x1 + 70, gy)], 6, BLACK)
    st = stick(d, 920, 620, 200, 'grin', legs='run',
               arms_abs=[(1010, 520), (840, 500)])
    tophat(d, st['head'][0], st['head'][1] - st['r'] - 2, 56)
    moneybag(d, 1035, 505, 42)
    motion(d, 830, 540, 0, 3, 30)
    ground(d, 620)


def s_0_49(d):  # figure pushes money away from X-ed bank
    x0, y0, x1, gy = bank(d, 950, 620, 380, 260)
    xmark(d, 950, 470, 160, RED, 14)
    st = stick(d, 360, 620, 210, 'frown', arms_abs=[(500, 480), (505, 510)])
    moneybag(d, 560, 520, 50)
    arrow(d, (640, 500), (760, 500), 8, BLACK)
    ground(d, 620)


def s_0_56(d):  # tilted scale: 1 coin vs 10 coins
    cx, cy = W / 2, 300
    wline(d, [(cx, cy), (cx, 600)], 10, BLACK)
    wline(d, [(cx - 60, 600), (cx + 60, 600)], 9, BLACK)
    ang = math.radians(16)
    lx, ly = cx - 300 * math.cos(ang), cy - 300 * math.sin(ang)
    rx_, ry_ = cx + 300 * math.cos(ang), cy + 300 * math.sin(ang)
    wline(d, [(lx, ly), (rx_, ry_)], 9, BLACK)
    for px, py, nc in ((lx, ly, 1), (rx_, ry_, 10)):
        wline(d, [(px, py), (px - 50, py + 90)], 5, BLACK)
        wline(d, [(px, py), (px + 50, py + 90)], 5, BLACK)
        warc(d, px, py + 86, 60, 26, 0, 180, 7, BLACK)
        if nc == 1:
            coin(d, px, py + 70, 22)
        else:
            for k in range(nc):
                coin(d, px + (-26 if k % 2 else 26) * (0.5 + 0.5 * R.random()),
                     py + 66 - k * 26, 22)
    ground(d, 640)


def s_1_03(d):  # crying figure w/ tiny coin vs smiling figure w/ big bag
    st = stick(d, 380, 620, 220, 'cry', arms_abs=[(300, 520), (470, 540)])
    coin(d, 480, 545, 14)
    st2 = stick(d, 880, 620, 220, 'grin', arms_abs=[(790, 520), (1000, 500)])
    moneybag(d, 1030, 530, 75)
    ground(d, 620)


def s_1_10(d):  # two arrows apart: small vs tall
    arrow(d, (450, 480), (450, 380), 10, BLACK, 30)
    arrow(d, (820, 560), (820, 160), 14, GREEN, 44)
    wline(d, [(330, 580), (950, 580)], 8, BLACK)
    coin(d, 450, 540, 26)
    coin(d, 770, 540, 26)
    coin(d, 822, 524, 26)
    coin(d, 872, 540, 26)


def s_1_17(d):  # crowned figure behind tiny desk, money arrows inbound
    desk(d, W / 2, 540, 220)
    st = stick(d, W / 2, 540, 200, 'grin')
    crown(d, st['head'][0], st['head'][1] - st['r'] - 4, 70)
    for sx, sy in ((150, 300), (150, 520), (1130, 300), (1130, 520)):
        coin(d, sx, sy, 26)
        tx = W / 2 + (-150 if sx < W / 2 else 150)
        arrow(d, (sx + (40 if sx < W / 2 else -40), sy), (tx, 440), 7, BLACK)
    ground(d, 630)


def s_1_24(d):  # bank with legs running away with money bag
    cx, gy = 700, 540
    x0, y0, x1, _ = bank(d, cx, gy, 340, 220, door=False)
    wline(d, [(cx - 70, gy), (cx - 130, 640)], 9, BLACK)
    wline(d, [(cx + 70, gy), (cx + 100, 645)], 9, BLACK)
    wline(d, [(x0, gy - 90), (x0 - 90, gy - 50)], 8, BLACK)  # arm
    moneybag(d, x0 - 120, gy - 40, 48)
    motion(d, x1 + 60, 440, 0, 4, 40)
    ground(d, 650)


def s_1_31(d):  # figure with magnifying glass at crumpled paper
    st = stick(d, 500, 620, 230, 'confused', arms_abs=[(620, 480), (430, 520)])
    magnifier(d, 660, 510, 48, 50)
    # crumpled paper: jaggy blob
    pts = [(820, 600), (845, 575), (880, 585), (905, 565), (930, 590),
           (915, 615), (875, 610), (845, 622), (820, 600)]
    wline(d, pts, 6, BLACK, amp=2)
    wline(d, [(850, 595), (895, 590)], 3, GRAY)
    ground(d, 630)


def s_1_38(d):  # tiny figure, giant glowing coin, confused onlookers
    coin(d, W / 2, 330, 150)
    glow(d, W / 2, 330, 150, ORANGE, 14)
    stick(d, W / 2, 660, 130, 'smile', arms_abs=[(W / 2 - 90, 470), (W / 2 + 90, 470)])
    for fx in (180, 330, 950, 1100):
        st = stick(d, fx, 650, 140, 'confused')
        qmark(d, fx, 460, 44)


def s_1_45(d):  # peeking behind curtain: vault with $
    wline(d, [(120, 130), (1160, 130)], 10, BLACK)  # rod
    vaultdoor(d, 800, 420, 130)
    # curtain bunched left
    for k in range(5):
        x = 200 + k * 38
        wline(d, [(x, 140), (x + R.uniform(-12, 12), 600)], 7, BLUE, amp=5)
    wline(d, [(180, 140), (390, 140), (380, 600), (190, 600), (180, 140)], 8, BLUE)
    st = stick(d, 480, 660, 200, 'shock', arms_abs=[(395, 420), (560, 520)])
    ground(d, 660)


def s_1_52(d):  # tiny chart vs giant chart, figure pointing
    barchart(d, 220, 560, [40, 60, 80])
    barchart(d, 700, 560, [160, 260, 380], 60, 26, fills=[None, None, PALEGREEN])
    st = stick(d, 520, 660, 180, 'smile', arms_abs=[(640, 420), (430, 560)])
    ground(d, 660)


def s_1_59(d):  # sleeping figure, $ floats up from piggy bank
    bed(d, 480, 520)
    sleeper(d, 480, 520)
    piggy(d, 1000, 580, 95)
    for k, (sx, sy) in enumerate([(1000, 430), (960, 330), (1020, 240)]):
        dollar(d, sx, sy, 34 + k * 6)
    ground(d, 650)


def s_2_06(d):  # bank + banker covering mouth
    bank(d, 420, 620, 380, 260)
    st = stick(d, 900, 620, 230, 'wide', arms_abs=[(900, 405), (1010, 540)])
    # hand over mouth: small circle at mouth
    wcircle(d, 900, 412, 26, 6, BLACK, fill='white')
    ground(d, 620)


def s_2_13(d):  # digging, treasure chest with ?
    ground(d, 600)
    # dirt mound + hole
    wellipse(d, 800, 615, 200, 45, 7, BROWN, fill=(225, 200, 165))
    chest(d, 800, 590, 150, 90, qm=True)
    st = stick(d, 420, 600, 220, 'smile', arms_abs=[(540, 470), (560, 500)])
    wline(d, [(545, 480), (680, 580)], 8, BROWN)  # shovel handle
    wline(d, [(660, 565), (710, 600), (665, 612)], 7, GRAY)  # blade
    for k in range(6):
        wcircle(d, 700 + R.uniform(-60, 120), 545 + R.uniform(-20, 10), 4, 3,
                BROWN, fill=BROWN, amp=1)


def s_2_20(d):  # young relaxing on beach chair vs old at desk
    # beach chair: slanted lines
    wline(d, [(180, 600), (330, 480), (430, 480)], 8, BLACK)
    wline(d, [(250, 600), (330, 480)], 7, BLACK)
    wline(d, [(430, 480), (470, 600)], 7, BLACK)
    st = stick(d, 350, 595, 170, 'smile', legs='sit', arms=((-0.3, 0.0), (0.3, 0.1)))
    # sun
    wcircle(d, 150, 150, 55, 6, ORANGE)
    glow(d, 150, 150, 55, ORANGE, 10)
    # old figure at desk
    desk(d, 950, 540, 240)
    st2 = stick(d, 950, 540, 190, 'frown', arms_abs=[(870, 530), (1030, 530)])
    # cane lines / hunch marks
    wline(d, [(1060, 430), (1075, 540)], 6, GRAY)
    ground(d, 640)


def s_2_27(d):  # crowned rich vs empty pockets
    st = stick(d, 420, 620, 230, 'grin')
    crown(d, st['head'][0], st['head'][1] - st['r'] - 4, 80)
    for sx, sy in ((300, 330), (540, 300), (320, 460), (560, 450)):
        dollar(d, sx, sy, 36)
    st2 = stick(d, 880, 620, 230, 'frown')
    # empty pockets turned out: small flaps at hips
    for s in (-1, 1):
        wline(d, [(880 + s * 18, 545), (880 + s * 52, 560), (880 + s * 44, 595)],
              5, BLACK)
    ground(d, 620)


def s_2_34(d):  # head scratch + question mark
    st = stick(d, W / 2, 640, 260, 'confused', arms_abs=[(W / 2 + 105, 405),
                                                         (W / 2 - 80, 560)])
    qmark(d, W / 2 + 140, 280, 90)
    ground(d, 640)


def s_2_41(d):  # thick paper stack, X near bottom
    x0, y1 = 440, 600
    for k in range(9):
        yy = y1 - k * 38
        wrect(d, x0 - k * 3, yy - 34, x0 + 400 - k * 3, yy, 5, BLACK, fill='white')
    xmark(d, x0 + 60, y1 - 16, 18, RED, 7)
    arrow(d, (x0 - 120, y1 - 90), (x0 + 20, y1 - 25), 7, RED)
    ground(d, 640)


def s_2_48(d):  # sleeping, $ escapes through wall hole
    bed(d, 450, 520)
    sleeper(d, 450, 520)
    wline(d, [(1050, 120), (1050, 640)], 10, BLACK)  # wall
    # hole
    wellipse(d, 1050, 360, 46, 60, 8, BLACK, fill=(235, 235, 235))
    dollar(d, 960, 380, 40)
    dollar(d, 1048, 360, 36)
    motion(d, 920, 380, 0, 3, 26)
    arrow(d, (980, 340), (1100, 320), 6, GRAY)
    ground(d, 650)


def s_2_55(d):  # contract rectangle with squiggles, shrugging figure
    wrect(d, 320, 160, 720, 560, 8, BLACK, fill='white')
    for k in range(8):
        yy = 210 + k * 44
        pts = [(360 + t * 20, yy + R.uniform(-5, 5)) for t in range(int(15 - R.uniform(0, 5)))]
        wline(d, pts, 4, GRAY, amp=3)
    st = stick(d, 950, 640, 230, 'confused', arms=((-0.34, -0.12), (0.34, -0.12)))
    qmark(d, 1080, 300, 60)
    ground(d, 640)


def s_3_02(d):  # bar graph, one bar dramatically higher
    barchart(d, 320, 580, [90, 120, 430, 100], 70, 50,
             fills=[None, None, (250, 200, 200), None])
    excl(d, 980, 240, 70, RED)
    ground(d, 650)


def s_3_09(d):  # sweating bank teller behind counter
    wline(d, [(300, 520), (980, 520)], 9, BLACK)  # counter top
    wrect(d, 340, 520, 940, 650, 7, BLACK)
    st = stick(d, 640, 525, 210, 'frown', arms_abs=[(520, 510), (760, 510)])
    sweat(d, 700, 330, 4)
    for k in range(3):
        warc(d, 640, 270 - k * 16, 60 + k * 26, 14, 200, 340, 4, GRAY)
    ground(d, 660)


def s_3_16(d):  # shocked figure with phone
    st = stick(d, W / 2 - 60, 640, 250, 'squiggle',
               arms_abs=[(W / 2 + 110, 460), (W / 2 - 180, 520)])
    phone(d, W / 2 + 130, 440, 84, 150)
    excl(d, W / 2 + 132, 432, 48, RED)
    ground(d, 640)


def s_3_23(d):  # figure at desk w/ phone, clock with seconds
    desk(d, 560, 540, 300)
    stick(d, 480, 540, 200, 'wide', arms_abs=[(580, 520), (400, 520)])
    phone(d, 620, 495, 60, 95)
    clockface(d, 1030, 260, 95)
    ground(d, 640)


def s_3_30(d):  # big arrow away from $ building
    bank(d, 950, 600, 340, 240)
    st = stick(d, 420, 600, 220, 'smile', legs='run', arms=((-0.34, 0.0), (0.3, -0.1)))
    arrow(d, (720, 400), (300, 360), 14, RED, 44)
    ground(d, 600)


def s_3_37(d):  # sad figure 1 coin vs fat bank with pile of coins
    st = stick(d, 300, 620, 210, 'frown', arms_abs=[(220, 540), (380, 545)])
    coin(d, 390, 555, 20)
    bank(d, 880, 560, 380, 240, fk='grin', fat=True)
    for k in range(19):
        coin(d, 880 + R.uniform(-200, 200), 610 + R.uniform(-15, 25), 21)
    ground(d, 650)


def s_3_44(d):  # bank pipe sucks coins from pocket
    bank(d, 950, 560, 340, 240, fk='grin', fat=True)
    st = stick(d, 300, 620, 230, 'shock')
    # pipe: two parallel curves from bank to figure hip
    p_top = [(770, 430), (600, 420), (430, 480), (345, 540)]
    p_bot = [(770, 480), (610, 470), (460, 525), (370, 575)]
    wline(d, p_top, 8, GRAY)
    wline(d, p_bot, 8, GRAY)
    for t, (px, py) in enumerate([(420, 510), (540, 460), (670, 450)]):
        coin(d, px, py, 19)
    ground(d, 650)


def s_3_51(d):  # peeling back floor layer, darker layer + ?
    wrect(d, 240, 480, 1040, 640, 7, BLACK, fill=(240, 240, 240))
    # peeled corner: triangle flap
    d.polygon([(1040, 480), (820, 480), (1040, 620)], fill='white')
    wline(d, [(820, 480), (1040, 620)], 7, BLACK)
    wline(d, [(820, 480), (920, 560), (1040, 620)], 6, BLACK)
    d.polygon([(845, 492), (1028, 612), (1028, 492)], fill=(110, 110, 110))
    qmark(d, 965, 545, 52, 'white')
    st = stick(d, 480, 480, 210, 'confused', arms_abs=[(640, 450), (370, 420)])


def s_3_58(d):  # fat smiling bank vs thin frowning figure, empty pockets
    bank(d, 420, 580, 400, 260, fk='smile', fat=True)
    st = stick(d, 920, 620, 240, 'frown')
    for s in (-1, 1):
        wline(d, [(920 + s * 16, 545), (920 + s * 50, 558), (920 + s * 42, 596)],
              5, BLACK)
    ground(d, 630)


def s_4_05(d):  # card swipe at terminal, $ floats away unnoticed
    wline(d, [(760, 640), (760, 460)], 9, BLACK)  # stand
    wrect(d, 700, 380, 880, 470, 7, BLACK, fill='white')
    wline(d, [(715, 405), (865, 405)], 6, BLACK)  # slot
    st = stick(d, 430, 640, 230, 'smile', arms_abs=[(660, 420), (520, 540)])
    wrect(d, 645, 400, 700, 435, 5, BLUE, fill=(200, 215, 250))  # card
    for sx, sy in ((950, 330), (1030, 250), (1100, 180)):
        dollar(d, sx, sy, 34)
    motion(d, 915, 350, -0.6, 2, 22)
    ground(d, 640)


def s_4_12(d):  # merchant gives money to smiling bank behind counter
    wline(d, [(640, 520), (1080, 520)], 9, BLACK)
    wrect(d, 680, 520, 1040, 650, 7, BLACK)
    bank(d, 880, 520, 280, 190, fk='smile', fat=False, door=False, cols=False)
    st = stick(d, 380, 650, 230, 'frown', arms_abs=[(560, 480), (470, 560)])
    bill(d, 600, 470, 95, 52)
    ground(d, 650)


def s_4_19(d):  # empty pockets figure + fat happy bank big grin
    st = stick(d, 350, 620, 230, 'frown')
    for s in (-1, 1):
        wline(d, [(350 + s * 16, 548), (350 + s * 50, 560), (350 + s * 42, 598)],
              5, BLACK)
    bank(d, 880, 580, 420, 280, fk='grin', fat=True)
    ground(d, 630)


def s_4_26(d):  # 1 coin in, many coins out to suited figures
    bank(d, 620, 560, 320, 230, door=False)
    st = stick(d, 220, 620, 190, 'smile', arms_abs=[(360, 460), (300, 540)])
    coin(d, 395, 450, 22)
    arrow(d, (420, 450), (470, 450), 6, BLACK)
    for k, (tx, ty) in enumerate([(1000, 350), (1060, 450), (1010, 550)]):
        arrow(d, (790, 440), (tx - 60, ty), 6, BLACK)
        coin(d, tx - 30, ty, 20)
    for fx, fy in ((1100, 420), (1160, 540), (1080, 660)):
        st2 = stick(d, fx, fy, 120, 'grin')
        wline(d, [(fx - 12, fy - 78), (fx, fy - 60), (fx + 12, fy - 78)], 4, BLACK)  # tie/suit V
    ground(d, 660)


def s_4_33(d):  # tiny arrow to figure, huge arrow to fat bank
    st = stick(d, 280, 600, 200, 'frown')
    arrow(d, (430, 460), (350, 470), 6, BLACK, 18)
    coin(d, 455, 458, 16)
    bank(d, 920, 580, 380, 260, fk='grin', fat=True)
    arrow(d, (560, 330), (790, 380), 16, GREEN, 50)
    moneybag(d, 510, 320, 48)
    ground(d, 620)


def s_4_40(d):  # pit trap, bank behind bush
    ground(d, 600)
    wellipse(d, 640, 612, 190, 42, 8, BLACK, fill=(80, 80, 80))
    excl(d, 640, 520, 56, RED)
    st = stick(d, 330, 600, 210, 'confused', arms=((-0.28, -0.05), (0.3, -0.1)))
    qmark(d, 420, 320, 56)
    # bush with bank peeking
    bank(d, 1040, 520, 200, 130, fk='grin', sign=False, door=False, cols=False)
    pts = arcpts(1020, 600, 170, 90, 180, 360, 16)
    wline(d, pts + [(1190, 600), (850, 600)], 7, GREEN)
    for k in range(5):
        warc(d, 880 + k * 70, 545 - (k % 2) * 28, 26, 20, 180, 360, 5, GREEN)


def s_4_47(d):  # hypnotized at phone, bank puppet master above
    bank(d, 640, 230, 260, 150, fk='grin', sign=False, door=False, cols=False)
    # control bar + strings
    wline(d, [(480, 250), (800, 250)], 8, BROWN)
    st = stick(d, 640, 660, 230, 'hypno', arms_abs=[(540, 480), (760, 470)])
    for hx in (540, 760, 640):
        wline(d, [(hx, 255), (hx, 470 if hx != 640 else 440)], 3, GRAY)
    phone(d, 760, 450, 76, 130)
    spiral(d, 760, 445, 30, 3, 4)
    ground(d, 660)


def s_4_54(d):  # dead piggy bank, figure looks away
    piggy(d, 800, 480, 190, fk='xeyes')
    st = stick(d, 280, 640, 230, 'frown', arms=((-0.3, 0.1), (0.18, 0.25)))
    # looking away: face drawn already; add small turn line
    ground(d, 670)


def s_5_01(d):  # phone screen: $ + cart, figure staring
    phone(d, 800, 380, 280, 470)
    dollar(d, 800, 280, 80)
    # cart
    wline(d, [(720, 420), (750, 420), (775, 500), (870, 500), (890, 435)], 6, BLACK)
    wline(d, [(750, 435), (893, 435)], 5, BLACK)
    wcircle(d, 790, 525, 12, 5, BLACK)
    wcircle(d, 855, 525, 12, 5, BLACK)
    st = stick(d, 330, 660, 240, 'wide', arms=((0.3, -0.05), (0.32, 0.12)))
    ground(d, 660)


def s_5_08(d):  # pie chart with crude food/clothes/gas icons
    cx, cy, r = 640, 380, 240
    wcircle(d, cx, cy, r, 9, BLACK)
    for a in (90, 210, 330):
        ar = math.radians(a)
        wline(d, [(cx, cy), (cx + r * math.cos(ar), cy + r * math.sin(ar))], 7, BLACK)
    # apple (food) top-left
    ax, ay = cx - 100, cy - 70
    wcircle(d, ax, ay, 42, 6, RED)
    wline(d, [(ax, ay - 40), (ax + 10, ay - 70)], 5, BROWN)
    # shirt (clothes) top-right
    sx, sy = cx + 100, cy - 70
    wline(d, [(sx - 45, sy - 30), (sx - 20, sy - 45), (sx, sy - 30), (sx + 20, sy - 45),
              (sx + 45, sy - 30), (sx + 30, sy - 5), (sx + 30, sy + 40),
              (sx - 30, sy + 40), (sx - 30, sy - 5), (sx - 45, sy - 30)], 5, BLUE)
    # gas pump (bottom)
    gx, gy = cx, cy + 110
    wrect(d, gx - 30, gy - 35, gx + 30, gy + 45, 5, BLACK)
    wline(d, [(gx + 30, gy - 20), (gx + 55, gy - 35), (gx + 55, gy)], 4, BLACK)
    ground(d, 670)


def s_5_15(d):  # maze of doors, tiny chest at the end, lost figure
    wrect(d, 180, 140, 1100, 620, 9, BLACK)
    wline(d, [(400, 140), (400, 480)], 8, BLACK)
    wline(d, [(620, 280), (620, 620)], 8, BLACK)
    wline(d, [(840, 140), (840, 480)], 8, BLACK)
    wline(d, [(400, 480), (560, 480)], 8, BLACK)
    wline(d, [(840, 480), (1000, 480)], 8, BLACK)
    for dx_, dy_ in ((400, 300), (620, 430), (840, 300)):
        wrect(d, dx_ - 22, dy_ - 60, dx_ + 22, dy_ + 60, 5, BROWN, fill=(235, 215, 180))
        wcircle(d, dx_ + 10, dy_, 5, 4, BLACK, fill=BLACK, amp=1)
    chest(d, 1000, 560, 90, 60)
    st = stick(d, 290, 600, 160, 'confused')
    qmark(d, 290, 380, 48)


def s_5_22(d):  # phone shoots lightning notifications at scared figure
    phone(d, 350, 350, 170, 300)
    excl(d, 350, 320, 60, RED)
    for ang in (-0.4, 0.0, 0.5):
        lightning(d, (450, 330 + ang * 120), 80, 1.2 + ang * 0.3, ORANGE)
    st = stick(d, 920, 640, 240, 'shock', arms=((-0.3, -0.2), (0.34, -0.18)))
    sweat(d, 1000, 380, 4)
    ground(d, 640)


def s_5_29(d):  # frozen figure, red squiggles, small laughing bank
    st = stick(d, 560, 620, 250, 'wide', arms=((-0.3, 0.05), (0.3, 0.05)))
    for k in range(7):
        a = k * 0.9
        sx, sy = 560 + 240 * math.cos(a), 430 + 200 * math.sin(a)
        pts = [(sx + t * 16, sy + (12 if t % 2 else -12)) for t in range(6)]
        wline(d, pts, 5, RED, amp=1.5)
    bank(d, 1100, 660, 190, 130, fk='grin', sign=False, door=False, cols=False)
    ground(d, 660)


def s_5_36(d):  # rising graph, smiley bank top, crying figure bottom
    arrow(d, (260, 560), (980, 220), 11, BLACK, 38)
    wline(d, [(260, 580), (260, 200)], 8, BLACK)
    wline(d, [(240, 560), (1000, 560)], 8, BLACK)
    bank(d, 1080, 200, 180, 120, fk='smile', sign=False, door=False, cols=False)
    stick(d, 380, 680, 150, 'cry')
    ground(d, 680)


def s_5_43(d):  # wide eyes, $ floating around head
    st = stick(d, W / 2, 650, 260, 'wide')
    hx, hy = st['head']
    for k in range(6):
        a = k * math.pi / 3
        dollar(d, hx + 150 * math.cos(a), hy + 110 * math.sin(a) - 10, 36)
    ground(d, 650)


def s_5_50(d):  # drowning in $ papers
    for k in range(12):
        px, py = R.uniform(180, 1100), R.uniform(430, 640)
        wrect(d, px, py, px + 130, py + 75, 5, BLACK, fill='white')
        dollar(d, px + 65, py + 38, 26)
    st = stick(d, 640, 560, 220, 'shock', arms=((-0.36, -0.22), (0.36, -0.22)))
    d.polygon([(320, 560), (960, 560), (960, 700), (320, 700)], fill='white')
    wline(d, [(300, 560), (980, 560)], 6, BLACK, amp=5)
    for k in range(4):
        px = 360 + k * 160
        wrect(d, px, 580, px + 130, 655, 5, BLACK, fill='white')
        dollar(d, px + 65, 618, 26)


def s_5_57(d):  # graph up + frowning figure
    wline(d, [(300, 580), (300, 220)], 8, BLACK)
    wline(d, [(280, 560), (940, 560)], 8, BLACK)
    arrow(d, (320, 540), (900, 260), 10, RED, 36)
    stick(d, 1080, 640, 230, 'frown')
    ground(d, 640)


def s_6_04(d):  # suited figure hands chain to smaller sad figure
    st = stick(d, 420, 620, 250, 'grin', arms_abs=[(580, 480), (340, 540)])
    wline(d, [(408, 452), (420, 490), (432, 452)], 5, BLACK)  # suit tie
    tophat(d, 420, 420 - 47, 54)
    st2 = stick(d, 900, 620, 170, 'frown', arms_abs=[(790, 510), (980, 560)])
    # chain of small ellipses between hands
    for k in range(6):
        t = k / 5
        wellipse(d, 580 + (790 - 580) * t, 480 + (510 - 480) * t + 10 * math.sin(t * 6),
                 16, 10, 4, GRAY)
    ground(d, 620)


def s_6_11(d):  # phone alert, scared figure reaching
    phone(d, 880, 360, 220, 380)
    # alert triangle
    wline(d, [(880, 260), (820, 370), (940, 370), (880, 260)], 7, RED)
    excl(d, 880, 335, 40, RED)
    st = stick(d, 360, 650, 240, 'shock', arms_abs=[(560, 430), (300, 560)])
    sweat(d, 430, 380, 3)
    ground(d, 650)


def s_6_18(d):  # grabbing rope that loops into a trap
    st = stick(d, 320, 630, 230, 'smile', arms_abs=[(470, 450), (450, 510)])
    pts = arcpts(800, 420, 180, 150, 180, 360, 18)
    wline(d, [(470, 450)] + pts, 7, BROWN)
    # loop noose at end
    wcircle(d, 980, 480, 60, 7, BROWN)
    excl(d, 980, 360, 50, RED)
    ground(d, 630)


def s_6_25(d):  # locked folder, hand pushes figure away
    folder(d, 480, 380, 300, 200)
    st = stick(d, 1000, 640, 220, 'frown', arms_abs=[(870, 480), (1110, 520)])
    # big hand from left pushing: palm + fingers
    wellipse(d, 800, 470, 55, 40, 6, BLACK, fill='white')
    for k in range(4):
        wline(d, [(840 + 6 * k, 445 + k * 16), (885 + 6 * k, 440 + k * 18)], 6, BLACK)
    arrow(d, (880, 540), (1010, 560), 7, RED)
    ground(d, 640)


def s_6_32(d):  # manila folder w/ lock, hand reaching
    folder(d, 620, 400, 360, 240)
    # reaching arm from right
    wline(d, [(1150, 620), (980, 530), (850, 480)], 9, BLACK)
    for k in range(3):
        wline(d, [(850, 480), (815 - k * 4, 462 + k * 14)], 6, BLACK)
    ground(d, 650)


def s_6_39(d):  # three $ boxes, arrows at sad figure
    for k, bx in enumerate((260, 560, 860)):
        wrect(d, bx, 200, bx + 170, 340, 7, BLACK, fill='white')
        dollar(d, bx + 85, 270, 48)
        arrow(d, (bx + 85, 360), (640 + (k - 1) * 60, 480), 7, RED)
    stick(d, 640, 660, 200, 'frown')
    ground(d, 660)


def s_6_46(d):  # wallet w/ coins flying out, sad face
    wx, wy = 600, 480
    wrect(d, wx - 170, wy - 90, wx + 170, wy + 90, 8, BROWN, fill=(225, 195, 150))
    wline(d, [(wx - 170, wy - 30), (wx + 170, wy - 30)], 6, BROWN)
    face(d, wx, wy + 25, 52, 'frown')
    for k, (cx_, cy_) in enumerate([(820, 330), (900, 250), (980, 180), (760, 240)]):
        coin(d, cx_, cy_, 24)
        motion(d, cx_ - 40, cy_ + 18, -0.5, 2, 18)
    ground(d, 650)


def s_6_53(d):  # holding belly, shocked open mouth
    st = stick(d, W / 2, 650, 260, 'shock',
               arms_abs=[(W / 2 - 60, 480), (W / 2 + 60, 480)])
    wellipse(d, W / 2, 490, 55, 40, 5, BLACK)
    ground(d, 650)


def s_7_00(d):  # score dial happy->sad, figure under magnifier
    cx, cy = 640, 380
    warc(d, cx, cy, 260, 260, 180, 360, 10, BLACK)
    wline(d, [(cx - 260, cy), (cx + 260, cy)], 8, BLACK)
    for adeg in (210, 240, 270, 300, 330):
        ar = math.radians(adeg)
        wline(d, [(cx + 225 * math.cos(ar), cy + 225 * math.sin(ar)),
                  (cx + 258 * math.cos(ar), cy + 258 * math.sin(ar))], 5, BLACK)
    # needle pointing right-ish (bad)
    arrow(d, (cx, cy), (cx + 180, cy - 95), 9, RED, 26)
    # happy face left end, sad face right end
    wcircle(d, cx - 310, cy - 10, 34, 5, GREEN)
    face(d, cx - 310, cy - 10, 34, 'smile')
    wcircle(d, cx + 310, cy - 10, 34, 5, RED)
    face(d, cx + 310, cy - 10, 34, 'frown')
    stick(d, cx, 660, 150, 'confused')
    magnifier(d, cx + 60, 520, 60, 40)


def s_7_07(d):  # low score gets big bag, high score gets empty bag
    for px, needle, bag_big in ((360, 200, True), (920, 340, False)):
        warc(d, px, 300, 110, 110, 180, 360, 7, BLACK)
        wline(d, [(px - 110, 300), (px + 110, 300)], 6, BLACK)
        ar = math.radians(needle)
        arrow(d, (px, 300), (px + 80 * math.cos(ar), 300 + 80 * math.sin(ar)), 6, RED, 18)
        st = stick(d, px, 640, 180, 'smile' if bag_big else 'frown')
        if bag_big:
            moneybag(d, px + 120, 580, 60)
        else:
            # deflated bag: droopy blob
            wline(d, [(px + 90, 620), (px + 110, 580), (px + 150, 585),
                      (px + 165, 622), (px + 90, 620)], 6, BLACK)
    ground(d, 640)


def s_7_14(d):  # desk, clicking mouse, ? overhead
    desk(d, 620, 540, 320)
    st = stick(d, 520, 540, 200, 'confused', arms_abs=[(660, 525), (430, 520)])
    wellipse(d, 680, 528, 26, 17, 5, BLACK, fill='white')  # mouse
    wline(d, [(680, 545), (740, 560)], 3, GRAY)  # cable
    qmark(d, 520, 250, 70)
    ground(d, 640)


def s_7_21(d):  # smiling figure + big piggy bank with $
    st = stick(d, 360, 630, 230, 'smile', arms=((0.3, -0.05), (-0.25, 0.2)))
    piggy(d, 820, 500, 180)
    dollar(d, 820, 500, 80, GREEN)
    ground(d, 660)


def s_7_28(d):  # bank pays money outward to many figures
    bank(d, 640, 480, 300, 210, door=False)
    targets = [(220, 300), (190, 560), (1060, 300), (1090, 560), (640, 130)]
    for tx, ty in targets:
        arrow(d, (640, 360), (tx + (40 if tx < 640 else -40), ty), 6, GREEN)
        coin(d, tx, ty, 22)
    for fx, fy in ((150, 660), (400, 680), (880, 680), (1130, 660)):
        stick(d, fx, fy, 130, 'smile')
    ground(d, 690)


def s_7_35(d):  # fat bank w/ coin pile, confused figure
    bank(d, 460, 560, 400, 260, fk='grin', fat=True)
    for k in range(14):
        coin(d, 460 + R.uniform(-220, 220), 600 + R.uniform(-10, 30), 22)
    st = stick(d, 1000, 630, 220, 'confused')
    qmark(d, 1090, 330, 60)
    ground(d, 650)


def s_7_42(d):  # squinting at tiny scribbles with magnifier
    wrect(d, 640, 280, 980, 560, 7, BLACK, fill='white')
    for k in range(7):
        yy = 320 + k * 32
        wline(d, [(670 + R.uniform(0, 10) + t * 14, yy + R.uniform(-3, 3))
                  for t in range(int(18 - R.uniform(0, 8)))], 2, GRAY, amp=2)
    st = stick(d, 360, 640, 240, 'confused', arms_abs=[(560, 430), (300, 540)])
    magnifier(d, 600, 420, 56, 140)
    ground(d, 640)


def s_7_49(d):  # crying figure, coins fly to grinning bank
    st = stick(d, 300, 630, 230, 'cry')
    bank(d, 950, 580, 360, 250, fk='grin', fat=True)
    for k, t in enumerate((0.15, 0.4, 0.65)):
        cx_ = 360 + (760 - 360) * t
        cy_ = 540 - 120 * math.sin(t * math.pi)
        coin(d, cx_, cy_, 22)
        motion(d, cx_ - 36, cy_ + 12, -0.3, 2, 18)
    ground(d, 630)


def s_7_56(d):  # small poor figure vs giant laughing bank
    st = stick(d, 280, 640, 150, 'frown')
    for s in (-1, 1):
        wline(d, [(280 + s * 11, 592), (280 + s * 34, 600), (280 + s * 28, 626)],
              4, BLACK)
    bank(d, 830, 640, 560, 420, fk='grin', fat=True)
    ground(d, 645)


def s_8_03(d):  # vault door w/ huge ?, figure reaching
    vaultdoor(d, 800, 380, 200, sign=False)
    qmark(d, 800, 380, 130)
    st = stick(d, 300, 650, 240, 'confused', arms_abs=[(500, 430), (240, 560)])
    ground(d, 650)


def s_8_10(d):  # bank with $ eyes + people trapped in glass jar
    bank(d, 420, 600, 400, 280, fk='dollar')
    # glass jar
    jx = 950
    wrect(d, jx - 150, 320, jx + 150, 620, 8, (100, 140, 180))
    wrect(d, jx - 160, 285, jx + 160, 320, 7, GRAY, fill=(210, 210, 210))
    for fx, fy in ((jx - 70, 610), (jx + 60, 610), (jx, 600)):
        stick(d, fx, fy, 130, 'frown', arms=((-0.25, -0.3), (0.25, -0.3)))
    ground(d, 620)


def s_8_17(d):  # vacuum-bank sucks coins from pockets
    # bank body up top with hose
    bank(d, 850, 300, 300, 190, fk='grin', sign=True, door=False, cols=False)
    hose_a = [(720, 280), (520, 300), (420, 420), (430, 520)]
    hose_b = [(720, 330), (560, 350), (470, 440), (480, 530)]
    wline(d, hose_a, 9, GRAY)
    wline(d, hose_b, 9, GRAY)
    st = stick(d, 420, 660, 230, 'shock')
    for px, py in ((450, 560), (490, 470), (560, 380)):
        coin(d, px, py, 18)
    ground(d, 660)


def s_8_24(d):  # lab-coat figures + hypno-spiral phone inside bank
    wrect(d, 140, 120, 1140, 660, 10, BLACK)
    wline(d, [(100, 120), (640, 40), (1180, 120)], 9, BLACK)
    phone(d, 640, 380, 200, 340)
    spiral(d, 640, 380, 85, 4, 6)
    for fx, fl in ((320, 1), (960, -1)):
        st = stick(d, fx, 640, 200, 'grin',
                   arms_abs=[(fx + fl * 140, 420), (fx - fl * 40, 540)])
        # lab coat: triangle-ish outline
        wline(d, [(fx - 30, 500), (fx - 38, 620)], 5, GRAY)
        wline(d, [(fx + 30, 500), (fx + 38, 620)], 5, GRAY)


def s_8_31(d):  # bank splits dollar bill: big chunk vs sliver
    bank(d, 380, 540, 320, 220, fk='grin', fat=True, door=False, cols=False)
    # big piece of bill
    wrect(d, 560, 380, 860, 530, 7, BLACK, fill=PALEGREEN)
    wline(d, [(860, 380), (845, 410), (865, 445), (848, 480), (862, 530)], 6, BLACK)
    dollar(d, 700, 455, 60)
    # tiny sliver
    wline(d, [(940, 400), (965, 395), (958, 520), (935, 522), (940, 400)], 5, BLACK)
    st = stick(d, 1080, 650, 200, 'frown', arms_abs=[(965, 470), (1180, 560)])
    ground(d, 650)


def s_8_38(d):  # rich figure holds bank like a toy
    st = stick(d, 560, 660, 380, 'grin', arms_abs=[(820, 360), (330, 480)])
    tophat(d, 560, 660 - 380 + 380 * 0.15 - 380 * 0.15 - 2, 80)
    bank(d, 890, 380, 150, 100, sign=True, door=False, cols=False)
    ground(d, 660)


def s_8_45(d):  # money into boxes (chart up / tree / store), arrows up
    st = stick(d, 240, 640, 230, 'smile', arms_abs=[(400, 470), (380, 530)])
    bill(d, 450, 470, 90, 50)
    boxes = [(540, 'chart'), (790, 'tree'), (1040, 'store')]
    for bx, icon in boxes:
        wrect(d, bx - 90, 420, bx + 90, 600, 7, BLACK, fill='white')
        arrow(d, (bx, 380), (bx, 280), 9, GREEN, 30)
        if icon == 'chart':
            wline(d, [(bx - 55, 560), (bx - 20, 510), (bx + 5, 535), (bx + 55, 460)],
                  6, GREEN)
        elif icon == 'tree':
            wline(d, [(bx, 580), (bx, 520)], 7, BROWN)
            wcircle(d, bx, 490, 42, 6, GREEN)
        else:
            wrect(d, bx - 45, 500, bx + 45, 580, 5, BLACK)
            wline(d, [(bx - 55, 500), (bx, 460), (bx + 55, 500)], 6, RED)
    ground(d, 640)


def s_8_52(d):  # excited figure pointing at arrow on a screen
    wrect(d, 640, 200, 1100, 500, 9, BLACK, fill='white')
    wline(d, [(870, 500), (870, 560)], 8, BLACK)
    wline(d, [(790, 560), (950, 560)], 8, BLACK)
    arrow(d, (720, 350), (1010, 350), 14, RED, 46)
    # play-button triangle under arrow
    wline(d, [(830, 400), (830, 470), (905, 435), (830, 400)], 6, BLACK)
    st = stick(d, 330, 650, 250, 'wide', arms_abs=[(560, 340), (260, 540)])
    excl(d, 330, 280, 60, RED)
    ground(d, 650)


# ----------------------------------------------------------------------- run
SCENES = [
    ('0.00', s_0_00), ('0.07', s_0_07), ('0.14', s_0_14), ('0.21', s_0_21),
    ('0.28', s_0_28), ('0.35', s_0_35), ('0.42', s_0_42), ('0.49', s_0_49),
    ('0.56', s_0_56), ('1.03', s_1_03), ('1.10', s_1_10), ('1.17', s_1_17),
    ('1.24', s_1_24), ('1.31', s_1_31), ('1.38', s_1_38), ('1.45', s_1_45),
    ('1.52', s_1_52), ('1.59', s_1_59), ('2.06', s_2_06), ('2.13', s_2_13),
    ('2.20', s_2_20), ('2.27', s_2_27), ('2.34', s_2_34), ('2.41', s_2_41),
    ('2.48', s_2_48), ('2.55', s_2_55), ('3.02', s_3_02), ('3.09', s_3_09),
    ('3.16', s_3_16), ('3.23', s_3_23), ('3.30', s_3_30), ('3.37', s_3_37),
    ('3.44', s_3_44), ('3.51', s_3_51), ('3.58', s_3_58), ('4.05', s_4_05),
    ('4.12', s_4_12), ('4.19', s_4_19), ('4.26', s_4_26), ('4.33', s_4_33),
    ('4.40', s_4_40), ('4.47', s_4_47), ('4.54', s_4_54), ('5.01', s_5_01),
    ('5.08', s_5_08), ('5.15', s_5_15), ('5.22', s_5_22), ('5.29', s_5_29),
    ('5.36', s_5_36), ('5.43', s_5_43), ('5.50', s_5_50), ('5.57', s_5_57),
    ('6.04', s_6_04), ('6.11', s_6_11), ('6.18', s_6_18), ('6.25', s_6_25),
    ('6.32', s_6_32), ('6.39', s_6_39), ('6.46', s_6_46), ('6.53', s_6_53),
    ('7.00', s_7_00), ('7.07', s_7_07), ('7.14', s_7_14), ('7.21', s_7_21),
    ('7.28', s_7_28), ('7.35', s_7_35), ('7.42', s_7_42), ('7.49', s_7_49),
    ('7.56', s_7_56), ('8.03', s_8_03), ('8.10', s_8_10), ('8.17', s_8_17),
    ('8.24', s_8_24), ('8.31', s_8_31), ('8.38', s_8_38), ('8.45', s_8_45),
    ('8.52', s_8_52),
]


def main():
    for i, (ts, fn) in enumerate(SCENES):
        R.seed(i * 991 + 17)
        img = Image.new('RGB', (W, H), 'white')
        d = ImageDraw.Draw(img)
        fn(d)
        img.save(os.path.join(OUT, ts + '.png'))
        print('wrote', ts + '.png')
    # contact sheet for quick review
    tw, th = 256, 144
    cols, rows = 7, math.ceil(len(SCENES) / 7)
    sheet = Image.new('RGB', (cols * tw, rows * th), 'white')
    for i, (ts, _) in enumerate(SCENES):
        im = Image.open(os.path.join(OUT, ts + '.png')).resize((tw, th))
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    sheet.save(os.path.join(OUT, 'contact_sheet.png'))
    print('wrote contact_sheet.png')


if __name__ == '__main__':
    main()
