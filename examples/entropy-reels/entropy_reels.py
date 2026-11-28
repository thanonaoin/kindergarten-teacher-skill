#!/usr/bin/env python3
"""ทำไมห้องรกเอง (เอนโทรปี) Reels 1080x1920
python entropy_reels.py video out.mp4        (SCALE=0.5 สำหรับพรีวิว)
python entropy_reels.py sheet out.png t1 t2 ..."""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 24, 28.0
SCALE = float(os.environ.get("SCALE", "1")); SS = 2
FONT = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
INK = (38, 30, 48); WHITE = (255, 255, 255); BG = (255, 241, 204); FLOOR = (238, 196, 140)
TEAL = (70, 190, 190); PURPLE = (170, 110, 235); RED = (235, 70, 80); BLUE = (90, 170, 255)
YEL = (255, 214, 60); GREEN = (60, 170, 90)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, u): return a + (b - a) * u
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def back(u): u = clamp(u); c = 1.70158; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def ell(cx, cy, rx, ry, n=16): return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
def rot(pts, a, ox, oy, s=1):
    ca, sa = math.cos(a), math.sin(a)
    return [(ox + (x * ca - y * sa) * s, oy + (x * sa + y * ca) * s) for x, y in pts]

_f = {}
def font(sz):
    sz = max(8, int(sz))
    if sz not in _f: _f[sz] = ImageFont.truetype(FONT, sz)
    return _f[sz]

class Cv:
    def __init__(s, t):
        s.t = t; s.k = SCALE * SS; s.off = (0, 0)
        s.im = Image.new("RGB", (round(W * s.k), round(H * s.k)), BG)
        s.d = ImageDraw.Draw(s.im)
    def rng(s, seed): return random.Random(seed * 131 + int(s.t * 8))  # เส้นสั่น 8 fps
    def pt(s, p): return ((p[0] + s.off[0]) * s.k, (p[1] + s.off[1]) * s.k)
    def line(s, pts, w=9, col=INK):
        p = [s.pt(q) for q in pts]
        s.d.line(p, fill=col, width=max(1, round(w * s.k)), joint="curve")
        r = w * s.k / 2
        for q in (p[0], p[-1]): s.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)
    def poly(s, pts, fill=None, out=INK, w=8, seed=0, wob=3):
        rr = s.rng(seed)
        pw = [(x + rr.uniform(-wob, wob), y + rr.uniform(-wob, wob)) for x, y in pts]
        if fill: s.d.polygon([s.pt(q) for q in pw], fill=fill)
        if out: s.line(pw + [pw[0]], w, out)
    def text(s, x, y, txt, size=70, fill=WHITE, sw=10, stroke=INK):
        lines = txt.split("\n"); lh = size * 1.18; y0 = y - lh * (len(lines) - 1) / 2
        for i, ln in enumerate(lines):
            s.d.text((x * s.k, (y0 + i * lh) * s.k), ln, font=font(size * s.k), fill=fill,
                     stroke_width=round(sw * s.k), stroke_fill=stroke, anchor="mm")

def track(t, keys, hop=True):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            u = ease((t - a[0]) / (b[0] - a[0]))
            h = math.sin(math.pi * u) * min(220, math.hypot(b[1] - a[1], b[2] - a[2]) * 0.5) if hop else 0
            return lerp(a[1], b[1], u), lerp(a[2], b[2], u) - h, lerp(a[3], b[3], u)
    return keys[-1][1:]

def jelly(t, evs, amp=.35):
    e = max([x for x in evs if x <= t], default=None)
    if e is None: return 1, 1
    d = t - e; k = amp * math.exp(-d * 6) * math.sin(d * 28)
    return 1 + k, 1 - k
SHAKES = [4.3, 6.0, 18.8, 21.0]
def shake(t):
    dx = dy = 0
    for e in SHAKES:
        if t >= e:
            a = 16 * math.exp(-(t - e) * 7); dx += a * math.sin((t - e) * 70); dy += a * 0.6 * math.cos((t - e) * 55)
    return dx, dy
def pop_text(c, t, t0, txt, x, y, size=90, col=YEL, dur=0.9):
    if t0 <= t < t0 + dur:
        c.text(x, y, txt, size * clamp(back((t - t0) / 0.2), 0.2, 1.3) * (1 - 0.3 * ease((t - t0 - dur + 0.2) / 0.2)), col, 12)
def bubble(c, t, t0, t1, x, y, txt, size=54):
    if t0 <= t < t1:
        sc = clamp(back((t - t0) / 0.25), 0.2, 1.2); w = (len(txt) * size * 0.52 + 70) * sc; h = size * 1.9 * sc
        c.poly([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], WHITE, INK, 7, 77, 3)
        c.poly([(x - 30, y + h / 2 - 2), (x - 5, y + h / 2 - 2), (x - 40, y + h / 2 + 45)], WHITE, INK, 7, 78, 2)
        c.text(x, y, txt, size * sc, INK, 0)

# ---------- ตัวละคร ----------
def human(c, x, y, mood="smug", t=0, sx=1, sy=1, ang=0):
    ca, sa = math.cos(ang), math.sin(ang)
    def X(px, py):
        px *= sx; py *= sy
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    P = lambda pts: [X(*p) for p in pts]
    run = mood == "sweat"
    bob = math.sin(t * 14) * 10 if run else math.sin(t * 3) * 3
    sw = math.sin(t * 14) * 25 if run else 0
    c.line(P([(-30, -150 + bob), (-40 + sw, -6)]), 14); c.line(P([(30, -150 + bob), (40 - sw, -6)]), 14)
    c.poly(P(ell(-52 + sw, -6, 28, 14, 10)), WHITE, INK, 6, 1, 2); c.poly(P(ell(52 - sw, -6, 28, 14, 10)), WHITE, INK, 6, 2, 2)
    c.poly(P([(-62, -280 + bob), (62, -280 + bob), (78, -150 + bob), (-78, -150 + bob)]), TEAL, INK, 8, 3, 3)
    arm = {"smug": (25, 25), "shock": (150 + 25 * math.sin(t * 22), 150 - 25 * math.sin(t * 22)),
           "sweat": (40 + 35 * math.sin(t * 14), 40 - 35 * math.sin(t * 14)), "dead": (10, 10)}[mood]
    for s_, a in ((-1, arm[0]), (1, arm[1])):
        r = math.radians(a); sh = (s_ * 62, -265 + bob)
        tip = (sh[0] + s_ * 130 * math.sin(r), sh[1] + 130 * math.cos(r))
        c.line(P([sh, tip]), 13); c.poly(P(ell(tip[0], tip[1], 15, 15, 8)), WHITE, INK, 6, 5, 1)
    hy = -370 + bob; ex = 40
    c.poly(P(ell(0, hy, 100, 96, 22)), WHITE, INK, 9, 7, 3)
    if mood == "smug":
        for s_ in (-1, 1):
            c.poly(P(ell(s_ * ex, hy - 8, 24, 24, 12)), WHITE, INK, 6, 8 + s_, 1)
            c.poly(P(ell(s_ * ex + 6, hy - 2, 9, 9, 8)), INK, None, 0, 9, 0)
            c.line(P([(s_ * ex - 30, hy - 30), (s_ * ex + 28, hy - 26)]), 10)
        c.line(P([(-30, hy + 45), (0, hy + 58), (40, hy + 36)]), 9)
    elif mood == "shock":
        for s_ in (-1, 1):
            c.poly(P(ell(s_ * ex, hy - 8, 32, 34, 14)), WHITE, INK, 6, 8 + s_, 1)
            c.poly(P(ell(s_ * ex, hy - 8, 6, 6, 8)), INK, None, 0, 9, 0)
            c.line(P([(s_ * ex - 26, hy - 58), (s_ * ex + 26, hy - 62)]), 8)
        c.poly(P(ell(0, hy + 55, 24, 32, 12)), INK, INK, 6, 10, 2)
    elif mood == "sweat":
        for s_ in (-1, 1):
            c.poly(P(ell(s_ * ex, hy - 6, 20, 20, 12)), WHITE, INK, 6, 8 + s_, 1)
            c.poly(P(ell(s_ * ex, hy - 4, 8, 8, 8)), INK, None, 0, 9, 0)
            c.line(P([(s_ * ex + s_ * 22, hy - 46), (s_ * ex - s_ * 22, hy - 26)]), 9)
        c.line(P([(-34, hy + 50), (-17, hy + 42), (0, hy + 52), (17, hy + 42), (34, hy + 50)]), 8)
        for i in range(3):
            yy = hy - 70 + ((t * 260 + i * 70) % 160); xx = 110 if i % 2 else -110
            c.poly(P(ell(xx, yy, 9, 13, 8)), BLUE, INK, 4, 20 + i, 1)
    else:
        for s_ in (-1, 1):
            e = s_ * ex
            c.line(P([(e - 18, hy - 22), (e + 18, hy + 14)]), 9); c.line(P([(e - 18, hy + 14), (e + 18, hy - 22)]), 9)
        c.poly(P(ell(0, hy + 56, 28, 16, 12)), INK, INK, 6, 10, 2)
        c.poly(P([(-8, hy + 60), (26, hy + 60), (24, hy + 98), (-6, hy + 98)]), (255, 120, 150), INK, 6, 11, 2)

def gremlin(c, x, y, t=0, look=(0, 0), arms=0, sx=1, sy=1):
    X = lambda px, py: (x + px * sx, y + 100 + (py - 100) * sy)
    P = lambda pts: [X(*p) for p in pts]
    b = math.sin(t * 8) * 6
    c.poly(P(ell(-40, 100, 28, 16, 10)), PURPLE, INK, 7, 1, 2); c.poly(P(ell(40, 100, 28, 16, 10)), PURPLE, INK, 7, 2, 2)
    pts = [((120 if i % 2 == 0 else 92) * math.cos(math.pi * i / 14), -10 + b + (120 if i % 2 == 0 else 92) * 0.95 * math.sin(math.pi * i / 14)) for i in range(28)]
    c.poly(P(pts), PURPLE, INK, 9, 3, 3)
    c.poly(P([(-62, -98 + b), (-48, -165 + b), (-22, -108 + b)]), YEL, INK, 7, 4, 2)
    c.poly(P([(62, -98 + b), (48, -165 + b), (22, -108 + b)]), YEL, INK, 7, 5, 2)
    for s_ in (-1, 1):
        w = math.sin(t * 16 + s_) * 40 * arms
        c.line(P([(s_ * 112, 10 + b), (s_ * 170, 0 + b - 50 * arms - w)]), 12)
    for s_ in (-1, 1):
        ex, ey = s_ * 42, -35 + b
        c.poly(P(ell(ex, ey, 34, 36, 14)), WHITE, INK, 6, 6 + s_, 1)
        n = max(1, math.hypot(*look))
        c.poly(P(ell(ex + look[0] / n * 13, ey + look[1] / n * 13, 14, 14, 8)), INK, None, 0, 9, 0)
    c.poly(P([(-72, 22 + b), (-36, 52 + b), (0, 60 + b), (36, 52 + b), (72, 22 + b), (36, 34 + b), (0, 38 + b), (-36, 34 + b)]), WHITE, INK, 6, 12, 2)
    for xi in (-40, -20, 0, 20, 40): c.line(P([(xi, 40 + b), (xi, 56 + b)]), 5)

# ---------- ของในห้อง ----------
SH = {
 "sock": [("p", [(-18, -55), (18, -55), (18, 8), (55, 20), (55, 52), (-18, 52)], (255, 130, 150)), ("l", [(-16, -32), (16, -32)], WHITE)],
 "cup": [("p", [(-30, -38), (30, -38), (22, 38), (-22, 38)], (120, 200, 255)), ("l", [(30, -22), (52, -14), (50, 10), (26, 16)], INK)],
 "book": [("p", [(-36, -46), (36, -46), (36, 46), (-36, 46)], (150, 220, 130)), ("l", [(-22, -46), (-22, 46)], INK), ("l", [(-6, -20), (22, -20)], INK)],
 "pizza": [("p", [(-42, -40), (42, -40), (0, 52)], YEL), ("l", [(-42, -40), (42, -40)], (190, 110, 50)), ("p", ell(-10, -14, 9, 9, 8), RED), ("p", ell(10, 6, 9, 9, 8), RED)],
 "phone": [("p", [(-24, -46), (24, -46), (24, 46), (-24, 46)], (80, 80, 100)), ("p", [(-18, -36), (18, -36), (18, 30), (-18, 30)], (170, 240, 255))],
}
def item(c, kind, x, y, a=0, s=1, seed=0):
    for sh in SH[kind]:
        if sh[0] == "p": c.poly(rot(sh[1], a, x, y, s), sh[2], INK, 6, seed, 2)
        else: c.line(rot(sh[1], a, x, y, s), 8 * s, sh[2])

KINDS = ["sock", "cup", "book", "pizza", "phone", "sock", "cup", "book"]; N = 8
TIDY = [(150 + i * 111, 1440, 0) for i in range(N)]
_r = random.Random(11)
MESS1 = [(_r.uniform(100, 980), _r.uniform(780, 1500), _r.uniform(-3, 3)) for _ in range(N)]
MESS2 = [(_r.uniform(100, 980), _r.uniform(780, 1500), _r.uniform(-3, 3)) for _ in range(N)]
def item_keys(i):
    s1 = 4.8 + 0.25 * i; ret = 15.5 + 0.4 * i; s2 = 18.6 + 0.2 * i
    return [(0, *TIDY[i]), (s1, *TIDY[i]), (s1 + .7, *MESS1[i]), (ret, *MESS1[i]), (ret + .5, *TIDY[i]), (s2, *TIDY[i]), (s2 + .6, *MESS2[i])]
HX = [(0, 300, 0, 0), (15.0, 300, 0, 0)] + [(15.5 + 0.4 * i, clamp(MESS1[i][0], 150, 950), 0, 0) for i in range(N)] + [(20.5, 560, 0, 0)]
GX = [(0, 1300, 1180, 0), (3.5, 1300, 1180, 0), (4.3, 760, 1180, 0)]

# ---------- ฉาก ----------
def bg(c):
    k = c.k
    c.d.rectangle([0, (1330 + c.off[1]) * k, W * k, H * k], fill=FLOOR); c.line([(0, 1330), (W, 1330)], 10)
    c.poly([(690, 560), (960, 560), (960, 820), (690, 820)], (190, 230, 255), INK, 9, 20, 3)
    c.line([(825, 560), (825, 820)], 8); c.line([(690, 690), (960, 690)], 8)
    c.poly(ell(190, 640, 70, 70, 18), WHITE, INK, 9, 21, 3)
    a = c.t * 2; c.line([(190, 640), (190 + 45 * math.cos(a), 640 + 45 * math.sin(a))], 7)

def room(c, t):
    for i in range(N):
        x, y, a = track(t, item_keys(i))
        item(c, KINDS[i], x, y, a * 0 + math.sin(t * 3 + i) * 0.05, 1.0, 30 + i)
    hx = track(t, HX, hop=False)[0]
    mood = "smug" if t < 6 else "shock" if t < 15 else "sweat" if t < 18.7 else "shock" if t < 21 else "dead"
    ang = -ease((t - 21) / 0.7) * math.pi / 2 if t >= 21 else 0
    hsx, hsy = jelly(t, [6.0, 18.8], .3)
    human(c, hx, 1290, mood, t, hsx, hsy, ang=ang)
    if mood in ("sweat", "dead"):
        cx, cy = (hx, 790) if mood == "sweat" else (hx - 300, 1180)
        for j in (-1, 0, 1):
            c.line([(cx + j * 70 + 14 * math.sin(i * 1.2 - t * 8), cy - i * 22) for i in range(8)], 8, (255, 100, 60))
    if 2.2 <= t < 3.5:  # แอบมองจากขอบจอ
        for ex in (996, 1070):
            c.poly(ell(ex, 1175, 32, 32, 12), WHITE, INK, 6, ex, 1); c.poly(ell(ex - 10, 1178, 11, 11, 8), INK, None, 0, 9, 0)
    if t >= 3.5:
        gx, gy, _ = track(t, GX)
        arms = 1 if (5 <= t < 7.5 or 18.6 <= t) else 0
        gsx, gsy = jelly(t, [4.3, 18.6, 21.0], .4)
        if t >= 21.5: gsx, gsy = 1 + .1 * math.sin(t * 12), 1 - .1 * math.sin(t * 12)
        gremlin(c, gx, gy, t, (hx - gx, -100), arms, gsx, gsy)
        if t < 7.5 and t > 4.3: c.text(gx, 950, "เอนโทรปี", 58, YEL, 10)
    pop_text(c, t, 4.3, "ตุ้บ!", 935, 1100, 100)
    pop_text(c, t, 6.0, "แว้ก!!", 330, 560, 110, RED)
    pop_text(c, t, 18.8, "อิอิ", 780, 960, 100, YEL)
    pop_text(c, t, 21.2, "ฟุ่บ...", 330, 1060, 90, WHITE)
    pop_text(c, t, 26.5, "เอนโทรปีชนะเสมอ!", 700, 960, 76, YEL, 1.5)
    bubble(c, t, 0.4, 3.4, max(hx, 430), 690, "ห้องฉันเนี้ยบที่สุดในโลก")
    bubble(c, t, 6.2, 7.5, max(hx, 430), 690, "ใครทำ!?")
    bubble(c, t, 19.2, 21.0, max(hx, 430), 690, "เมื่อกี้เพิ่งเก็บ!!")

def card(c, x0, y0, x1, y1, fill=WHITE):
    c.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, INK, 10, int(x0 + y0), 4)

def cutaway(c, t):
    u = t - 7.5
    human(c, 170, 1500, "shock", t, .55, .55)
    gsx, gsy = jelly(t, [7.5, 14.0], .3)
    gremlin(c, 900, 1400, t, (-1, -1), 1, .55 * gsx, .55 * gsy)
    pop_text(c, t, 9.2, "ฮ่าๆๆ", 900, 1290, 84, WHITE)
    pop_text(c, t, 14.1, "0 จริงดิ!?", 540, 1300, 84)
    if u < 3.5:
        lx = lerp(-500, 0, back(u / 0.6)); rx = lerp(500, 0, back((u - 1.2) / 0.6))
        card(c, 60 + lx, 560, 510 + lx, 1220)
        c.text(285 + lx, 630, "เรียบร้อย", 64, INK, 0)
        item(c, "sock", 285 + lx, 900, math.sin(t * 4) * 0.1, 2.0, 40)
        c.text(285 + lx, 1130, "1 แบบ", 110, GREEN, 0)
        if u > 1.2:
            card(c, 570 + rx, 560, 1020 + rx, 1220)
            c.text(795 + rx, 630, "รก", 64, INK, 0)
            rr = random.Random(5)
            for j in range(26):
                px = 620 + rr.random() * 350; py = 700 + rr.random() * 320
                item(c, "sock", px + rx + 12 * math.sin(t * 5 + j), py + 12 * math.cos(t * 4 + j * 2), rr.uniform(-3, 3) + t * 0.5, 0.6, j)
            c.text(795 + rx, 1130, "ล้านล้านล้าน\nแบบ!", 62, RED, 0)
    else:
        v = t - 11
        card(c, 70, 580, 1010, 1230, (30, 26, 44))
        c.text(540, 660, "สุ่มจัดห้อง", 64, WHITE, 0)
        c.text(540, 735, "(ห้องจริงมีของเป็นพันชิ้น)", 46, (200, 200, 220), 0)
        c.text(540, 840, f"{int(1_000_000 * ease(v / 3.0)):,}", 130, YEL, 0)
        c.text(540, 935, "รอบ", 56, WHITE, 0)
        c.text(540, 1040, "ได้ห้องเนี้ยบ", 60, WHITE, 0)
        c.text(540, 1140, "0 ครั้ง", 90 * (1 + .25 * math.exp(-max(0, v - 3) * 5) * (v > 3)), RED, 0)

CAPS = [(0, 3.5, "ทำไมห้องเรา\nรกเอง ทั้งที่ไม่ได้ทำ?!"), (3.5, 7.5, "เพราะมีตัวป่วนชื่อ...\nเอนโทรปี"),
        (7.5, 11, "ของเรียงเนี้ยบได้ 1 แบบ\nแต่เรียงรกได้ล้านล้านล้านแบบ"), (11, 15, "สุ่มจัดของ 1 ล้านรอบ\nก็ไม่เคยได้ห้องเนี้ยบเลย"),
        (15, 18.7, "เก็บห้องได้ แต่ต้องใช้พลังงาน\nแล้วปล่อยความร้อนออกมา"), (18.7, 21, "แป๊บเดียว... ก็รกอีกแล้ว"),
        (21, 24.5, "กฎข้อที่ 2 เทอร์โมไดนามิกส์\nเอนโทรปีรวมไม่เคยลดลง"), (24.5, 26.5, "ห้องรกคือฟิสิกส์\nไม่ใช่ความขี้เกียจ"),
        (26.5, 28, "ติดตามไว้ เดี๋ยวสอนฟิสิกส์ต่อ\nห้องจะได้ไม่รกหัวใจ")]
def cap(c, t):
    for a, b, s in CAPS:
        if a <= t < b:
            wmax = max(font(70 * c.k).getlength(ln) for ln in s.split("\n")) / c.k
            c.text(540, 410, s, min(70, 70 * 960 / wmax) * clamp(back((t - a) / 0.2), 0.3, 1.12), YEL if "เอนโทรปี" in s else WHITE)
    if t >= 24.5: c.text(540, 612, "(เปรียบเทียบสนุกๆ นะ\nของจริงนับกันที่ระดับโมเลกุล)", 42, WHITE, 7)

def frame(t):
    c = Cv(t); c.off = shake(t); bg(c)
    (cutaway if 7.5 <= t < 15 else room)(c, t)
    c.off = (0, 0); cap(c, t)
    return c.im.reduce(SS)

def render_video(out):
    w, h = round(W * SCALE), round(H * SCALE); n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 48 == 0: print(i, n, flush=True)
    p.stdin.close(); p.wait()

def sheet(out, times, cols=4):
    ims = [frame(t) for t in times]; w, h = ims[0].size
    S = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)), (0, 0, 0))
    for i, im in enumerate(ims): S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(out)

if __name__ == "__main__":
    if sys.argv[1] == "video": render_video(sys.argv[2])
    else: sheet(sys.argv[2], [float(a) for a in sys.argv[3:]])
