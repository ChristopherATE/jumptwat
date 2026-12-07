"""The level designs. Add a new entry here and its card unlocks on the level select.
"""

from content.settings import GROUND_Y   # where the ground starts (walls stand on it)


# Every level that's been built so far. Levels not listed here show a placeholder.
#   hint       = the big text at the top
#   sub_hint   = smaller text under it (optional)
#   jump_arrow = True if this level has the POWER arrow for jumping
#   start_x    = where Twat starts (left to right)
#   door_x     = where the door's left edge is
#   walls      = solid black blocks: (left, top, width, height)
#   moving_gap = a wall whose hole slides up and down (optional, see level 3)
#   spikes     = pointy kill blocks on the ground (optional, see level 4)
#   hint_x     = where the middle of the hint text goes, left to right (optional)
#   win_text   = what pops up when you reach the door
#
# A { } is a "dictionary": a list of labels ("hint") with a value for each.
LEVELS = {
    # --- Level 1: just walking ---
    1: {
        "hint": "A and D to move!",       # big text at the top
        "jump_arrow": False,              # no jumping yet
        "start_x": 62,                    # Twat starts near the left edge
        "door_x": 1064,                   # door near the right edge
        "walls": [],                      # no walls: [] means an empty list
        "win_text": "WOW. U WALKED.",     # what pops up when you win
    },
    # --- Level 2: jumping through a hole in a wall ---
    2: {
        "hint": "JUMPING!",                                   # big text at the top
        "sub_hint": "Click and drag to aim, let go to jump",  # small help text under it
        "jump_arrow": True,                                   # the POWER arrow is on
        "start_x": 62,                                        # Twat starts near the left edge
        "door_x": 1066,                                       # door near the right edge
        "walls": [
            (789, -2000, 77, 2240),          # top half of the wall (goes way up, no flying over)
            (789, 410, 77, GROUND_Y - 410),  # bottom half; the gap is between y=240 and y=410
        ],
        "win_text": "A WHOLE JUMP. WOW.",                     # what pops up when you win
    },
    # --- Level 3: the hole moves at the last second (rage bait!) ---
    3: {
        "hint": "Now your on\nyour own :D",   # two lines ("\n" = new line)
        "hint_x": 430,                        # put the text a bit further left
        "jump_arrow": True,                   # the POWER arrow is on
        "start_x": 62,                        # Twat starts near the left edge
        "door_x": 1066,                       # door near the right edge
        "walls": [],                          # no normal walls: the moving one is below
        # The wall with a hole that sits still... then jumps away at the last
        # second, right before you'd make it through (rage bait!)
        "moving_gap": {
            "x": 789, "width": 77,  # where the wall is and how thick
            "size": 170,            # how tall the hole is
            "start_top": 240,       # where the top of the hole starts (same as level 2)
            "highest": 90,          # where the top of the hole jumps to (and stays)
            "dodges": 1,            # how many times it dodges
        },
        "win_text": "LUCKY.",                 # what pops up when you win
    },
    # --- Level 4: spikes, and one of them grows when you jump at it (rage bait!) ---
    4: {
        "hint": "good luck man!",             # big text at the top
        "hint_x": 430,                        # put the text a bit further left
        "jump_arrow": True,                   # the POWER arrow is on
        "start_x": 62,                        # Twat starts near the left edge
        "door_x": 1061,                       # door near the right edge
        "walls": [],                          # no walls in this level
        # Spikes kill you if you touch them. Each one:
        #   x        = where its point is (left to right)
        #   width    = how wide its bottom is
        #   height   = how tall it is
        #   grows_to = (optional) shoots up to this height when you jump at it
        "spikes": [
            {"x": 584, "width": 57, "height": 91},                     # normal spike
            {"x": 954, "width": 57, "height": 91, "grows_to": 360},    # the sneaky one
        ],
        "win_text": "HOW?!",                  # what pops up when you win
    },
}
