"""Code-drawn animated scenes for the story reels (v3, 21 Dec 2026).

Every line of a story gets its own scene, drawn with cairo in layers (far sky, hills, buildings, near objects)
and filmed with a slow camera move, so near layers slide more than far ones (real parallax). Each scene type
has living parts: twinkling stars, a glowing moon, drifting clouds, swaying lanterns, flickering flames and
embers, rain and lightning, rolling waves, flowing water, falling sand, a light sweep over coins.

Rules (owner, Dec 2026): no people at all (so nothing can look like a prophet or a companion), no women, no
faces, no text or letters anywhere (also none on the Qur'an or the Kaaba), no music, no crosses or idols.

    render_scene(tag, d, out_mp4, i, rnd)   -> one scene of d seconds, 1080x1920, 30 fps
    python scenes2d.py --sheet               -> contact sheet of every scene type (for checking)"""
import math, os, random, subprocess, sys
import numpy as np
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
M = 1.14                      # layers are drawn bigger than the frame so the camera can move
LW, LH = int(W * M), int(H * M)
TAU = math.tau

# ---------------- small helpers ----------------

def rgb(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def lin(ctx, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c in stops: g.add_color_stop_rgba(o, *(rgb(c) if isinstance(c, str) else c))
    return g

def glow(ctx, x, y, r, col, a=.6):
    c = rgb(col)
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a); g.add_color_stop_rgba(.35, c[0], c[1], c[2], a * .35)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, TAU); ctx.fill()

def layer():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, LW, LH); return s, cairo.Context(s)

def sky(ctx, top, mid, bot):
    ctx.set_source(lin(ctx, 0, 0, 0, LH, [(0, top), (.55, mid), (1, bot)])); ctx.paint()

def ridge(ctx, base, amp, waves, col, rnd, bottom=None, top_col=None):
    """A soft hill or dune line across the layer, filled down to the bottom."""
    ph = [rnd.uniform(0, TAU) for _ in waves]
    ctx.move_to(0, LH)
    for k in range(0, LW + 9, 8):
        y = base + sum(a * amp * math.sin(k / LW * TAU * f + p) for (f, a), p in zip(waves, ph))
        ctx.line_to(k, y)
    ctx.line_to(LW, LH); ctx.close_path()
    ctx.set_source(lin(ctx, 0, base - amp, 0, LH, [(0, top_col or col), (1, bottom or col)]) if (bottom or top_col) else cairo.SolidPattern(*rgb(col)))
    ctx.fill()

def mountains(ctx, base, hmax, n, col, rnd, col2=None):
    ctx.move_to(0, LH); x = 0; ctx.line_to(0, base)
    while x < LW:
        w = LW / n * rnd.uniform(.6, 1.3); h = hmax * rnd.uniform(.45, 1)
        ctx.line_to(x + w * .5, base - h); ctx.line_to(x + w, base - h * rnd.uniform(0, .25)); x += w
    ctx.line_to(LW, LH); ctx.close_path()
    ctx.set_source(lin(ctx, 0, base - hmax, 0, LH, [(0, col), (1, col2 or col)])); ctx.fill()

def crescent(ctx, x, y, r, col='#f6e7b0', bg=None):
    glow(ctx, x, y, r * 4.2, '#f3d98a', .35)
    ctx.save(); ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)                 # cut the bite out without a hole in the sky
    ctx.rectangle(0, 0, LW, LH); ctx.arc(x + r * .42, y - r * .22, r * .86, 0, TAU); ctx.clip()
    ctx.set_source_rgba(*rgb(col)); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.restore()

def sun(ctx, x, y, r, col='#ffd27a'):
    glow(ctx, x, y, r * 6, '#ffb24a', .5); glow(ctx, x, y, r * 2.2, '#fff1c4', .8)
    ctx.set_source_rgba(*rgb('#fff4d6')); ctx.arc(x, y, r, 0, TAU); ctx.fill()

def dome(ctx, cx, base, w, h):
    """Onion dome with a small finial (crescent-free, no symbols)."""
    ctx.move_to(cx - w / 2, base)
    ctx.curve_to(cx - w * .62, base - h * .55, cx - w * .18, base - h * .82, cx, base - h)
    ctx.curve_to(cx + w * .18, base - h * .82, cx + w * .62, base - h * .55, cx + w / 2, base)
    ctx.close_path()

def mosque(ctx, cx, base, s, col, win='#ffcf6b', lit=True, rnd=None):
    ctx.set_source_rgba(*rgb(col))
    ctx.rectangle(cx - 230 * s, base - 170 * s, 460 * s, 170 * s); ctx.fill()               # hall
    ctx.rectangle(cx - 120 * s, base - 215 * s, 240 * s, 50 * s); ctx.fill()                # drum
    dome(ctx, cx, base - 212 * s, 250 * s, 210 * s); ctx.fill()                              # main dome
    ctx.rectangle(cx - 2.5 * s, base - 470 * s, 5 * s, 50 * s); ctx.fill()                   # finial
    ctx.arc(cx, base - 470 * s, 7 * s, 0, TAU); ctx.fill()
    for side in (-1, 1):
        mx = cx + side * 300 * s
        ctx.rectangle(mx - 20 * s, base - 520 * s, 40 * s, 520 * s); ctx.fill()             # minaret
        ctx.rectangle(mx - 30 * s, base - 380 * s, 60 * s, 14 * s); ctx.fill()             # balcony
        ctx.rectangle(mx - 28 * s, base - 525 * s, 56 * s, 12 * s); ctx.fill()
        dome(ctx, mx, base - 525 * s, 46 * s, 70 * s); ctx.fill()
        ctx.rectangle(mx - 2 * s, base - 620 * s, 4 * s, 30 * s); ctx.fill()
        dome(ctx, cx + side * 165 * s, base - 170 * s, 80 * s, 70 * s); ctx.fill()           # small domes
    if lit:
        for k in range(-3, 4):                                                               # arched windows
            x = cx + k * 58 * s
            glow(ctx, x, base - 75 * s, 46 * s, win, .45)
            ctx.set_source_rgba(*rgb(win, .95)); arch(ctx, x, base - 40 * s, 24 * s, 70 * s); ctx.fill()
        for side in (-1, 1):
            ctx.set_source_rgba(*rgb(win, .9)); arch(ctx, cx + side * 300 * s, base - 300 * s, 12 * s, 34 * s); ctx.fill()

def arch(ctx, x, base, w, h):
    ctx.move_to(x - w / 2, base); ctx.line_to(x - w / 2, base - h + w / 2)
    ctx.curve_to(x - w / 2, base - h + w * .1, x - w * .1, base - h - w * .05, x, base - h - w * .25)
    ctx.curve_to(x + w * .1, base - h - w * .05, x + w / 2, base - h + w * .1, x + w / 2, base - h + w / 2)
    ctx.line_to(x + w / 2, base); ctx.close_path()

def houses(ctx, base, rnd, col, win='#ffcf6b', lit=.35, hmin=90, hmax=260, minaret=True):
    x = -20
    while x < LW:
        w = rnd.uniform(90, 190); h = rnd.uniform(hmin, hmax)
        ctx.set_source_rgba(*rgb(col)); ctx.rectangle(x, base - h, w, h + 400); ctx.fill()
        if rnd.random() < .25: dome(ctx, x + w / 2, base - h, w * .7, w * .55); ctx.fill()
        for r in range(int(h // 60)):
            for c in range(int(w // 55)):
                if rnd.random() < lit:
                    wx, wy = x + 18 + c * 55, base - h + 26 + r * 60
                    glow(ctx, wx + 9, wy + 12, 34, win, .28)
                    ctx.set_source_rgba(*rgb(win, .92)); arch(ctx, wx + 9, wy + 26, 16, 24); ctx.fill()
        x += w + rnd.uniform(-10, 6)
    if minaret:
        mx = LW * rnd.uniform(.25, .75)
        ctx.set_source_rgba(*rgb(col)); ctx.rectangle(mx - 16, base - hmax - 240, 32, hmax + 260); ctx.fill()
        ctx.rectangle(mx - 24, base - hmax - 150, 48, 12); ctx.fill(); dome(ctx, mx, base - hmax - 240, 38, 56); ctx.fill()

def palm(ctx, x, base, h, col, lean=0.0, sway=0.0):
    tx, ty = x + lean * h + sway * 30, base - h
    ctx.set_source_rgba(*rgb(col)); ctx.set_line_width(h * .045); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, base); ctx.curve_to(x + lean * h * .2, base - h * .5, tx - lean * h * .1, ty + h * .2, tx, ty); ctx.stroke()
    for k in range(8):
        a = -math.pi / 2 + (k - 3.5) * .42 + sway * .15
        L = h * .42 * (1 - abs(k - 3.5) * .05)
        ex, ey = tx + math.cos(a) * L * 1.1, ty + math.sin(a) * L * .55 + L * .45
        ctx.move_to(tx, ty)
        ctx.curve_to(tx + math.cos(a) * L * .5, ty + math.sin(a) * L * .6 - L * .25, ex - math.cos(a) * 10, ey - 30, ex, ey)
        ctx.curve_to(ex - math.cos(a) * 30, ey - 34, tx + math.cos(a) * L * .45, ty + math.sin(a) * L * .45 - L * .12, tx, ty + 6)
        ctx.fill()

def bare_tree(ctx, x, y, L, ang, depth, rnd, col):
    if depth == 0 or L < 6: return
    x2, y2 = x + math.cos(ang) * L, y + math.sin(ang) * L
    ctx.set_source_rgba(*rgb(col)); ctx.set_line_width(max(1.5, depth * 2.6)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y); ctx.line_to(x2, y2); ctx.stroke()
    for _ in range(2 if depth > 2 else 3):
        bare_tree(ctx, x2, y2, L * rnd.uniform(.62, .8), ang + rnd.uniform(-.6, .6), depth - 1, rnd, col)

def round_tree(ctx, x, base, r, col, col2):
    ctx.set_source_rgba(*rgb('#3a2a1c')); ctx.rectangle(x - r * .08, base - r * 1.1, r * .16, r * 1.1); ctx.fill()
    for dx, dy, rr in ((0, -1.45, 1), (-.55, -1.1, .75), (.55, -1.1, .75), (0, -2.0, .7)):
        g = cairo.RadialGradient(x + dx * r - rr * r * .3, base + dy * r - rr * r * .3, 0, x + dx * r, base + dy * r, rr * r)
        g.add_color_stop_rgba(0, *rgb(col2)); g.add_color_stop_rgba(1, *rgb(col))
        ctx.set_source(g); ctx.arc(x + dx * r, base + dy * r, rr * r, 0, TAU); ctx.fill()

def cloud(ctx, x, y, s, col, a):
    c = rgb(col)
    for dx, dy, r in ((0, 0, 1), (-.9, .2, .7), (.9, .25, .75), (-.4, -.35, .7), (.45, -.3, .65), (1.6, .35, .45), (-1.6, .35, .45)):
        g = cairo.RadialGradient(x + dx * 100 * s, y + dy * 100 * s, 0, x + dx * 100 * s, y + dy * 100 * s, r * 120 * s)
        g.add_color_stop_rgba(0, c[0], c[1], c[2], a); g.add_color_stop_rgba(.6, c[0], c[1], c[2], a * .7); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        ctx.set_source(g); ctx.arc(x + dx * 100 * s, y + dy * 100 * s, r * 120 * s, 0, TAU); ctx.fill()

def flame(ctx, x, base, w, h, t, seed, cols=('#ff5a1f', '#ffa53a', '#fff0b0')):
    for k, (sc, col) in enumerate(zip((1, .7, .42), cols)):
        f = 1 + .12 * math.sin(t * 11 + seed + k) + .07 * math.sin(t * 23 + seed * 2)
        sw = math.sin(t * 6 + seed) * w * .18
        hw, hh = w * sc / 2, h * sc * f
        ctx.move_to(x - hw, base)
        ctx.curve_to(x - hw * 1.1, base - hh * .45, x - hw * .3 + sw, base - hh * .75, x + sw * 1.4, base - hh)
        ctx.curve_to(x + hw * .3 + sw, base - hh * .75, x + hw * 1.1, base - hh * .45, x + hw, base)
        ctx.curve_to(x + hw * .6, base + hw * .4, x - hw * .6, base + hw * .4, x - hw, base); ctx.close_path()
        ctx.set_source_rgba(*rgb(col, .92 if k else .85)); ctx.fill()

def lantern(ctx, x, top, s, t, seed, glass='#ffcf6b', metal='#c9a25a'):
    ang = math.sin(t * 1.3 + seed) * .06
    ctx.save(); ctx.translate(x, top); ctx.rotate(ang)
    ctx.set_source_rgba(*rgb(metal, .9)); ctx.set_line_width(2.4 * s); ctx.move_to(0, 0); ctx.line_to(0, 160 * s); ctx.stroke()
    fl = 1 + .08 * math.sin(t * 9 + seed) + .05 * math.sin(t * 17 + seed * 3)
    glow(ctx, 0, 230 * s, 190 * s * fl, glass, .42)
    ctx.set_source_rgba(*rgb(metal)); dome(ctx, 0, 175 * s, 70 * s, 34 * s); ctx.fill()
    ctx.move_to(-38 * s, 175 * s); ctx.line_to(38 * s, 175 * s); ctx.line_to(30 * s, 280 * s); ctx.line_to(-30 * s, 280 * s); ctx.close_path()
    ctx.set_source(lin(ctx, 0, 175 * s, 0, 280 * s, [(0, rgb('#fff3c8', .95)), (1, rgb(glass, .9))])); ctx.fill()
    ctx.set_source_rgba(*rgb(metal)); ctx.set_line_width(3 * s)
    for k in (-1, 0, 1):
        ctx.move_to(k * 19 * s, 175 * s); ctx.line_to(k * 16 * s, 280 * s); ctx.stroke()
    ctx.rectangle(-34 * s, 278 * s, 68 * s, 12 * s); ctx.fill()
    ctx.move_to(-12 * s, 290 * s); ctx.line_to(12 * s, 290 * s); ctx.line_to(0, 318 * s); ctx.close_path(); ctx.fill()
    ctx.restore()

# ---------------- scenes ----------------
# A scene = list of layers. Each layer: (depth, draw) where draw(ctx, t) paints in layer coordinates (LW x LH).
# Static layers are drawn once and cached; live ones (live=True) are drawn every frame.

class Scene:
    def __init__(self): self.layers = []
    def static(self, depth, fn): s, c = layer(); fn(c); self.layers.append((depth, s, None))
    def live(self, depth, fn): self.layers.append((depth, None, fn))

def stars_live(rnd, n, ymax, big=False):
    st = [(rnd.uniform(0, LW), rnd.uniform(0, ymax) ** 1.0, rnd.uniform(.8, 2.6 if big else 2.0), rnd.uniform(0, TAU), rnd.uniform(1, 3)) for _ in range(n)]
    def fn(ctx, t):
        for x, y, r, p, sp in st:
            a = .45 + .55 * (.5 + .5 * math.sin(t * sp + p))
            ctx.set_source_rgba(1, .97, .88, a); ctx.arc(x, y, r, 0, TAU); ctx.fill()
            if r > 2.2: glow(ctx, x, y, r * 6, '#fff4d6', .25 * a)
    return fn

def motes_live(rnd, n, col='#ffd98a', up=False):
    ps = [(rnd.uniform(0, LW), rnd.uniform(0, LH), rnd.uniform(-10, 10), rnd.uniform(-30, -8) if up else rnd.uniform(-8, 8),
           rnd.uniform(1.5, 3.5), rnd.uniform(0, TAU)) for _ in range(n)]
    def fn(ctx, t):
        c = rgb(col)
        for x, y, vx, vy, r, p in ps:
            xx = (x + vx * t + 12 * math.sin(t * .6 + p)) % LW; yy = (y + vy * t) % LH
            a = .25 + .3 * (.5 + .5 * math.sin(t * 1.4 + p))
            ctx.set_source_rgba(c[0], c[1], c[2], a); ctx.arc(xx, yy, r, 0, TAU); ctx.fill()
    return fn

def clouds_live(rnd, n, y0, y1, col, a, speed=12):
    cs = [(rnd.uniform(-200, LW), rnd.uniform(y0, y1), rnd.uniform(.8, 1.8), rnd.uniform(.6, 1.2)) for _ in range(n)]
    def fn(ctx, t):
        for x, y, s, sp in cs: cloud(ctx, (x + t * speed * sp) % (LW + 600) - 300, y, s, col, a)
    return fn

def rain_live(rnd, n, a=.45):
    ds = [(rnd.uniform(-300, LW), rnd.uniform(0, LH), rnd.uniform(1500, 2300), rnd.uniform(.5, 1)) for _ in range(n)]
    def fn(ctx, t):
        ctx.set_line_width(2); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for x, y, v, k in ds:
            yy = (y + v * t) % (LH + 200) - 100; xx = x + (yy * .16)
            ctx.set_source_rgba(.85, .9, 1, a * k); ctx.move_to(xx, yy); ctx.line_to(xx + 9, yy + 58 * k); ctx.stroke()
    return fn

def embers_live(rnd, n, x0, x1, base):
    es = [(rnd.uniform(x0, x1), rnd.uniform(0, 1), rnd.uniform(90, 230), rnd.uniform(1.5, 4), rnd.uniform(0, TAU)) for _ in range(n)]
    def fn(ctx, t):
        for x, o, v, r, p in es:
            k = ((o + t * v / 900) % 1); y = base - k * 1100; xx = x + 40 * math.sin(t * 2 + p + k * 4)
            a = (1 - k) * .9
            glow(ctx, xx, y, r * 5, '#ff8a2a', .5 * a); ctx.set_source_rgba(1, .8, .4, a); ctx.arc(xx, y, r, 0, TAU); ctx.fill()
    return fn

def waves_live(base, rows, cols, amp, speed, shine=None):
    def fn(ctx, t):
        for i in range(rows):
            y0 = base + i * (LH - base) / rows
            ctx.move_to(0, LH)
            for k in range(0, LW + 9, 12):
                ctx.line_to(k, y0 + amp * (1 + i * .5) * math.sin(k / (160 + i * 40) + t * speed * (1 + i * .25) + i))
            ctx.line_to(LW, LH); ctx.close_path(); ctx.set_source_rgba(*rgb(cols[min(i, len(cols) - 1)])); ctx.fill()
        if shine:
            x, w = shine
            for j in range(26):
                yy = base + 20 + j * 34; ww = w * (1 - j / 34) * (.6 + .4 * math.sin(t * 3 + j))
                ctx.set_source_rgba(1, .93, .7, .35 * (1 - j / 30)); ctx.rectangle(x - ww / 2, yy, ww, 5); ctx.fill()
    return fn

def build(tag, rnd, look=None):
    v = rnd.randrange(2) if look is None else look          # two looks per scene type, so repeats differ
    S = Scene()
    if tag == 'desert':
        warm = v == 0
        S.static(.05, lambda c: (sky(c, '#3b2a4f' if warm else '#0d1b2e', '#e7894a' if warm else '#2a3d5c', '#f7c27a' if warm else '#5b6b84'),
                                 sun(c, LW * .62, LH * .36, 70) if warm else crescent(c, LW * .7, LH * .2, 60)))
        if not warm: S.live(.05, stars_live(rnd, 120, LH * .45))
        S.static(.25, lambda c: ridge(c, LH * .56, 40, [(1.2, 1), (3.1, .4)], '#c46a3b' if warm else '#2b3550', rnd, '#8a3f22' if warm else '#151b2b'))
        S.static(.5, lambda c: ridge(c, LH * .66, 60, [(.9, 1), (2.3, .5)], '#a8532e' if warm else '#222a40', rnd, '#5a2a18' if warm else '#0e1220'))
        S.static(.8, lambda c: (ridge(c, LH * .79, 70, [(.7, 1), (1.9, .4)], '#7a3a20' if warm else '#171d2e', rnd, '#3b1a0e' if warm else '#090c15'),
                                palm(c, LW * .14, LH * .82, 330, '#2a140b' if warm else '#05070c', .05)))
        S.live(.9, motes_live(rnd, 60, '#ffd9a0' if warm else '#c8d6ff'))
    elif tag in ('night', 'mosque', 'city'):
        S.static(.05, lambda c: (sky(c, '#06101f', '#123049', '#2c5466') if v == 0 or tag != 'city' else sky(c, '#1d1633', '#7a3d4a', '#e08a4e'),
                                 crescent(c, LW * .72, LH * .17, 58) if (v == 0 or tag != 'city') else sun(c, LW * .3, LH * .5, 60)))
        if v == 0 or tag != 'city': S.live(.05, stars_live(rnd, 150, LH * .5, True))
        S.live(.12, clouds_live(rnd, 3, LH * .12, LH * .35, '#9fb7c9', .08, 8))
        if tag == 'mosque':
            S.static(.3, lambda c: houses(c, LH * .7, rnd, '#0e2233', lit=.15, hmin=60, hmax=150, minaret=False))
            S.static(.55, lambda c: (mosque(c, LW / 2, LH * .74, 1.05 if v == 0 else .9, '#08141f'),
                                     ridge(c, LH * .74, 6, [(1, 1)], '#08141f', rnd)))
            S.static(.85, lambda c: (palm(c, LW * .08, LH * .9, 420, '#03070c', .06), palm(c, LW * .93, LH * .92, 380, '#03070c', -.07),
                                     ridge(c, LH * .88, 12, [(2, 1)], '#03070c', rnd)))
        else:
            S.static(.3, lambda c: houses(c, LH * .66, rnd, '#10283a' if tag == 'night' else '#2a1f35', lit=.18, hmin=80, hmax=200))
            S.static(.6, lambda c: houses(c, LH * .8, rnd, '#081521' if tag == 'night' else '#170f20', lit=.32, hmin=120, hmax=320))
            S.static(.9, lambda c: ridge(c, LH * .92, 8, [(2, 1)], '#03080e', rnd))
        S.live(.9, motes_live(rnd, 30, '#ffe0a0'))
    elif tag == 'storm':
        S.static(.05, lambda c: sky(c, '#05070b', '#1b2430', '#2d3846'))
        flash = [rnd.uniform(.6, 1.6), rnd.uniform(2.6, 4.5)]
        bolt = [(rnd.uniform(.25, .75) * LW, 0)]
        for _ in range(9): x, y = bolt[-1]; bolt.append((x + rnd.uniform(-70, 70), y + LH * .06))
        def lightning(c, t):
            for f in flash:
                if f <= t < f + .3:
                    k = 1 - (t - f) / .3
                    c.set_source_rgba(.8, .87, 1, .35 * k); c.paint()
                    c.set_source_rgba(1, 1, 1, .9 * k); c.set_line_width(5)
                    c.move_to(*bolt[0])
                    for p in bolt[1:]: c.line_to(*p)
                    c.stroke(); glow(c, bolt[-1][0], bolt[-1][1], 300, '#c8d8ff', .4 * k)
        S.live(.05, lightning)
        S.live(.15, clouds_live(rnd, 7, 0, LH * .4, '#3a4656', .55, 30))
        if v == 0:
            S.static(.5, lambda c: mountains(c, LH * .72, 260, 5, '#121820', rnd, '#06090d'))
            S.static(.85, lambda c: (bare_tree(c, LW * .82, LH * .95, 260, -math.pi / 2, 7, rnd, '#020305'), ridge(c, LH * .9, 14, [(2, 1)], '#020305', rnd)))
        else:
            S.live(.6, waves_live(LH * .62, 5, ['#1a2630', '#141e27', '#0e161d', '#090f14', '#05090c'], 16, 2.4))
        S.live(.95, rain_live(rnd, 220, .5))
    elif tag == 'fire':
        S.static(.05, lambda c: (sky(c, '#0a0302', '#3a0d05', '#7a1e08'), glow(c, LW / 2, LH * .78, LW * .9, '#ff5a1f', .45)))
        S.live(.15, clouds_live(rnd, 5, LH * .05, LH * .45, '#1a0805', .6, 18))
        S.static(.45, lambda c: mountains(c, LH * .76, 200, 6, '#1a0603', rnd, '#0a0201'))
        fl = [(rnd.uniform(.05, .95) * LW, rnd.uniform(120, 220), rnd.uniform(300, 560), rnd.uniform(0, 9)) for _ in range(9)]
        def fires(c, t):
            glow(c, LW / 2, LH * .86, LW * .7, '#ff6a20', .35 + .06 * math.sin(t * 7))
            for x, w, h, s in fl: flame(c, x, LH * .9, w, h * (1.2 if v else 1), t, s)
            c.set_source_rgba(*rgb('#120302')); c.rectangle(0, LH * .9, LW, LH * .1); c.fill()
        S.live(.75, fires)
        S.live(.8, embers_live(rnd, 70, 0, LW, LH * .9))
    elif tag == 'lamp':
        S.static(.05, lambda c: (sky(c, '#0b0705', '#1a100a', '#0d0806')))
        if v == 0:
            S.static(.3, lambda c: [(c.set_source_rgba(*rgb('#22160d')), arch(c, LW * (k + .5) / 3, LH * .95, LW / 3.6, LH * .62), c.set_line_width(26), c.stroke()) for k in range(3)])
            S.live(.7, lambda c, t: [lantern(c, LW * x, LH * y, s, t, k) for k, (x, y, s) in enumerate(((.22, .08, .9), (.5, .02, 1.3), (.78, .1, .85)))])
        else:
            def oil(c, t):
                x, base = LW / 2, LH * .6
                fl = 1 + .1 * math.sin(t * 9) + .05 * math.sin(t * 21)
                glow(c, x, base - 120, 620 * fl, '#ffb04a', .5)
                c.set_source(lin(c, 0, base, 0, base + 120, [(0, '#c9933f'), (1, '#6b4517')]))
                c.move_to(x - 210, base); c.curve_to(x - 190, base + 120, x + 190, base + 120, x + 230, base)
                c.curve_to(x + 300, base - 30, x + 330, base - 10, x + 300, base + 10); c.line_to(x - 210, base); c.close_path(); c.fill()
                c.set_source_rgba(*rgb('#5a3a14')); c.rectangle(x - 160, base + 95, 320, 40); c.fill()
                flame(c, x + 250, base - 16, 46, 150, t, 1.3)
            S.live(.6, oil)
            S.static(.9, lambda c: (c.set_source_rgba(*rgb('#120b06')), c.rectangle(0, LH * .7, LW, LH * .3), c.fill()))
        S.live(.9, motes_live(rnd, 40, '#ffcf7a', up=True))
    elif tag == 'rain':
        S.static(.05, lambda c: sky(c, '#1f2a33', '#43525c', '#6c7a80'))
        S.live(.15, clouds_live(rnd, 6, 0, LH * .35, '#56636c', .55, 14))
        if v == 0:
            S.static(.45, lambda c: (ridge(c, LH * .7, 30, [(1, 1)], '#2c4a3a', rnd, '#1b2f25'),
                                     [palm(c, LW * x, LH * .74, h, '#173024', l) for x, h, l in ((.2, 420, .05), (.42, 330, -.04), (.8, 460, -.06))]))
            S.live(.8, waves_live(LH * .84, 2, ['#2e3e44', '#25343a'], 3, 1.5, (LW * .5, 260)))
        else:
            S.static(.45, lambda c: houses(c, LH * .74, rnd, '#2a3036', lit=.1, hmin=120, hmax=260, minaret=True))
            S.static(.8, lambda c: (c.set_source(lin(c, 0, LH * .78, 0, LH, [(0, '#3a4046'), (1, '#1e2226')])), c.rectangle(0, LH * .78, LW, LH * .22), c.fill()))
        S.live(.95, rain_live(rnd, 260, .45))
    elif tag == 'light':
        S.static(.05, lambda c: (sky(c, '#2d3d5a', '#d89a5a', '#ffe2a8'), sun(c, LW * .5, LH * .42, 80)))
        def rays(c, t):
            for k in range(14):
                a = -math.pi / 2 + (k - 6.5) * .17 + .05 * math.sin(t * .4 + k)
                al = .1 + .07 * math.sin(t * 1.1 + k * 1.7)
                c.move_to(LW * .5, LH * .42)
                c.line_to(LW * .5 + math.cos(a - .04) * 2200, LH * .42 - math.sin(-a + .04) * 2200 * -1)
                c.line_to(LW * .5 + math.cos(a + .04) * 2200, LH * .42 - math.sin(-a - .04) * 2200 * -1)
                c.close_path(); c.set_source_rgba(1, .93, .72, al); c.fill()
        S.live(.08, rays)
        S.live(.2, clouds_live(rnd, 5, LH * .25, LH * .5, '#fff0d8', .35, 10))
        S.static(.5, lambda c: mountains(c, LH * .7, 300, 5, '#6b5a6e', rnd, '#3a3048'))
        S.static(.85, lambda c: ridge(c, LH * .84, 40, [(1, 1), (3, .3)], '#2b2436', rnd, '#15111c'))
        S.live(.9, motes_live(rnd, 60, '#fff0c0', up=True))
    elif tag == 'sea':
        S.static(.05, lambda c: (sky(c, '#1d2b4a', '#c46b5a', '#f6b77a') if v == 0 else sky(c, '#040a16', '#0f2440', '#1d3c5c'),
                                 sun(c, LW * .5, LH * .55, 70) if v == 0 else crescent(c, LW * .3, LH * .2, 56)))
        if v: S.live(.05, stars_live(rnd, 120, LH * .5))
        S.live(.6, waves_live(LH * .58, 6, (['#7a4a5a', '#5a3a50', '#432c44', '#2e1f33', '#1e1424', '#120c17'] if v == 0 else
                                             ['#16304a', '#11283e', '#0c1f32', '#081726', '#05101b', '#030a12']), 10, 1.6, (LW * (.5 if v == 0 else .3), 300)))
        def boat(c, t):
            x, y = LW * .66, LH * .62 + 8 * math.sin(t * 1.4); c.save(); c.translate(x, y); c.rotate(.03 * math.sin(t * 1.2))
            c.set_source_rgba(*rgb('#0a0710')); c.move_to(-90, 0); c.line_to(90, 0); c.line_to(60, 30); c.line_to(-60, 30); c.close_path(); c.fill()
            c.rectangle(-3, -170, 6, 170); c.fill(); c.move_to(6, -160); c.curve_to(80, -110, 80, -40, 6, -12); c.close_path(); c.fill(); c.restore()
        S.live(.62, boat)
    elif tag == 'dark':
        S.static(.05, lambda c: (sky(c, '#020305', '#0a0f14', '#121a20'), crescent(c, LW * .25, LH * .14, 40, '#cfd8e0')))
        S.static(.35, lambda c: [bare_tree(c, LW * x, LH * .86, h, -math.pi / 2 + rnd.uniform(-.1, .1), 7, rnd, '#0c1116') for x, h in ((.1, 240), (.35, 200), (.62, 260), (.9, 220))])
        S.live(.5, clouds_live(rnd, 6, LH * .55, LH * .9, '#4a5660', .16, 20))
        S.static(.8, lambda c: ([bare_tree(c, LW * x, LH * 1.02, h, -math.pi / 2, 8, rnd, '#020304') for x, h in ((.03, 330), (.97, 360))],
                                ridge(c, LH * .92, 10, [(2, 1)], '#020304', rnd)))
        S.live(.9, motes_live(rnd, 25, '#9fb2c4'))
    elif tag == 'prayer':
        S.static(.05, lambda c: sky(c, '#1a120c', '#2d1e12', '#3d2a18'))
        S.static(.3, lambda c: [(c.set_source_rgba(*rgb('#4a3220')), arch(c, LW * (k + .5) / 3, LH * .82, LW / 3.4, LH * .6), c.fill(),
                                 c.set_source_rgba(*rgb('#1c130b')), arch(c, LW * (k + .5) / 3, LH * .82, LW / 4.2, LH * .54), c.fill()) for k in range(3)])
        def mihrab(c):
            x, base = LW / 2, LH * .82
            glow(c, x, base - 300, 520, '#ffcf7a', .35)
            c.set_source_rgba(*rgb('#6b4a2a')); arch(c, x, base, 300, 520); c.fill()
            c.set_source(lin(c, 0, base - 520, 0, base, [(0, '#e8c27a'), (1, '#8a5e30')])); arch(c, x, base, 240, 470); c.fill()
            for r in range(6):                                                      # simple geometric pattern, no letters
                for q in range(3):
                    cx, cy = x - 60 + q * 60, base - 400 + r * 60
                    c.set_source_rgba(*rgb('#6b4a2a', .5)); c.move_to(cx, cy - 18); c.line_to(cx + 18, cy); c.line_to(cx, cy + 18); c.line_to(cx - 18, cy); c.close_path(); c.fill()
        S.static(.45, mihrab)
        def mat(c):
            c.set_source(lin(c, 0, LH * .8, 0, LH, [(0, '#5a1820'), (1, '#8a2430')]))
            c.move_to(LW * .36, LH * .8); c.line_to(LW * .64, LH * .8); c.line_to(LW * .8, LH * 1.02); c.line_to(LW * .2, LH * 1.02); c.close_path(); c.fill()
            c.set_source_rgba(*rgb('#d9a85a', .9)); c.set_line_width(7)
            c.move_to(LW * .38, LH * .815); c.line_to(LW * .62, LH * .815); c.line_to(LW * .76, LH * 1.0); c.line_to(LW * .24, LH * 1.0); c.close_path(); c.stroke()
            c.move_to(LW * .44, LH * .9); c.line_to(LW * .44, LH * .86); c.curve_to(LW * .44, LH * .83, LW * .5, LH * .825, LW * .5, LH * .825)
            c.curve_to(LW * .5, LH * .825, LW * .56, LH * .83, LW * .56, LH * .86); c.line_to(LW * .56, LH * .9); c.stroke()
        S.static(.75, mat)
        S.live(.6, lambda c, t: [lantern(c, LW * x, LH * y, s, t, k) for k, (x, y, s) in enumerate(((.18, .02, .8), (.82, .04, .8)))])
        S.live(.9, motes_live(rnd, 40, '#ffd98a'))
    elif tag == 'garden':
        S.static(.05, lambda c: (sky(c, '#5aa0c8', '#a8d4d8', '#f2e6b8'), sun(c, LW * .75, LH * .2, 60)))
        S.live(.12, clouds_live(rnd, 4, LH * .08, LH * .3, '#ffffff', .5, 10))
        S.static(.3, lambda c: ridge(c, LH * .58, 50, [(1, 1), (2.5, .4)], '#6fae6a', rnd, '#3f7d4a'))
        S.static(.5, lambda c: [round_tree(c, LW * x, LH * y, r, '#2f6b3a', '#7fc46a') for x, y, r in ((.12, .68, 90), (.3, .66, 70), (.72, .67, 80), (.9, .69, 100))])
        S.live(.65, waves_live(LH * .72, 2, ['#5fb0c8', '#4a9ab4'], 4, 1.8, (LW * .5, 200)))
        def flowers(c):
            ridge(c, LH * .82, 20, [(2, 1)], '#4f9a4a', rnd, '#2e6a34')
            r2 = random.Random(5)
            for _ in range(140):
                x, y = r2.uniform(0, LW), r2.uniform(LH * .84, LH)
                c.set_source_rgba(*rgb(r2.choice(['#ffd6e0', '#fff2a8', '#ffffff', '#ffb38a']))); c.arc(x, y, r2.uniform(4, 9), 0, TAU); c.fill()
        S.static(.85, flowers)
        S.live(.9, motes_live(rnd, 40, '#fffbe0'))
    elif tag == 'water':
        S.static(.05, lambda c: (sky(c, '#2a5a6a', '#7ab0a8', '#d8e8c8'), sun(c, LW * .3, LH * .18, 50)))
        S.static(.35, lambda c: (ridge(c, LH * .5, 40, [(1.3, 1)], '#4a7a5a', rnd, '#2f5a40'),
                                 [palm(c, LW * x, LH * .56, h, '#1f4030', l) for x, h, l in ((.12, 380, .05), (.85, 420, -.06))]))
        def stream(c, t):
            c.set_source(lin(c, 0, LH * .55, 0, LH, [(0, '#5ab4c8'), (1, '#1e6a80')]))
            c.move_to(LW * .42, LH * .55); c.curve_to(LW * .3, LH * .7, LW * .7, LH * .8, LW * .15, LH * 1.02)
            c.line_to(LW * .95, LH * 1.02); c.curve_to(LW * .9, LH * .8, LW * .55, LH * .7, LW * .58, LH * .55); c.close_path(); c.fill()
            for k in range(40):
                f = ((k / 40) + t * .12) % 1; y = LH * .56 + f * LH * .46
                x = LW * (.5 + .25 * math.sin(f * 3.2 + k)) * (1 if f < .5 else 1.05)
                c.set_source_rgba(1, 1, 1, .35 * (1 - abs(f - .5))); c.rectangle(x - 30 * (1 + f), y, 60 * (1 + f), 3 + 3 * f); c.fill()
        S.live(.6, stream)
        S.static(.85, lambda c: [(c.set_source_rgba(*rgb(col)), c.save(), c.translate(x, y), c.scale(1, .55), c.arc(0, 0, r, 0, TAU), c.restore(), c.fill())
                                 for x, y, r, col in ((LW * .1, LH * .95, 120, '#3a4a4a'), (LW * .9, LH * .9, 140, '#2f3d3d'), (LW * .7, LH * 1.0, 90, '#445555'))])
        S.live(.9, motes_live(rnd, 30, '#ffffff'))
    elif tag == 'time':
        S.static(.05, lambda c: (sky(c, '#120c08', '#2a1c12', '#3a2818'), glow(c, LW / 2, LH * .45, 700, '#ffb35a', .35)))
        def hourglass(c, t):
            x, y, hh, ww = LW / 2, LH * .47, 560, 300
            k = min(1, t / 8)                       # sand moves down
            c.set_source_rgba(*rgb('#6b4220')); c.rectangle(x - ww * .7, y - hh - 30, ww * 1.4, 40); c.fill(); c.rectangle(x - ww * .7, y + hh - 10, ww * 1.4, 40); c.fill()
            for sx in (-1, 1): c.rectangle(x + sx * ww * .62 - 9, y - hh, 18, hh * 2); c.fill()
            def bulb(sgn):
                c.move_to(x - ww / 2, y - sgn * hh + sgn * 10); c.curve_to(x - ww / 2, y - sgn * hh * .3, x - 14, y - sgn * 40, x - 10, y)
                c.line_to(x + 10, y); c.curve_to(x + 14, y - sgn * 40, x + ww / 2, y - sgn * hh * .3, x + ww / 2, y - sgn * hh + sgn * 10); c.close_path()
            c.set_source_rgba(.8, .9, 1, .14); bulb(1); c.fill(); bulb(-1); c.fill()
            c.save(); bulb(1); c.clip(); c.set_source_rgba(*rgb('#e6b45a')); top = y - hh * .55 * (1 - k)
            c.rectangle(x - ww, top, ww * 2, y - top); c.fill(); c.restore()
            c.save(); bulb(-1); c.clip(); c.set_source_rgba(*rgb('#d9a24a')); hgt = hh * .55 * k + 20
            c.move_to(x - ww, y + hh); c.line_to(x + ww, y + hh); c.line_to(x + ww * .5, y + hh - hgt * .7); c.line_to(x, y + hh - hgt); c.line_to(x - ww * .5, y + hh - hgt * .7); c.close_path(); c.fill(); c.restore()
            c.set_source_rgba(*rgb('#f0c46a')); c.rectangle(x - 3, y, 6, hh - 20); c.fill()
            c.set_source_rgba(.9, .95, 1, .5); c.set_line_width(3); bulb(1); c.stroke(); bulb(-1); c.stroke()
        S.live(.55, hourglass)
        S.static(.85, lambda c: (c.set_source(lin(c, 0, LH * .78, 0, LH, [(0, '#3a2414'), (1, '#1a0f08')])), c.rectangle(0, LH * .8, LW, LH * .2), c.fill()))
        S.live(.9, motes_live(rnd, 40, '#ffd08a'))
    elif tag == 'money':
        S.static(.05, lambda c: (sky(c, '#0d0906', '#1c140c', '#120c07'), glow(c, LW / 2, LH * .62, 650, '#ffbf4a', .3)))
        r2 = random.Random(rnd.random())
        coins = sorted([(LW / 2 + r2.gauss(0, 170), LH * .76 - abs(r2.gauss(0, 1)) * 110 + r2.uniform(0, 160), r2.uniform(40, 62)) for _ in range(70)], key=lambda q: q[1])
        def pile(c, t):
            c.set_source(lin(c, 0, LH * .8, 0, LH, [(0, '#3a2514'), (1, '#1a1008')])); c.rectangle(0, LH * .82, LW, LH * .18); c.fill()
            sx = (t * .35 % 1.6 - .3) * LW                                          # a light sweep glints across the coins
            for x, y, r in coins:
                c.save(); c.translate(x, y); c.scale(1, .42)
                c.set_source_rgba(*rgb('#8a5a14')); c.arc(0, 12, r, 0, TAU); c.fill()
                c.set_source(lin(c, -r, -r, r, r, [(0, '#ffe08a'), (1, '#c98a22')])); c.arc(0, 0, r, 0, TAU); c.fill()
                c.set_source_rgba(*rgb('#b07a1a')); c.set_line_width(4); c.arc(0, 0, r * .78, 0, TAU); c.stroke()
                k = max(0, 1 - abs(x - sx) / 160)
                if k > 0: c.set_source_rgba(1, .98, .85, .55 * k); c.arc(0, 0, r, 0, TAU); c.fill()
                c.restore()
            for x, y, r in coins[::7]:
                k = max(0, 1 - abs(x - sx) / 120)
                if k > .3: glow(c, x - r * .3, y - 6, 60 * k, '#ffffff', .6 * k)
        S.live(.6, pile)
        S.live(.9, motes_live(rnd, 40, '#ffe0a0', up=True))
    elif tag == 'road':
        S.static(.05, lambda c: (sky(c, '#2a2a4a', '#d0805a', '#ffd08a'), sun(c, LW * .5, LH * .47, 60)))
        S.static(.3, lambda c: mountains(c, LH * .5, 160, 7, '#6a4a5a', rnd, '#4a3242'))
        def road(c, t):
            hx, hy = LW / 2, LH * .5
            c.set_source(lin(c, 0, hy, 0, LH, [(0, '#8a5a3a'), (1, '#3a2214')])); c.rectangle(0, hy, LW, LH - hy); c.fill()
            c.set_source(lin(c, 0, hy, 0, LH, [(0, '#5a4a48'), (1, '#2a2222')]))
            c.move_to(hx - 8, hy); c.line_to(hx + 8, hy); c.line_to(LW * 1.0, LH); c.line_to(0, LH); c.close_path(); c.fill()
            for k in range(14):                                                    # dashes coming toward the camera
                f = ((k / 14) + t * .18) % 1; p = f ** 2.2
                y1 = hy + (LH - hy) * p; y2 = hy + (LH - hy) * min(1, (f + .03) ** 2.2)
                w1, w2 = 2 + 18 * p, 2 + 18 * min(1, (f + .03) ** 2.2)
                c.set_source_rgba(1, .9, .6, .8); c.move_to(hx - w1 / 2, y1); c.line_to(hx + w1 / 2, y1); c.line_to(hx + w2 / 2, y2); c.line_to(hx - w2 / 2, y2); c.close_path(); c.fill()
        S.live(.6, road)
        S.live(.9, motes_live(rnd, 50, '#ffe0b0'))
    elif tag == 'quran':
        S.static(.05, lambda c: (sky(c, '#071510', '#0f2a20', '#163a2c'), glow(c, LW / 2, LH * .45, 760, '#ffd98a', .35)))
        def rays(c, t):
            for k in range(9):
                a = .25 + .18 * math.sin(t * .7 + k); x = LW * (.2 + k * .075)
                c.move_to(x, 0); c.line_to(x + 60, 0); c.line_to(LW / 2 + 90, LH * .62); c.line_to(LW / 2 - 90, LH * .62); c.close_path()
                c.set_source_rgba(1, .9, .6, .05 * a); c.fill()
        S.live(.1, rays)
        def book(c):
            x, y = LW / 2, LH * .6
            c.set_source_rgba(*rgb('#4a2a12')); c.set_line_width(26)                     # rehal (book stand)
            c.move_to(x - 260, y + 300); c.line_to(x + 200, y - 40); c.stroke(); c.move_to(x + 260, y + 300); c.line_to(x - 200, y - 40); c.stroke()
            for sgn in (-1, 1):                                                         # closed covers, plain geometric border
                c.save(); c.translate(x + sgn * 150, y - 60); c.rotate(sgn * .5)
                c.set_source(lin(c, 0, -170, 0, 170, [(0, '#1f5a3a'), (1, '#0f3322')])); c.rectangle(-140, -190, 280, 380); c.fill()
                c.set_source_rgba(*rgb('#d9b25a')); c.set_line_width(8); c.rectangle(-118, -168, 236, 336); c.stroke()
                c.set_line_width(4)
                for k in range(8):
                    a = k * TAU / 8; c.move_to(0, 0); c.line_to(math.cos(a) * 70, math.sin(a) * 70)
                c.stroke(); c.arc(0, 0, 70, 0, TAU); c.stroke(); c.arc(0, 0, 30, 0, TAU); c.fill(); c.restore()
        S.static(.55, book)
        S.live(.9, motes_live(rnd, 60, '#ffe6a8', up=True))
    elif tag == 'makkah':
        S.static(.05, lambda c: (sky(c, '#040b18', '#10284a', '#284a6a'), crescent(c, LW * .78, LH * .12, 50)))
        S.live(.05, stars_live(rnd, 120, LH * .4))
        S.static(.3, lambda c: (mountains(c, LH * .52, 260, 5, '#0d1a2a', rnd, '#09121e'),
                                [(c.set_source_rgba(*rgb('#dfe6ee', .85)), c.rectangle(LW * x - 14, LH * .5 - h, 28, h), c.fill(), glow(c, LW * x, LH * .5 - h, 50, '#ffffff', .4))
                                 for x, h in ((.12, 420), (.24, 380), (.76, 380), (.88, 420))]))
        def kaaba(c):
            x, y = LW / 2, LH * .68
            c.set_source(lin(c, 0, y - 100, 0, LH, [(0, '#e8edf2'), (1, '#9aa6b2')])); c.save(); c.translate(x, y + 120); c.scale(1, .3)
            c.arc(0, 0, LW * .62, 0, TAU); c.restore(); c.fill()
            glow(c, x, y - 120, 520, '#ffffff', .18)
            c.set_source_rgba(*rgb('#0b0b0d')); c.move_to(x - 260, y - 340); c.line_to(x + 40, y - 380); c.line_to(x + 230, y - 320)
            c.line_to(x + 230, y + 60); c.line_to(x + 40, y + 110); c.line_to(x - 260, y + 70); c.close_path(); c.fill()
            c.set_source_rgba(*rgb('#1c1c20')); c.move_to(x + 40, y - 380); c.line_to(x + 230, y - 320); c.line_to(x + 230, y + 60); c.line_to(x + 40, y + 110); c.close_path(); c.fill()
            c.set_source_rgba(*rgb('#c9a24a')); c.set_line_width(22)                     # plain gold band, no writing
            c.move_to(x - 260, y - 250); c.line_to(x + 40, y - 288); c.line_to(x + 230, y - 232); c.stroke()
        S.static(.6, kaaba)
        S.live(.9, motes_live(rnd, 30, '#ffffff'))
    else:
        return build('night', rnd, look)
    return S

# ---------------- filming ----------------

def frames(S, d, i, rnd):
    n = max(1, int(round(d * FPS)))
    z0, z1 = (1.0, 1.06) if i % 2 == 0 else (1.06, 1.0)
    dx = rnd.choice((-1, 1)) * rnd.uniform(.03, .05) * W; dy = rnd.uniform(-.015, .015) * H
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(out)
    live_s = {}
    for f in range(n):
        t = f / FPS; u = f / max(1, n - 1); e = u * u * (3 - 2 * u)
        ctx.set_source_rgb(0, 0, 0); ctx.paint()
        for k, (depth, surf, fn) in enumerate(S.layers):
            z = 1 + ((z0 + (z1 - z0) * e) - 1) * (.4 + depth)
            ox, oy = dx * (e - .5) * (.2 + depth), dy * (e - .5) * (.2 + depth)
            ctx.save(); ctx.translate(W / 2 + ox, H / 2 + oy); ctx.scale(z, z)
            ctx.translate(-LW / 2, -LH / 2)
            if surf is not None:
                ctx.set_source_surface(surf, 0, 0); ctx.paint()
            else:
                fn(ctx, t)
            ctx.restore()
        out.flush()
        a = np.ndarray((H, out.get_stride() // 4, 4), np.uint8, buffer=out.get_data())
        yield np.ascontiguousarray(a[:, :W, :3])

def render_scene(tag, d, out_mp4, i, rnd, first=False):
    S = build(tag, rnd)
    vf = f"vignette=PI/5,fade=t=in:st=0:d={.45 if first else .2},format=yuv420p"
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-vf', vf, '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                          '-pix_fmt', 'yuv420p', out_mp4], stdin=subprocess.PIPE)
    for fr in frames(S, d, i, rnd): p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait() != 0: raise RuntimeError('ffmpeg failed on scene ' + tag)

TAGS = ['desert', 'mosque', 'night', 'storm', 'fire', 'rain', 'light', 'sea', 'dark', 'quran', 'prayer', 'makkah',
        'garden', 'water', 'city', 'time', 'lamp', 'money', 'road']

if __name__ == '__main__':
    if '--sheet' in sys.argv:
        import cv2
        out = sys.argv[sys.argv.index('--sheet') + 1] if len(sys.argv) > sys.argv.index('--sheet') + 1 else 'sheet.jpg'
        tiles = []
        for v in (0, 1):
            for tag in TAGS:
                S = build(tag, random.Random(3), v)
                fr = None
                for k, f in enumerate(frames(S, 2.0, 0, random.Random(1))):
                    if k == 40: fr = f; break
                tiles.append(cv2.putText(cv2.resize(fr, (216, 384)), f'{tag} {v}', (6, 20), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 1))
        rows = [np.hstack(tiles[k:k + 10] + [np.zeros_like(tiles[0])] * (10 - len(tiles[k:k + 10]))) for k in range(0, len(tiles), 10)]
        cv2.imwrite(out, np.vstack(rows)); print(out)
