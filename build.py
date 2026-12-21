"""Inline images and fonts so each page is one self-contained file."""
import base64, pathlib
root = pathlib.Path(__file__).parent
def data(p, mime): return f"data:{mime};base64," + base64.b64encode((root / p).read_bytes()).decode()
fonts = {"{{SILK400}}": data("assets/fonts/silkscreen-latin-400-normal.woff2", "font/woff2"),
         "{{SILK700}}": data("assets/fonts/silkscreen-latin-700-normal.woff2", "font/woff2"),
         "{{VT323}}": data("assets/fonts/vt323-latin-400-normal.woff2", "font/woff2")}
pages = {
    "juni-walk.html": ("juni-walk.src.html", {"{{BG}}": data("assets/pixel-meadow.png", "image/png"),
                                              "{{FG}}": data("assets/pixel-grass-front.png", "image/png"),
                                              "{{RUN}}": data("assets/pixel-juni-run.png", "image/png"),
                                              "{{SIT}}": data("assets/pixel-juni-sit.png", "image/png")}),
    "start.html": ("start.src.html", {"{{JUNI}}": data("assets/juni-pixel-sprite.png", "image/png")}),
}
for out, (src, subs) in pages.items():
    s = (root / src).read_text(encoding="utf-8")
    for k, v in {**subs, **fonts}.items(): s = s.replace(k, v)
    assert "{{" not in s, f"unfilled placeholder in {out}"
    (root / out).write_text(s, encoding="utf-8")
    print("wrote", out, len(s) // 1024, "KB")
