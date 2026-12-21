# wedding-trivia
## Juni's run (points animation)
`juni-walk.html` — Juni runs across the dog-park field; the more points an answer is worth, the farther she goes.
Built from real footage: `assets/juni-run-sprite.webp` is a 9-frame gallop cut from the park video, and
`assets/dog-park-field.webp` is the field (stitched from the same clip, other dogs removed).
Edit `juni-walk.src.html`, then run `python3 build.py` to inline the images. In the quiz, call `JuniWalk.walkTo(points)`.
