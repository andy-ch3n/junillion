"""Inline images and fonts so each page is one self-contained file."""
import base64, pathlib
root = pathlib.Path(__file__).parent
def data(p, mime): return f"data:{mime};base64," + base64.b64encode((root / p).read_bytes()).decode()
fonts = {"{{SILK400}}": data("assets/fonts/silkscreen-latin-400-normal.woff2", "font/woff2"),
         "{{SILK700}}": data("assets/fonts/silkscreen-latin-700-normal.woff2", "font/woff2"),
         "{{VT323}}": data("assets/fonts/vt323-latin-400-normal.woff2", "font/woff2")}
import json, re

def load_questions():
    """questions.md → [{q, hint, answers: [[name, tier, [alts]]]}]; tiers: 10→1, 30→2, 60→3, 85→4, 100→5."""
    TIER = {"10": 1, "30": 2, "60": 3, "85": 4, "100": 5}
    out, cur = [], None
    for line in (root / "questions.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"## \d+\.\s+(.*)", line)
        if m:
            cur = {"q": m.group(1).strip(), "hint": "", "answers": []}; out.append(cur); continue
        if cur is None: continue
        if line.startswith("## "): cur = None; continue
        if line.startswith("Hint:"): cur["hint"] = line[5:].strip(); continue
        m = re.match(r"- (\d+) pts?(?: \((\d+|exact)\))?: (.*)", line)
        if not m: continue
        if m.group(2) == "exact": cur["exact"] = True
        tier = 6 if m.group(1) == "150" else int(m.group(1)) if m.group(1) in "12345" and len(m.group(1)) == 1 else TIER.get(m.group(1))
        if not tier: continue
        for entry in m.group(3).split("; "):
            entry = entry.strip()
            am = re.match(r"(.*?) \(([^()]*)\)$", entry)
            name, alts = (am.group(1), [a.strip() for a in am.group(2).split(", ") if a.strip()]) if am else (entry, [])
            if name: cur["answers"].append([name, tier, alts])
    return [q for q in out if q["answers"]]

QUESTIONS = load_questions()
for q in QUESTIONS: print(f"  {len(q['answers']):5d} answers  {q['q']}")

pages = {
    "juni-walk.html": ("juni-walk.src.html", {"{{BG}}": data("assets/pixel-meadow.png", "image/png"),
                                              "{{FG}}": data("assets/pixel-grass-front.png", "image/png"),
                                              "{{RUN}}": data("assets/pixel-juni-run.png", "image/png"),
                                              "{{SIT}}": data("assets/pixel-juni-sit.png", "image/png"),
                                              "{{QUESTIONS}}": json.dumps(QUESTIONS, ensure_ascii=False)}),
    "start.html": ("start.src.html", {"{{JUNI}}": data("assets/juni-pixel-sprite.png", "image/png")}),
}
for out, (src, subs) in pages.items():
    s = (root / src).read_text(encoding="utf-8")
    for k, v in {**subs, **fonts}.items(): s = s.replace(k, v)
    assert "{{" not in s, f"unfilled placeholder in {out}"
    (root / out).write_text(s, encoding="utf-8")
    print("wrote", out, len(s) // 1024, "KB")

# New Year's Eve copy: same game and questions, NYE skin, written to nye/
import importlib.util
spec = importlib.util.spec_from_file_location("nye", root / "themes" / "nye.py"); nye = importlib.util.module_from_spec(spec); spec.loader.exec_module(nye)
(root / "nye").mkdir(exist_ok=True)
for out in pages:
    (root / "nye" / out).write_text(nye.apply(out, (root / out).read_text(encoding="utf-8")), encoding="utf-8")
    print("wrote nye/" + out)
