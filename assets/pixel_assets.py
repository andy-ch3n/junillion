"""Pixel-art assets for Juni's run: meadow, front grass, run cycle, sitting pose."""
import math, numpy as np, cv2, cairocffi as cairo
from PIL import Image

OUT = "/home/claude/wedding-trivia/assets/"
ART_W = 432                                      # meadow width in art pixels

# ---------- meadow: pixelate the painting into flat candy-pastel bands ----------
bg = Image.open("/home/claude/work/myth_bg.png").convert("RGB")
art_h = round(bg.height * ART_W / bg.width)
small = bg.resize((ART_W, art_h), Image.BOX)
small = small.quantize(colors=56, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
small.save(OUT + "pixel-meadow.png")
print("meadow", small.size)

fg = Image.open("/home/claude/work/myth_fg.png").convert("RGBA")
fsmall = fg.resize((ART_W, art_h), Image.BOX)
a = np.array(fsmall)
a[..., 3] = np.where(a[..., 3] > 90, 255, 0)
rgb = Image.fromarray(a[..., :3]).quantize(colors=12, dither=Image.Dither.NONE).convert("RGB")
a[..., :3] = np.array(rgb)
y0, y1 = int(.835 * art_h), int(.90 * art_h) + 1
Image.fromarray(a[y0:y1]).save(OUT + "pixel-grass-front.png")
print("grass rows", y0, y1, art_h)

# ---------- run cycle from her real frames ----------
PAL = dict(k=(20, 20, 24), g=(58, 58, 66), w=(246, 244, 238), p=(255, 120, 170), t=(140, 104, 72), e=(255, 255, 255))
sp = Image.open("/home/claude/work/juni_run.png").convert("RGBA")
cw, ch = sp.width // 9, sp.height
TW, TH = 64, 34
frames = []
for i in range(9):
    cell = sp.crop((i * cw, 0, (i + 1) * cw, ch))
    big = np.array(cell).astype(int); R, G, B, A = big[..., 0], big[..., 1], big[..., 2], big[..., 3]
    pm = ((R - G > 12) & (R - B > 2) & (R > 120) & (A > 150)).astype(np.float32)
    pmask = cv2.resize(pm, (TW, TH), interpolation=cv2.INTER_AREA) > .2
    f = np.array(cell.resize((TW, TH), Image.LANCZOS)).astype(int)
    r, g, b, al = f[..., 0], f[..., 1], f[..., 2], f[..., 3]; L = (r * 3 + g * 6 + b) / 10
    cls = np.full(r.shape, "k", object); cls[L > 62] = "g"; cls[(L > 62) & (r - b > 28) & (L < 140)] = "t"
    cls[L > 128] = "w"; cls[pmask & (al > 110)] = "p"
    out = np.zeros((TH, TW, 4), np.uint8)
    for k, v in PAL.items(): out[cls == k, :3] = v
    out[..., 3] = np.where(al > 100, 255, 0)
    frames.append(out)
Image.fromarray(np.concatenate(frames, 1)).save(OUT + "pixel-juni-run.png")

# ---------- sitting pose, drawn at 8x then snapped to the same palette ----------
SW, SH, K = 40, 34, 10
def sit_frame(tail_up):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW * K, SH * K); c = cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_NONE); c.scale(K, K)
    col = lambda n: c.set_source_rgb(*[v / 255 for v in PAL[n]])
    def ell(x, y, rx, ry, rot=0):
        c.save(); c.translate(x, y); c.rotate(math.radians(rot)); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    # tail, swept along the ground (or up mid-wag)
    col("k"); c.set_line_width(1.8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if tail_up: c.move_to(13, 29); c.curve_to(9, 28, 6, 25, 5, 20)
    else:       c.move_to(13, 31); c.curve_to(9, 32, 6, 31.5, 3, 30)
    c.stroke()
    # far front leg
    col("g"); c.rectangle(23.4, 20, 2, 5); c.fill(); col("w"); c.rectangle(23.4, 25, 2, 7); c.fill()
    # haunch + torso
    col("k"); ell(14.5, 27, 7, 5.6); c.fill()
    # torso: a clean slope from the back of her head down to the haunch, no hump
    c.move_to(22.5, 10.5)                 # back of the neck
    c.curve_to(19, 14, 13, 18.5, 9.5, 23)  # straight-ish back line
    c.line_to(12, 31.5); c.line_to(24, 31.5)
    c.line_to(28, 20)                      # chest
    c.curve_to(28.5, 16, 27.5, 13, 26.5, 11.5)
    c.close_path(); c.fill()
    col("t"); ell(12.5, 28.2, 2.1, 1.7); c.fill()
    # rear paw
    col("w"); ell(20.5, 32.4, 3.2, 1.3); c.fill()
    # white chest blaze, then the near front leg: black to the elbow, white below
    ell(26, 17, 1.4, 3.2, -14); c.fill()
    col("k"); c.rectangle(25.6, 19.5, 2.4, 5.5); c.fill()
    col("w"); c.rectangle(25.6, 25, 2.4, 7.2); c.fill()
    ell(27.4, 32.4, 2.4, 1.1); c.fill(); ell(24.6, 32.4, 1.8, 1.1); c.fill()
    # harness band around the chest + strap over the back
    col("p"); c.save(); c.translate(23, 15.5); c.rotate(math.radians(-48)); c.rectangle(-1.1, -5.2, 2.2, 10.4); c.restore(); c.fill()
    c.save(); c.translate(19.5, 19.5); c.rotate(math.radians(-40)); c.rectangle(-1, -4.6, 2, 9.2); c.restore(); c.fill()
    # head
    col("k"); ell(26, 9.5, 5.2, 4.4); c.fill()
    c.move_to(28, 7.4); c.curve_to(31, 7.2, 34, 8.6, 35.4, 9.8); c.curve_to(35.6, 11.6, 33.6, 12.6, 31, 12.6); c.line_to(28, 12.4); c.close_path(); c.fill()
    col("g"); c.rectangle(29.5, 11.8, 4.6, .9); c.fill()
    col("k"); ell(35.3, 9.9, 1.1, 1); c.fill()
    # semi-perked ear, tip folding forward
    c.move_to(22.4, 8); c.curve_to(21.8, 5, 22.6, 2.2, 24.2, 1); c.curve_to(25.6, 2, 26.2, 4.6, 26, 8); c.close_path(); c.fill()
    c.move_to(24.2, 1); c.curve_to(26, .2, 27.6, .8, 28.2, 2.4); c.line_to(25.4, 2.6); c.close_path(); c.fill()
    s.flush()
    arr = np.frombuffer(s.get_data(), np.uint8).reshape(SH * K, SW * K, 4)
    rgba = np.zeros((SH, SW, 4), np.uint8)
    keys = list(PAL); cols = np.array([PAL[k] for k in keys], np.float32)
    for y in range(SH):
        for x in range(SW):
            blk = arr[y * K:(y + 1) * K, x * K:(x + 1) * K].reshape(-1, 4).astype(np.float32)
            cov = blk[:, 3].mean() / 255
            if cov < .45: continue
            px = blk[blk[:, 3] > 200]
            if not len(px): continue
            ids = ((cols[None] - px[:, None, 2::-1]) ** 2).sum(2).argmin(1)
            k = keys[int(np.bincount(ids, minlength=len(keys)).argmax())]
            rgba[y, x, :3] = PAL[k]; rgba[y, x, 3] = 255
    # eye glint
    rgba[8, 29, :3] = PAL["e"]; rgba[8, 29, 3] = 255
    return rgba
sit = np.concatenate([sit_frame(False), sit_frame(True)], 1)
Image.fromarray(sit).save(OUT + "pixel-juni-sit.png")
Image.fromarray(sit).resize((SW * 2 * 8, SH * 8), Image.NEAREST).save("/home/claude/work/sit_big.png")
print("done")
