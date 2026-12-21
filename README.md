# wedding-trivia
## Juni's run (points animation)
`juni-walk.html`: Juni gallops across a painted fantasy meadow. The more points an answer is worth, the farther she runs.
- `assets/juni-run-sprite.webp`: the real Juni, a 9-frame gallop cut from the dog-park video
- `assets/meadow-background.webp` + `assets/meadow-grass-front.webp`: the sunset meadow (moon, floating islands, castle, blossom tree), painted by `assets/paint_meadow.py`
- Edit `juni-walk.src.html`, then run `python3 build.py` to inline the images into one file. In the quiz, call `JuniWalk.walkTo(points)`.
