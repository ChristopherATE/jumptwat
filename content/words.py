"""Everything the game says to the player. Add your own lines!

"\n" inside a line starts a new line in a speech bubble.
"""


# Text goes inside quotes "like this". A [ ] list holds several lines,
# separated by commas. The game picks from these lists at random.

# When PLAY! vanishes, one creature says this in a speech bubble
BUBBLE_TEXT = "Try the Enter button!"

# Comic "POW!" bursts that pop up where PLAY! was when it dodges you
TAUNTS = ["NOPE!", "MISSED!", "TOO SLOW!", "HA!", "NICE TRY!", "LOL"]

# What Twat says when you miss a jump and land back where you started ("\n" = new line).
# Every 5th miss he says something about how many times you've missed instead.
MISS_ROASTS = [
    "The hole was\nRIGHT THERE.",
    "Skill issue.",
    "Wow. Just wow.",
    "Have you tried\nbeing good?",
    "Bro aimed at\nthe wall.",
    "My grandma jumps\nbetter than that.",
    "That was\nembarrassing.",
    "Again? Really?",
    "I felt that one.\nOw.",
]

# What Twat says after he dies on spikes and comes back at the start ("\n" = new line)
DEATH_ROASTS = [
    "Spikes hurt.\nWho knew?",
    "You saw it.\nYou still did it.",
    "That spike didn't\neven move. Oh wait.",
    "Pointy thing BAD.",
    "Respawning your\ndignity... failed.",
    "Ow. My everything.",
]

# What Twat says to the player on the intro screen ("\n" = new line).
# The first one always comes first; the rest come in a random order, forever.
INSULTS = [
    "Took you long enough\nto find Enter.",
    "Ew. Out of everyone,\nI got stuck with YOU?",
    "I've seen potatoes with\nfaster reflexes.",
    "Don't worry. I already\nexpect you to fail.",
    "Your keyboard deserves\na better owner.",
    "Is that your best?\nOh no. It is.",
    "Blink twice if you've\nnever played a game.",
]
