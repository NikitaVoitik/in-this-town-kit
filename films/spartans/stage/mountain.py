"""The mountain at night: mountain(s) builds the land round the secret path."""

from films.spartans.stage.road import narrows


def mountain(s, time="night", more=None, near=None, fine=((-162, -102, -112, -14, 0.42),), k=0.6):
    narrows(s, time, fine=list(fine), near=near, k=k, look=more)
