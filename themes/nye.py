"""New Year's Eve skin: build.py applies this to the built pages and writes them to nye/."""

CSS = """
<style id="nye">
  :root { --pink: #f2c14e; --pink-soft: #f7e2a6; --mint: #cfd6e6; --gold: #fff3c4; --choc: #0b1026; --choc-2: #161d3d; --ink: #3a4a8c; }
  body { background: #0b1026; }
  /* night: a navy tint multiplied over the candy world and the meadow (fireworks and UI sit above it) */
  body:not(:has(#field))::before { content: ""; position: fixed; inset: 0; z-index: 1; pointer-events: none; background: #2a3780; mix-blend-mode: multiply; }
  .field::after { content: ""; position: absolute; inset: 0; z-index: 1; pointer-events: none; background: #7d8ad6; mix-blend-mode: multiply; }
  .hero { z-index: 3; }
  .tagline { color: #cfd6e6 !important; text-shadow: 1px 1px 0 rgba(0,0,0,.6); }
  .field { border-color: #f2c14e; box-shadow: 0 0 0 3px rgba(242,193,78,.25), 0 0 26px rgba(242,193,78,.35); }
  .title { background: repeating-linear-gradient(#ffffff 0 3px, #fff1c9 3px 6px); -webkit-background-clip: text; background-clip: text;
    filter: drop-shadow(-5px 0 0 #f2c14e) drop-shadow(5px 0 0 #cfd6e6) drop-shadow(0 4px 0 rgba(0,0,0,.35)); }
  .subtitle { color: #f2c14e; text-shadow: 2px 2px 0 rgba(0,0,0,.4); }
  /* fireworks layers */
  canvas.nye-fw { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 2; pointer-events: none; mix-blend-mode: screen; image-rendering: pixelated; }
  .field canvas.nye-fw { position: absolute; width: 100%; height: 100%; z-index: 4; }
  /* party hat on Juni */
  .juni::before { content: ""; position: absolute; left: 74%; top: -17%; width: 15%; height: 42%;
    clip-path: polygon(50% 0, 100% 100%, 0 100%);
    background: repeating-linear-gradient(-35deg, #f2c14e 0 22%, #e8475f 22% 40%); image-rendering: pixelated; }
  .juni::after { content: ""; position: absolute; left: 79%; top: -25%; width: 5%; aspect-ratio: 1; background: #fff3c4; box-shadow: 0 0 6px #fff3c4; }
  @media (prefers-reduced-motion: reduce) { canvas.nye-fw { display: none; } }
</style>
"""

FIREWORKS = """
<script>
{
  const COLORS = ["#f2c14e", "#fff3c4", "#e8475f", "#cfd6e6", "#7fd3ff", "#ffffff"];
  const host = document.getElementById("field") || document.body;
  const cv = document.createElement("canvas"); cv.className = "nye-fw"; cv.setAttribute("aria-hidden", "true");
  host.prepend(cv);
  const g = cv.getContext("2d"), PX = host === document.body ? 3 : 2;
  let W = 0, H = 0, parts = [], rockets = [], next = 0;
  const size = () => { const r = cv.getBoundingClientRect(); W = Math.ceil(r.width / PX); H = Math.ceil(r.height / PX); cv.width = W; cv.height = H; };
  size(); addEventListener("resize", size);
  const launch = () => rockets.push({ x: W * (.15 + Math.random() * .7), y: H, vy: -(H * .018 + Math.random() * H * .006), top: H * (.12 + Math.random() * .25), c: COLORS[Math.random() * COLORS.length | 0] });
  const burst = r => { const n = 26 + (Math.random() * 18 | 0); for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, s = .5 + Math.random() * .9;
    parts.push({ x: r.x, y: r.y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, life: 1, c: Math.random() < .25 ? "#ffffff" : r.c }); } };
  const tick = now => {
    g.clearRect(0, 0, W, H);
    if (now > next) { launch(); next = now + 700 + Math.random() * 1400; }
    rockets = rockets.filter(r => { r.y += r.vy; g.fillStyle = "#fff3c4"; g.fillRect(r.x | 0, r.y | 0, 1, 2); if (r.y <= r.top) { burst(r); return false; } return true; });
    parts = parts.filter(p => { p.x += p.vx; p.y += p.vy; p.vy += .015; p.vx *= .985; p.life -= .012;
      if (p.life <= 0) return false; g.globalAlpha = Math.min(1, p.life * 1.4); g.fillStyle = p.c; g.fillRect(p.x | 0, p.y | 0, 1, 1); return true; });
    g.globalAlpha = 1; requestAnimationFrame(tick);
  };
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) requestAnimationFrame(tick);
}
</script>
"""

TEXT = {
    "start.html": [
        ("KRILLION - CANDYLAND VERSION", "NEW YEAR'S EVE EDITION"),
        ("BEGIN JUNI'S JOURNEY", "BEGIN THE COUNTDOWN"),
        ("<title>", "<title>NYE · "),
    ],
    "juni-walk.html": [
        ("<h1>JUNI'S JOURNEY</h1>", "<h1>JUNI'S COUNTDOWN</h1>"),
        ("rarer answers send her farther</p>", "rarer answers send her farther · happy new year!</p>"),
        ('id="sumDone">JOURNEY COMPLETE', 'id="sumDone">HAPPY NEW YEAR!'),
        ("`Juniland 🐾 ", "`Juniland NYE 🎆 "),
        ("<title>", "<title>NYE · "),
    ],
}

def apply(name, html):
    for old, new in TEXT.get(name, []):
        assert old in html, f"nye: {old!r} not found in {name}"
        html = html.replace(old, new, 1)
    html = html.replace("</head>", CSS + "</head>", 1)
    i = html.rindex("</body>")
    return html[:i] + FIREWORKS + html[i:]
