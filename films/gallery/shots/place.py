"""One of the finished places, as it is. eye, target and lens stand in shots.toml."""

eye, target, lens = s.spec["eye"], s.spec["target"], s.spec["lens"]
s.move((eye, target), ([eye[0], eye[1] + 2, eye[2]], target), lens=lens)
