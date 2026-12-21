"""Inline the images into juni-walk.html so it is one self-contained file."""
import base64, pathlib
root = pathlib.Path(__file__).parent
uri = lambda p: "data:image/webp;base64," + base64.b64encode((root / p).read_bytes()).decode()
src = (root / "juni-walk.src.html").read_text(encoding="utf-8")
out = src.replace("{{BG}}", uri("assets/meadow-background.webp")).replace("{{FG}}", uri("assets/meadow-grass-front.webp")).replace("{{SPRITE}}", uri("assets/juni-run-sprite.webp"))
(root / "juni-walk.html").write_text(out, encoding="utf-8")
print("wrote juni-walk.html", len(out) // 1024, "KB")

png = lambda p: "data:image/png;base64," + base64.b64encode((root / p).read_bytes()).decode()
start = (root / "start.src.html").read_text(encoding="utf-8").replace("{{JUNI}}", png("assets/juni-pixel-sprite.png"))
font = lambda p: "data:font/woff2;base64," + base64.b64encode((root / p).read_bytes()).decode()
start = (start.replace("{{SILK400}}", font("assets/fonts/silkscreen-latin-400-normal.woff2"))
              .replace("{{SILK700}}", font("assets/fonts/silkscreen-latin-700-normal.woff2"))
              .replace("{{VT323}}", font("assets/fonts/vt323-latin-400-normal.woff2")))
(root / "start.html").write_text(start, encoding="utf-8")
print("wrote start.html", len(start) // 1024, "KB")
