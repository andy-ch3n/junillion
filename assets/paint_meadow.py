"""Paint a mythical golden-hour meadow for Juni's run. Output: background + foreground grass overlay."""
import math, random, numpy as np, cv2, cairocffi as cairo

S = 2                      # render at 2x
W, H = 1300 * S, 743 * S
rng = random.Random(7)
np_rng = np.random.default_rng(7)

def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)

def to_np(s):
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).astype(np.float32) / 255.0
    rgb = a[..., [2, 1, 0]].copy()     # BGRA premultiplied → RGB premultiplied
    return rgb, a[..., 3:4].copy()

def over(base, layer_rgb, layer_a):
    return layer_rgb + base * (1 - layer_a)

def blur(rgb, a, k):
    k = int(k) | 1
    return cv2.GaussianBlur(rgb, (k, k), 0), cv2.GaussianBlur(a, (k, k), 0)[..., None]

def hexc(h, a=1.0):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4)) + (a,)

def lerp(a, b, t): return a + (b - a) * t

Y = lambda f: f * H
X = lambda f: f * W
HORIZON = 0.585

# ---------------- sky ----------------
yy = np.linspace(0, 1, H)[:, None, None]
stops = [(0.00, "#171338"), (0.18, "#2f2560"), (0.34, "#6a3f86"), (0.46, "#c06a95"),
         (0.54, "#f29c86"), (0.60, "#ffcf98"), (1.00, "#ffe3b0")]
sky = np.zeros((H, 1, 3), np.float32)
for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
    m = (yy >= p0) & (yy <= p1)
    t = np.clip((yy - p0) / (p1 - p0), 0, 1)
    c0, c1 = np.array(hexc(c0)[:3]), np.array(hexc(c1)[:3])
    sky = np.where(m, c0 + (c1 - c0) * t, sky)
img = np.repeat(sky, W, axis=1)

# sun glow
sx, sy = X(0.655), Y(HORIZON - 0.012)
gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt((gx - sx) ** 2 + ((gy - sy) * 1.25) ** 2)
img += (np.exp(-(d / (W * 0.20)) ** 2) * 0.35)[..., None] * np.array(hexc("#ffd9a0")[:3])
img += (np.exp(-(d / (W * 0.06)) ** 2) * 0.55)[..., None] * np.array(hexc("#fff2cf")[:3])

# stars, fading toward the horizon
s, c = surf()
for _ in range(420):
    x, y = rng.random() * W, (rng.random() ** 1.6) * Y(0.40)
    r = rng.choice([0.6, 0.8, 1.0, 1.2, 1.6, 2.2]) * S
    a = (1 - y / Y(0.42)) * rng.uniform(0.35, 1)
    c.set_source_rgba(1, 0.96, 0.9, a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
for _ in range(14):   # a few twinkly crosses
    x, y = rng.random() * W, rng.random() * Y(0.28)
    c.set_source_rgba(1, 1, 1, .7); c.set_line_width(0.8 * S)
    L = rng.uniform(4, 9) * S
    c.move_to(x - L, y); c.line_to(x + L, y); c.move_to(x, y - L); c.line_to(x, y + L); c.stroke()
r, a = to_np(s); img = over(img, r, a)

# the big pale moon with a halo
mx, my, mr = X(0.17), Y(0.17), 62 * S
d = np.sqrt((gx - mx) ** 2 + (gy - my) ** 2)
img += (np.exp(-(np.maximum(d - mr, 0) / (W * 0.06)) ** 2) * 0.28)[..., None] * np.array(hexc("#e9dcff")[:3])
s, c = surf()
g = cairo.RadialGradient(mx - mr * .3, my - mr * .3, mr * .1, mx, my, mr)
g.add_color_stop_rgba(0, *hexc("#fffaf0")); g.add_color_stop_rgba(1, *hexc("#e2d3f2"))
c.set_source(g); c.arc(mx, my, mr, 0, 2 * math.pi); c.fill()
for cx_, cy_, cr in [(-.3, -.1, .22), (.25, .2, .16), (.05, -.35, .1), (.35, -.25, .08), (-.15, .35, .12)]:
    g2 = cairo.RadialGradient(mx + cx_ * mr, my + cy_ * mr, 0, mx + cx_ * mr, my + cy_ * mr, cr * mr)
    g2.add_color_stop_rgba(0, .74, .68, .86, .32); g2.add_color_stop_rgba(1, .74, .68, .86, 0)
    c.set_source(g2); c.arc(mx + cx_ * mr, my + cy_ * mr, cr * mr, 0, 2 * math.pi); c.fill()
r, a = to_np(s); img = over(img, r, a)

# ---------------- clouds: long soft sunset streaks ----------------
def streak_layer(bands, k):
    global img
    s, c = surf()
    for (cx_, cy_, w_, h_, col, alpha) in bands:
        for _ in range(26):
            x = cx_ + rng.gauss(0, w_ * .3); y = cy_ + rng.gauss(0, h_ * .35)
            rx = rng.uniform(.15, .45) * w_; ry = rng.uniform(.25, .6) * h_
            c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(*hexc(col, alpha * rng.uniform(.25, .55))); c.fill()
    r, a = to_np(s); r, a = blur(r, a, k); img = over(img, r, a)

# shadowed cloud bodies, then sun-lit undersides offset slightly lower
streak_layer([(X(.40), Y(.17), X(.36), Y(.05), "#5b3f86", 1), (X(.85), Y(.10), X(.28), Y(.035), "#4d3a7c", 1),
              (X(.18), Y(.33), X(.34), Y(.04), "#86558f", 1), (X(.62), Y(.38), X(.42), Y(.05), "#9a5c8c", 1)], 31 * S)
streak_layer([(X(.40), Y(.185), X(.32), Y(.025), "#ff9f8f", .9), (X(.85), Y(.112), X(.24), Y(.018), "#ff8fa0", .8),
              (X(.18), Y(.345), X(.30), Y(.02), "#ffb791", 1), (X(.62), Y(.395), X(.38), Y(.025), "#ffcf98", 1)], 15 * S)

# ---------------- god rays from the sun ----------------
s, c = surf()
for i in range(18):
    ang = math.radians(rng.uniform(150, 390))
    spread = math.radians(rng.uniform(1.2, 3.5))
    L = W * 1.2
    c.move_to(sx, sy)
    c.line_to(sx + math.cos(ang - spread) * L, sy + math.sin(ang - spread) * L)
    c.line_to(sx + math.cos(ang + spread) * L, sy + math.sin(ang + spread) * L)
    c.close_path(); c.set_source_rgba(1, .9, .7, rng.uniform(.03, .07)); c.fill()
r, a = to_np(s); r, a = blur(r, a, 21 * S); img = img + r * 0.9

# ---------------- far crystal spires & mountains ----------------
def ridge(c, base, peaks, color, haze_to, sharp=False):
    c.move_to(0, H)
    c.line_to(0, base)
    for (px, ph, pw) in peaks:
        if sharp:
            c.line_to(px - pw, base); c.line_to(px - pw * .18, base - ph * .7)
            c.line_to(px, base - ph); c.line_to(px + pw * .2, base - ph * .62); c.line_to(px + pw, base)
        else:
            c.line_to(px - pw, base)
            c.curve_to(px - pw * .5, base, px - pw * .25, base - ph, px, base - ph)
            c.curve_to(px + pw * .25, base - ph, px + pw * .5, base, px + pw, base)
    c.line_to(W, base); c.line_to(W, H); c.close_path()
    top = min(base - p[1] for p in peaks)
    g = cairo.LinearGradient(0, top, 0, base)
    g.add_color_stop_rgba(0, *hexc(color)); g.add_color_stop_rgba(1, *hexc(haze_to))
    c.set_source(g); c.fill()

def jag_ridge(base, height, rough, seed, spikes):
    rr = np.random.default_rng(seed)
    n = 257; ys = np.zeros(n); step = 128; amp = height
    ys[0], ys[-1] = rr.uniform(.3, 1) * height, rr.uniform(.3, 1) * height
    while step >= 1:
        for i in range(step, n - 1, step * 2):
            ys[i] = (ys[i - step] + ys[i + step]) / 2 + rr.normal(0, amp)
        amp *= rough; step //= 2
    ys = np.clip(ys, height * .05, None)
    xs = np.linspace(0, 1, n)
    for (fx, fh, fw) in spikes:
        ys += fh * np.clip(1 - np.abs(xs - fx) / fw, 0, 1) ** 1.6
    ys *= 1 - .88 * np.exp(-((xs - .655) / .09) ** 2)      # a valley where the sun sets
    return [(i / (n - 1) * W, base - y) for i, y in enumerate(ys)]

def fill_ridge(pts, top_col, base_col, base, k):
    global img
    s, c = surf()
    c.move_to(0, H); [c.line_to(x, y) for x, y in pts]; c.line_to(W, H); c.close_path()
    top = min(y for _, y in pts)
    g = cairo.LinearGradient(0, top, 0, base)
    g.add_color_stop_rgba(0, *hexc(top_col)); g.add_color_stop_rgba(1, *hexc(base_col))
    c.set_source(g); c.fill()
    r, a = to_np(s); r, a = blur(r, a, k); img = over(img, r, a)

fill_ridge(jag_ridge(Y(HORIZON), Y(.035), .5, 4, [(.10, Y(.15), .022), (.135, Y(.08), .013), (.45, Y(.13), .022), (.48, Y(.07), .012), (.94, Y(.11), .02)]),
           "#a58cc4", "#f6c1a6", Y(HORIZON), 5 * S)
fill_ridge(jag_ridge(Y(HORIZON + .012), Y(.022), .5, 9, []), "#8f86b8", "#f2c4ab", Y(HORIZON + .012), 3 * S)

d = np.sqrt((gx - sx) ** 2 + ((gy - sy) * 1.25) ** 2)
img += (np.exp(-(d / (W * 0.05)) ** 2) * 0.5)[..., None] * np.array(hexc("#fff0c8")[:3])
img += (np.exp(-(d / (W * 0.016)) ** 2) * 0.6)[..., None] * np.array(hexc("#fffbe8")[:3])

# ---------------- floating islands with waterfalls ----------------
def island(c, x, y, w, falls=True):
    h = w * 0.85
    # rock underside
    c.move_to(x - w / 2, y)
    c.curve_to(x - w * .35, y + h * .35, x - w * .12, y + h * .8, x + w * .02, y + h)
    c.curve_to(x + w * .1, y + h * .7, x + w * .38, y + h * .35, x + w / 2, y)
    c.close_path()
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *hexc("#6c5a86")); g.add_color_stop_rgba(1, *hexc("#3b2f55"))
    c.set_source(g); c.fill()
    for i in range(6):   # rock striations
        c.set_source_rgba(.25, .2, .35, .35); c.set_line_width(1.2 * S)
        yy_ = y + h * (0.12 + i * 0.13)
        c.move_to(x - w * (.42 - i * .06), yy_); c.line_to(x + w * (.4 - i * .06), yy_ + h * .03); c.stroke()
    # grassy top
    c.save(); c.translate(x, y); c.scale(w / 2, w * .09)
    c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    g = cairo.LinearGradient(0, y - w * .09, 0, y + w * .09)
    g.add_color_stop_rgba(0, *hexc("#bfe08a")); g.add_color_stop_rgba(1, *hexc("#6f9a5e"))
    c.set_source(g); c.fill()
    # little trees
    for i in range(int(w / (18 * S))):
        tx = x - w * .38 + rng.random() * w * .76; th = rng.uniform(.12, .3) * w
        c.set_source_rgba(*hexc("#4f6e57")); c.move_to(tx, y - th); c.line_to(tx - th * .28, y); c.line_to(tx + th * .28, y); c.close_path(); c.fill()
        c.set_source_rgba(*hexc("#ffc6a6", .35)); c.move_to(tx, y - th); c.line_to(tx + th * .28, y); c.line_to(tx + th * .05, y); c.close_path(); c.fill()
    if falls:
        fx = x + w * .3; top = y + w * .02
        L = h * 2.2
        g = cairo.LinearGradient(0, top, 0, top + L)
        g.add_color_stop_rgba(0, 0.95, 0.97, 1, .9); g.add_color_stop_rgba(.6, .95, .9, 1, .45); g.add_color_stop_rgba(1, 1, .9, .95, 0)
        c.set_source(g)
        c.move_to(fx - 2 * S, top); c.curve_to(fx - 2 * S, top + L * .3, fx - 6 * S, top + L * .6, fx - 10 * S, top + L)
        c.line_to(fx + 8 * S, top + L); c.curve_to(fx + 5 * S, top + L * .6, fx + 4 * S, top + L * .3, fx + 4 * S, top)
        c.close_path(); c.fill()

s, c = surf()
island(c, X(.34), Y(.29), X(.10))
island(c, X(.62), Y(.17), X(.055), falls=True)
island(c, X(.06), Y(.47), X(.04), falls=False)
r, a = to_np(s)
# atmospheric tint: islands sit in warm haze
r = r * 0.85 + a * np.array(hexc("#f3b6a8")[:3]) * 0.15
img = over(img, r, a)
# waterfall mist glow
s, c = surf()
for (x, y, rr) in [(X(.34) + X(.03), Y(.29) + X(.19), X(.04)), (X(.62) + X(.0165), Y(.17) + X(.1), X(.025))]:
    g = cairo.RadialGradient(x, y, 0, x, y, rr)
    g.add_color_stop_rgba(0, 1, .95, .97, .45); g.add_color_stop_rgba(1, 1, .95, .97, 0)
    c.set_source(g); c.arc(x, y, rr, 0, 2 * math.pi); c.fill()
r, a = to_np(s); img = over(img, r, a)

# ---------------- mid hills + distant castle ----------------
s, c = surf()
def hill_path(c, y0, amps, seed):
    rr = random.Random(seed)
    c.move_to(0, H); c.line_to(0, y0)
    n = 9
    pts = [(i / n * W, y0 - rr.uniform(*amps)) for i in range(n + 1)]
    c.line_to(*pts[0])
    for (x0, y0_), (x1, y1_) in zip(pts, pts[1:]):
        mxp = (x0 + x1) / 2
        c.curve_to(mxp, y0_, mxp, y1_, x1, y1_)
    c.line_to(W, H); c.close_path()

hill_path(c, Y(.625), (0, Y(.035)), 3)
g = cairo.LinearGradient(0, Y(.58), 0, Y(.68))
g.add_color_stop_rgba(0, *hexc("#8aa3a8")); g.add_color_stop_rgba(1, *hexc("#a9b89a"))
c.set_source(g); c.fill()

# castle on the left hill
cx0, cy0 = X(.235), Y(.598)
def tower(x, w, h, roof):
    c.set_source_rgba(*hexc("#7a7aa0")); c.rectangle(x - w / 2, cy0 - h, w, h + 6 * S); c.fill()
    c.set_source_rgba(*hexc("#6a5f93")); c.move_to(x - w * .7, cy0 - h); c.line_to(x, cy0 - h - roof); c.line_to(x + w * .7, cy0 - h); c.close_path(); c.fill()
    for k in range(int(h / (9 * S))):
        if rng.random() < .55:
            c.set_source_rgba(1, .85, .5, .9); c.rectangle(x - 1.2 * S, cy0 - h + 6 * S + k * 9 * S, 2.4 * S, 3.2 * S); c.fill()
    c.set_source_rgba(1, .8, .85, .8); c.set_line_width(.8 * S); c.move_to(x, cy0 - h - roof); c.line_to(x, cy0 - h - roof - 7 * S); c.stroke()
    c.set_source_rgba(*hexc("#ff9fb0")); c.move_to(x, cy0 - h - roof - 7 * S); c.line_to(x + 6 * S, cy0 - h - roof - 5 * S); c.line_to(x, cy0 - h - roof - 3 * S); c.fill()
c.set_source_rgba(*hexc("#7a7aa0")); c.rectangle(cx0 - 34 * S, cy0 - 18 * S, 68 * S, 22 * S); c.fill()
for (dx, w_, h_, rf) in [(-30, 10, 34, 14), (-12, 12, 50, 18), (6, 14, 64, 22), (24, 10, 40, 15), (38, 8, 26, 11)]:
    tower(cx0 + dx * S, w_ * S, h_ * S, rf * S)
r, a = to_np(s); r, a = blur(r, a, 1); img = over(img, r, a)

# castle window glow
s, c = surf()
g = cairo.RadialGradient(cx0, cy0 - 30 * S, 0, cx0, cy0 - 30 * S, 70 * S)
g.add_color_stop_rgba(0, 1, .85, .55, .22); g.add_color_stop_rgba(1, 1, .85, .55, 0)
c.set_source(g); c.arc(cx0, cy0 - 30 * S, 70 * S, 0, 2 * math.pi); c.fill()
r, a = to_np(s); img = img + r

# nearer hills
s, c = surf()
hill_path(c, Y(.665), (0, Y(.03)), 11)
g = cairo.LinearGradient(0, Y(.62), 0, Y(.74))
g.add_color_stop_rgba(0, *hexc("#7fa483")); g.add_color_stop_rgba(1, *hexc("#97b878"))
c.set_source(g); c.fill()
r, a = to_np(s); img = over(img, r, a)

s, c = surf()
for band, n, scale, col in [(.615, 320, .42, "#7c94a0"), (.652, 380, .6, "#5a8169")]:
    for _ in range(n):
        x = rng.random() * W; y = Y(band) + rng.uniform(-.012, .02) * H
        if X(.55) < x < X(.75) and band < .63: continue
        r_ = rng.uniform(4, 11) * S * scale
        for k in range(3):
            c.set_source_rgba(*hexc(col, .7)); c.arc(x + rng.uniform(-1, 1) * r_, y - r_ * (1 + k * .4), r_ * (1 - k * .2), 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*hexc("#ffc6a0", .35)); c.arc(x - r_ * .35, y - r_ * 1.4, r_ * .5, 0, 2 * math.pi); c.fill()
r, a = to_np(s); r, a = blur(r, a, 3 * S); img = over(img, r, a)
hillmask = ((gy > Y(.59)) & (gy < Y(.76))).astype(np.float32)[..., None]
n2 = cv2.resize(cv2.GaussianBlur(np_rng.normal(0, 1, (H // 6, W // 6)).astype(np.float32), (0, 0), 1.5), (W, H))
img = img * (1 + n2[..., None] * 0.035 * hillmask)

# ---------------- river that catches the sunset ----------------
s, c = surf()
c.move_to(X(.60), Y(.655));
c.curve_to(X(.52), Y(.67), X(.62), Y(.70), X(.46), Y(.72))
c.curve_to(X(.30), Y(.745), X(.18), Y(.74), X(.0), Y(.775))
c.line_to(X(.0), Y(.815))
c.curve_to(X(.22), Y(.78), X(.36), Y(.775), X(.50), Y(.735))
c.curve_to(X(.66), Y(.70), X(.57), Y(.675), X(.615), Y(.655))
c.close_path()
g = cairo.LinearGradient(0, Y(.65), 0, Y(.81))
g.add_color_stop_rgba(0, *hexc("#fff0cf")); g.add_color_stop_rgba(.35, *hexc("#f7c2b4")); g.add_color_stop_rgba(.7, *hexc("#b7a6dd")); g.add_color_stop_rgba(1, *hexc("#7f7cc0"))
c.set_source(g); c.fill_preserve()
c.set_source_rgba(.28, .42, .3, .55); c.set_line_width(2.2 * S); c.stroke()
for _ in range(90):   # sparkles
    t = rng.random(); x = lerp(X(.6), X(.02), t); y = lerp(Y(.66), Y(.79), t) + rng.uniform(-6, 6) * S
    c.set_source_rgba(1, 1, .94, rng.uniform(.35, .9)); c.rectangle(x, y, rng.uniform(4, 16) * S * (.5 + t), .7 * S * (.6 + t)); c.fill()
r, a = to_np(s); img = over(img, r, a)

# ---------------- the meadow ----------------
s, c = surf()
c.move_to(0, H); c.line_to(0, Y(.80))
c.curve_to(X(.25), Y(.765), X(.55), Y(.755), X(.75), Y(.735))
c.curve_to(X(.85), Y(.725), X(.95), Y(.72), W, Y(.715))
c.line_to(W, H); c.close_path()
g = cairo.LinearGradient(0, Y(.72), 0, H)
g.add_color_stop_rgba(0, *hexc("#b7d77a")); g.add_color_stop_rgba(.35, *hexc("#8fc46a"))
g.add_color_stop_rgba(.7, *hexc("#5e9a52")); g.add_color_stop_rgba(1, *hexc("#3d6f45"))
c.set_source(g); c.fill()
r, a = to_np(s); img = over(img, r, a)

# warm sunlit path where Juni runs
d2 = np.abs(gy - Y(.865)) / Y(.06)
img += (np.exp(-d2 ** 2) * 0.16)[..., None] * np.array(hexc("#ffe2a0")[:3])

# soft painterly mottling on the grass
noise = cv2.GaussianBlur(np_rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 2)
noise = cv2.resize(noise, (W, H), interpolation=cv2.INTER_CUBIC)
mead = (gy > Y(.73)).astype(np.float32)[..., None]
img = img * (1 + noise[..., None] * 0.045 * mead)

# ---------------- the blossom wishing tree ----------------
s, c = surf()
tx, ty = X(.865), Y(.79)
c.set_source_rgba(*hexc("#4a3350"))
c.move_to(tx - 26 * S, ty); c.curve_to(tx - 10 * S, ty - 60 * S, tx - 30 * S, ty - 140 * S, tx - 6 * S, ty - 230 * S)
c.line_to(tx + 10 * S, ty - 230 * S); c.curve_to(tx + 2 * S, ty - 140 * S, tx + 24 * S, ty - 60 * S, tx + 34 * S, ty); c.close_path(); c.fill()
for (dx, dy, ex, ey) in [(-4, -150, -120, -250), (0, -190, 110, -280), (-6, -110, -170, -180), (6, -120, 150, -200)]:
    c.set_line_width(9 * S); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(tx + dx * S, ty + dy * S); c.curve_to(tx + dx * S, ty + (dy - 40) * S, tx + ex * .6 * S, ty + ey * S, tx + ex * S, ty + ey * S); c.stroke()
r, a = to_np(s); img = over(img, r, a)

s, c = surf()
canopy = []
canopy.append((tx, ty - 300 * S, 70 * S)); canopy.append((tx, ty - 250 * S, 75 * S))
for _ in range(70):
    ang = rng.random() * 2 * math.pi; rad = math.sqrt(rng.random())
    yy_ = math.sin(ang) * rad * 80 * S
    canopy.append((tx + math.cos(ang) * rad * 160 * S, ty - 270 * S + yy_ - (1 - abs(math.cos(ang))) * 10 * S, rng.uniform(26, 46) * S))
for (x, y, rr) in canopy:
    c.set_source_rgba(*hexc("#a8558b")); c.arc(x, y, rr, 0, 2 * math.pi); c.fill()
r, a = to_np(s); r, a = blur(r, a, 9 * S); img = over(img, r, a)

s, c = surf()
pinks_dark = ["#b9649a", "#c76fa3", "#a85691"]
pinks_lit = ["#ffd3e4", "#ffc0d8", "#ffe6ef", "#ffb0cc", "#f7a1c4"]
for _ in range(9000):
    cx_, cy_, cr = rng.choice(canopy)
    ang = rng.random() * 2 * math.pi; rad = rng.random() ** .5 * cr * 1.05
    x = cx_ + math.cos(ang) * rad; y = cy_ + math.sin(ang) * rad
    # light comes from the low sun to the left and slightly below
    lit = np.clip(.5 + (tx - x) / (300 * S) * .9 + (y - (ty - 268 * S)) / (200 * S) * .3 + rng.gauss(0, .18), 0, 1)
    col = rng.choice(pinks_lit if rng.random() < lit else pinks_dark)
    c.set_source_rgba(*hexc(col, rng.uniform(.6, .95))); c.arc(x, y, rng.uniform(1.6, 4.2) * S, 0, 2 * math.pi); c.fill()
r, a = to_np(s); r, a = blur(r, a, 3); img = over(img, r, a)

# glowing lanterns / blossoms in the tree
s, c = surf()
for _ in range(22):
    ang = rng.random() * 2 * math.pi; rad = rng.random() ** .5
    x = tx + math.cos(ang) * rad * 150 * S; y = ty - 265 * S + math.sin(ang) * rad * 85 * S
    g = cairo.RadialGradient(x, y, 0, x, y, 9 * S)
    g.add_color_stop_rgba(0, 1, .95, .8, .75); g.add_color_stop_rgba(1, 1, .9, .7, 0)
    c.set_source(g); c.arc(x, y, 10 * S, 0, 2 * math.pi); c.fill()
r, a = to_np(s); img = img + r * .55
# fallen petals pooled under the tree
s, c = surf()
for _ in range(260):
    x = tx + rng.gauss(0, 120 * S); y = ty + rng.uniform(-6, 30) * S
    c.set_source_rgba(*hexc(rng.choice(["#ffc1d6", "#ff9fc0", "#ffe3ee"]), .85))
    c.save(); c.translate(x, y); c.rotate(rng.random() * 3); c.scale(3 * S, 1.6 * S); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
r, a = to_np(s); img = over(img, r, a)

# ---------------- flowers + grass blades ----------------
s, c = surf()
flower_cols = ["#ffffff", "#ffd1e3", "#ff9fc4", "#d9b8ff", "#fff0a8", "#ffc59a"]
for _ in range(2600):
    y = Y(.76) + (rng.random() ** .8) * (H - Y(.76))
    depth = (y - Y(.76)) / (H - Y(.76))
    x = rng.random() * W
    if abs(y - Y(.865)) < Y(.022) and rng.random() < .75: continue   # keep her running path clearer
    rr = (0.8 + depth * 3.2) * S * rng.uniform(.7, 1.2)
    col = rng.choice(flower_cols)
    if depth > .35 and rng.random() < .5:
        for k in range(5):
            ang = k / 5 * 2 * math.pi
            c.set_source_rgba(*hexc(col, .95)); c.arc(x + math.cos(ang) * rr, y + math.sin(ang) * rr * .7, rr * .75, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*hexc("#ffcf5a")); c.arc(x, y, rr * .55, 0, 2 * math.pi); c.fill()
    else:
        c.set_source_rgba(*hexc(col, .9)); c.arc(x, y, rr, 0, 2 * math.pi); c.fill()
r, a = to_np(s); img = over(img, r, a)

s, c = surf()
for _ in range(9000):
    y = Y(.74) + (rng.random() ** .7) * (H - Y(.74))
    depth = (y - Y(.74)) / (H - Y(.74))
    x = rng.random() * W
    L = (3 + depth * 16) * S * rng.uniform(.6, 1.3)
    lean = rng.uniform(-.35, .35) * L
    shade = rng.uniform(.0, 1)
    col = (lerp(.30, .72, shade) * (1 - depth * .3), lerp(.52, .85, shade) * (1 - depth * .25), lerp(.25, .42, shade) * (1 - depth * .3))
    c.set_source_rgba(*col, .55); c.set_line_width((0.6 + depth * 1.4) * S)
    c.move_to(x, y); c.curve_to(x, y - L * .5, x + lean * .5, y - L * .8, x + lean, y - L); c.stroke()
r, a = to_np(s); img = over(img, r, a)

# ---------------- finishing: bloom, warm grade, vignette, grain ----------------
img = np.clip(img, 0, 1.6)
bright = np.clip(img - 0.78, 0, None)
img = img + cv2.GaussianBlur(bright, (0, 0), 18 * S) * 0.9
vx = (gx / W - .5); vy = (gy / H - .55)
v = 1 - np.clip((vx ** 2 * 1.1 + vy ** 2 * 1.6) * 0.65, 0, .4)
img = img * v[..., None]
img = img + np_rng.normal(0, .008, img.shape).astype(np.float32)
out = (np.clip(img, 0, 1) * 255).astype(np.uint8)
cv2.imwrite("/home/claude/work/myth_bg.png", cv2.cvtColor(out, cv2.COLOR_RGB2BGR))

# ---------------- foreground grass tips (drawn in front of Juni's paws) ----------------
fs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(fs)
for _ in range(2200):
    x = rng.random() * W
    y = Y(.865) + rng.uniform(-.004, .03) * H
    L = rng.uniform(5, 13) * S
    lean = rng.uniform(-.4, .4) * L
    shade = rng.uniform(0, 1)
    c.set_source_rgba(lerp(.35, .7, shade), lerp(.6, .86, shade), lerp(.28, .45, shade), .85)
    c.set_line_width(rng.uniform(.8, 1.6) * S)
    c.move_to(x, y); c.curve_to(x, y - L * .5, x + lean * .5, y - L * .8, x + lean, y - L); c.stroke()
for _ in range(160):
    x = rng.random() * W; y = Y(.865) + rng.uniform(.0, .03) * H; rr = rng.uniform(1.6, 3) * S
    c.set_source_rgba(*hexc(rng.choice(flower_cols), .95)); c.arc(x, y - rr * 2, rr, 0, 2 * math.pi); c.fill()
fs.write_to_png("/home/claude/work/myth_fg.png")
print("done")
