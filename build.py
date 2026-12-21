"""Inline the images into juni-walk.html so it is one self-contained file."""
import base64, pathlib
root = pathlib.Path(__file__).parent
uri = lambda p: "data:image/webp;base64," + base64.b64encode((root / p).read_bytes()).decode()
src = (root / "juni-walk.src.html").read_text(encoding="utf-8")
out = src.replace("{{BG}}", uri("assets/meadow-background.webp")).replace("{{FG}}", uri("assets/meadow-grass-front.webp")).replace("{{SPRITE}}", uri("assets/juni-run-sprite.webp"))
(root / "juni-walk.html").write_text(out, encoding="utf-8")
print("wrote juni-walk.html", len(out) // 1024, "KB")
