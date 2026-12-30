# wedding-trivia
## Juni's journey (pixel game)
- `start.html` — Juniland start screen (candy pixel world, pixel Juni trotting the hills, "Begin Juni's Journey").
- `juni-walk.html` — the score reveal: pixel Juni gallops across a pixel sunset meadow, sits at her tier, and the item pops up beside her.
  Scoring uses Krillion's values: Kibble 10 · Tennis Ball 30 · Pup Cup 60 · Buried Bone 85 · Junillion 100 (One in a Junillion).
- Juni's run frames are cut from real park video (`assets/juni-run-sprite.webp` → `assets/pixel-juni-run.png`); the meadow is painted by `assets/paint_meadow.py`, the pixel versions by `assets/pixel_assets.py`.
- Guests enter their name, read the HOW TO PLAY rules (with an example) and tick "I get it", wait for the host, then play every question in `questions.md` once (30 s each) and get a Juniland scorecard; results save to the artifact's shared db.
- Host link: the artifact URL + `#host` opens the dashboard (guests wait in the lobby until START GAME; BACK TO START is hidden while live): START GAME, END GAME (reveals the leaderboard to everyone), and RESTART GAME (tap twice: wipes all scores, back to the lobby).
- `scan-to-play.html`: big-screen QR code for the guest link, with a small HOST button for the host link.
- Add `#test` to the game page address to show tier test buttons.
- Edit `questions.md` or the `*.src.html` files, then run `python3 build.py`. In the quiz, call `JuniWalk.walkTo(tier)` (0–5); it resolves with the points once she sits.
