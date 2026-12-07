"""Pixel art: every character is drawn as a grid of letters.

  X = black, W = white (eyes), . = empty (see-through)
Edit the letters to redraw them! Every row in a grid must be the same length.
"""


# The little guy, drawn as a pixel grid. Each letter is one square:
#   X = black, W = white (the eyes), . = empty (see-through)
# Edit the letters to redraw him! Every row must be the same length.
CREATURE_PIXELS = [
    "..XX........XX..",   # ears
    "..XX........XX..",
    "XXXXXXXXXXXXXXXX",   # head
    "XXXXXXXXXXXXXXXX",
    "XXWWXXXXXXXXWWXX",   # eyes
    "XXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXX",
    ".....XXXXXX...XX",   # neck + right hand (raised)
    ".....XXXXXX...XX",
    "XXXXXXXXXXXXXXXX",   # arms stretched out
    "XXXXXXXXXXXXXXXX",
    "XX...XXXXXX.....",   # left hand (down) + body
    "XX...XXXXXX.....",
    ".....XXXXXX.....",
    "....XXX..XXX....",   # legs
    "....XXX..XXX....",
    "....XXX..XXX....",
    "..XXXXX..XXXXX..",   # feet
    "..XXXXX..XXXXX..",
]

# Twat, the main character, as seen on the intro screen. Same letters as above.
TWAT_PIXELS = [
    "....XXX.......XXX...",   # ears
    "....XXX.......XXX...",
    "XXXXXXXXXXXXXXXXXXXX",   # big head
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXWWXXXXXXXXWWXXXX",   # eyes
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "......XXXXXXXX......",   # neck
    "......XXXXXXXX......",
    "......XXXXXXXX......",
    "......XXXXXXXX....XX",   # right hand (raised)
    "......XXXXXXXX....XX",
    "XXXXXXXXXXXXXXXXXXXX",   # arms
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XX....XXXXXXXX......",   # left hand (down) + body
    "......XXXXXXXX......",
    "......XXXXXXXX......",
    "......XXXXXXXXXXXXXX",   # hips, mid-stride
    "......XXXXXXXXXXXXXX",
    "......XXXXXXXXXXXXXX",
    "......XXXXXXXXXXXXXX",
    "......XXXX.......XXX",   # legs
    "......XXXX.......XXX",
    "......XXXX.......XXX",
    "......XXXX.......XXX",
    "..XXXXXXXX..........",   # left foot
    "..XXXXXXXX..........",
    "..XXXXXXXX..........",
]

# --- Twat's running animation ---
# Every frame keeps the same head (the first 15 rows of TWAT_PIXELS) and only
# changes the arms and legs. They play in order, over and over, while he runs.
TWAT_HEAD = TWAT_PIXELS[:15]   # [:15] = "the first 15 rows" (ears, head and neck)

TWAT_LEGS_PASSING = [         # legs passing each other, arms level
    "......XXXXXXXX......",
    "......XXXXXXXX......",
    "XXXXXXXXXXXXXXXXXXXX",   # arms
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XX....XXXXXXXX....XX",   # both hands down
    "......XXXXXXXX......",
    "......XXXXXXXX......",
    "......XXXXXXXX......",   # hips
    "......XXXXXXXX......",
    "......XXXXXXXX......",
    "......XXXXXXXX......",
    "......XXX..XXX......",   # legs side by side
    "......XXX..XXX......",
    "......XXX..XXX......",
    "......XXX..XXX......",
    "......XXX..XXX......",
    "......XXXX.XXXX.....",   # feet
    "......XXXX.XXXX.....",
]

TWAT_LEGS_OTHER_STRIDE = [    # the opposite stride: other leg forward, other hand up
    "XX....XXXXXXXX......",   # left hand raised
    "XX....XXXXXXXX......",
    "XXXXXXXXXXXXXXXXXXXX",   # arms
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "......XXXXXXXX....XX",   # right hand down
    "......XXXXXXXX......",
    "......XXXXXXXX......",
    "XXXXXXXXXXXXXX......",   # hips, stretched the other way
    "XXXXXXXXXXXXXX......",
    "XXXXXXXXXXXXXX......",
    "XXXXXXXXXXXXXX......",
    "XXX.......XXXX......",   # back leg lifted, front leg down
    "XXX.......XXXX......",
    "XXX.......XXXX......",
    "XXX.......XXXX......",
    "..........XXXXXXXX..",   # front foot
    "..........XXXXXXXX..",
    "..........XXXXXXXX..",
]

# The 4 running frames in order. "+" glues two lists of rows together,
# so TWAT_HEAD + TWAT_LEGS_PASSING = his head on top of the passing legs.
TWAT_RUN_FRAMES = [
    TWAT_PIXELS,                          # 1. stride (his normal pose)
    TWAT_HEAD + TWAT_LEGS_PASSING,        # 2. legs pass
    TWAT_HEAD + TWAT_LEGS_OTHER_STRIDE,   # 3. other stride
    TWAT_HEAD + TWAT_LEGS_PASSING,        # 4. legs pass again
]

# --- Twat's jumping poses ---
# TWAT_PIXELS[:12] = the first 12 rows of his normal picture (ears and head),
# then "+" adds the squashed-down body rows underneath
TWAT_CROUCH = TWAT_PIXELS[:12] + [   # knees bent, squashed down: aiming and landing
    "......XXXXXXXX......",   # short neck
    "......XXXXXXXX......",
    "XXXXXXXXXXXXXXXXXXXX",   # arms
    "XXXXXXXXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXXXXXXXX",
    "XX....XXXXXXXX....XX",   # hands down
    "XX....XXXXXXXX....XX",
    "....XXXXXXXXXXXX....",   # wide hips
    "....XXXXXXXXXXXX....",
    "....XXXXXXXXXXXX....",
    "...XXXX......XXXX...",   # bent knees
    "...XXXX......XXXX...",
    "...XXXX......XXXX...",
    "..XXXXX......XXXXX..",   # feet
    "..XXXXX......XXXXX..",
]

# The going-up and coming-down poses are wider (26 across) to fit his arms
# up beside his head.
TWAT_AIR_TOP = [
    "XX......................XX",   # hands up high
    "XX......................XX",
    "XX.....XXX.......XXX....XX",   # ears
    "XX.....XXX.......XXX....XX",
    "XX.XXXXXXXXXXXXXXXXXXXX.XX",   # head, arms up on both sides
    "XX.XXXXXXXXXXXXXXXXXXXX.XX",
    "XX.XXXXXXXXXXXXXXXXXXXX.XX",
    "XX.XXXXWWXXXXXXXXWWXXXX.XX",   # eyes
    "XX.XXXXXXXXXXXXXXXXXXXX.XX",
    "XX.XXXXXXXXXXXXXXXXXXXX.XX",
    "XX.XXXXXXXXXXXXXXXXXXXX.XX",
    "XX.XXXXXXXXXXXXXXXXXXXX.XX",
    "XX.XXXXXXXXXXXXXXXXXXXX.XX",
    "XX.XXXXXXXXXXXXXXXXXXXX.XX",
    "XXXXXXXXXXXXXXXXXXXXXXXXXX",   # shoulders
    "XXXXXXXXXXXXXXXXXXXXXXXXXX",
    ".........XXXXXXXX.........",   # body
    ".........XXXXXXXX.........",
    ".........XXXXXXXX.........",
    ".........XXXXXXXX.........",
    ".........XXXXXXXX.........",
    ".........XXXXXXXX.........",
    "........XXXXXXXXXX........",   # hips
    "........XXXXXXXXXX........",
    "........XXXXXXXXXX........",
]

# Both air poses share the top half above, and add different legs underneath
TWAT_RISE = TWAT_AIR_TOP + [   # going up: legs together, pointy like a rocket
    ".........XXX..XXX.........",
    ".........XXX..XXX.........",
    ".........XXX..XXX.........",
    ".........XXX..XXX.........",
    ".........XXX..XXX.........",
    ".........XXX..XXX.........",
    ".........XXX..XXX.........",
    "........XXXX..XXXX........",   # feet
    "........XXXX..XXXX........",
]

TWAT_FALL = TWAT_AIR_TOP + [   # coming down: legs flailing apart in a panic
    ".......XXX......XXX.......",
    ".......XXX......XXX.......",
    ".......XXX......XXX.......",
    ".......XXX......XXX.......",
    ".....XXX..........XXX.....",
    ".....XXX..........XXX.....",
    ".....XXX..........XXX.....",
    "....XXX............XXX....",   # feet
    "....XXX............XXX....",
]
