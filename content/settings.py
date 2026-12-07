"""Settings: numbers and colours used all over the game.

Change them here and they change everywhere.
"""

from pathlib import Path   # helps build file paths that work on any computer


# ---------------------------------------------------------------------------
# Files and window
# ---------------------------------------------------------------------------
# Where the fonts live: jumptwat/assets/fonts
# Path(__file__).parent is the "content" folder this file is in;
# .parent again goes up one level to the main "jumptwat" folder.
FONT_DIR = Path(__file__).parent.parent / "assets" / "fonts"

WIDTH, HEIGHT = 1280, 720   # window size in pixels (width, height)

FPS = 60                    # frames per second: how many times a second we redraw

# ---------------------------------------------------------------------------
# Colours are (Red, Green, Blue), each from 0 to 255
# ---------------------------------------------------------------------------
ORANGE = (240, 150, 92)     # the background colour of every screen

SHADOW = (170, 90, 45)      # darker orange for the comic drop shadows

BLACK = (0, 0, 0)           # all three at 0 = no light = black

WHITE = (255, 255, 255)     # all three at full = white

# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------
PIXEL_SIZE = 7   # how big each square is on screen, in pixels (bigger = bigger guy)

# Where each creature sits on the menu: (x, y, tilt in degrees)
#   x = how far from the left edge, y = how far from the top edge
#   tilt: positive turns him anticlockwise, negative turns him clockwise
MENU_CREATURES = [
    (120, 165, -25),    # top left
    (310, 370, 40),     # middle left
    (1090, 130, 40),    # top right
    (160, 615, -25),    # bottom left
    (1090, 585, 40),    # bottom right
]

# The annoying PLAY! button
PLAY_FONT_SIZE = 32       # text size of PLAY! (it used to be 64)

PLAY_DODGES = 7           # how many times it runs away before it vanishes for good

BUBBLE_TIP = (245, 560)   # where the bubble's pointy tail touches (next to the bottom-left guy)

BURST_LIFE = 0.6          # how many seconds each burst stays on screen

# ---------------------------------------------------------------------------
# Twat's animations
# ---------------------------------------------------------------------------
RUN_FPS = 12              # running frames per second (higher = faster legs)

LANDING_SQUASH = 0.12     # seconds Twat stays crouched after landing

# ---------------------------------------------------------------------------
# Intro screen
# ---------------------------------------------------------------------------
TWAT_PIXEL_SIZE = 10      # Twat is drawn bigger than the menu guys

TWAT_FEET = (690, 580)    # where Twat's feet stand on the intro screen

TYPE_SPEED = 30           # letters per second when Twat is talking

INSULT_PAUSE = 2.5        # seconds to wait after an insult before the next one

# ---------------------------------------------------------------------------
# Level select screen
# ---------------------------------------------------------------------------
LEVEL_COUNT = 8               # how many level cards to show

LEVEL_COLUMNS = 4             # cards per row

LEVEL_CARD_SIZE = (220, 145)  # size of each card (width, height)

LEVEL_PREVIEW_SIZE = (176, 99)  # size of the little level picture on each card

CARD_GREY = (203, 208, 215)   # card colour

LOCKED_GREY = (140, 145, 152) # locked card colour (darker)

LOCKED_TEXT = (60, 60, 65)    # locked card label colour (faded)

# ---------------------------------------------------------------------------
# Playing a level
# ---------------------------------------------------------------------------
GROUND_Y = 594            # how far down the black ground starts

PLAYER_PIXEL_SIZE = 3     # Twat is small in the levels

PLAYER_SPEED = 320        # walking speed, pixels per second

GRAVITY = 2200            # how hard he falls (pixels per second, every second)

PLAYER_HITBOX = (44, 100) # the part of Twat that bumps into walls (width, height)

DOOR_SIZE = (91, 122)     # the exit door (width, height)

# The POWER arrow you drag to aim a jump
ARROW_MIN = 90            # shortest the arrow can be (weakest jump)

ARROW_MAX = 280           # longest the arrow can be (strongest jump)

POWER_SCALE = 5.5         # jump speed = arrow length x this

CANCEL_RADIUS = 60        # drag back within this distance of Twat to cancel a jump

HOLE_SLIDE_SPEED = 3000   # how fast a sneaky hole slides away (pixels per second)

SPIKE_GROW_SPEED = 2500   # how fast a sneaky spike shoots up (pixels per second)

# How close Twat gets to a sneaky spike before it shoots up (pixels). Smaller =
# later = more "I made it... NO". Below about 60 it starts missing him.
SPIKE_TRIGGER_DISTANCE = 80

DEATH_PAUSE = 0.8         # seconds Twat stays dead before he comes back at the start
