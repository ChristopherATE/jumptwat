"""The intro screen: meet Twat (that's you), who immediately starts roasting you.
"""

import math     # sin() for bobbing and hopping
import random   # shuffles the insults and shakes the screen
import pygame   # the game library: pictures, text, keyboard

# Numbers and colours from the settings file
from content.settings import (
    FONT_DIR,
    WIDTH,
    ORANGE,
    BLACK,
    WHITE,
    TWAT_PIXEL_SIZE,
    TWAT_FEET,
    TYPE_SPEED,
    INSULT_PAUSE,
    HEIGHT,
)
from content.art import TWAT_PIXELS     # Twat's letter grid
from content.words import INSULTS       # the things Twat says to you
# Drawing tools from helpers.py
from tools.helpers import make_creature_surface, make_speech_bubble, make_comic_text, ease_out_back


class Intro:
    """After PLAY!: meet Twat (that's you), who immediately starts roasting you."""

    # When each thing happens, in seconds after the screen opens
    LINE_TIMES = (0.6, 1.4, 2.2)   # "This is u!", "And ur name is", "Twat!"
    TALK_START = 3.2               # Twat starts insulting you
    HINT_START = 3.2               # "Press Enter" appears

    def __init__(self, game):
        self.game = game   # remember the main Game so we can switch screens
        self.twat = make_creature_surface(TWAT_PIXELS, TWAT_PIXEL_SIZE)   # Twat's picture

        # The three lines of text, in the same comic style as the menu title
        text_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 60)   # normal lines
        name_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 84)   # bigger for "Twat!"
        # Each line: (picture, where its left-middle goes, when it appears)
        self.lines = [
            (make_comic_text(text_font, "This is u!", BLACK, WHITE, 4, 6), (110, 135), self.LINE_TIMES[0]),
            (make_comic_text(text_font, "And ur name is", BLACK, WHITE, 4, 6), (40, 255), self.LINE_TIMES[1]),
            (make_comic_text(name_font, "Twat!", BLACK, WHITE, 5, 7), (40, 355), self.LINE_TIMES[2]),
        ]

        # The small "Press Enter" text at the bottom: white letters, black outline
        hint_font = pygame.font.Font(FONT_DIR / "PlaywriteFRTrad-Regular.ttf", 20)
        self.hint = make_comic_text(hint_font, "Press Enter to start (if u can handle it)",
                                    WHITE, BLACK, 2, 3)

        # Insults: the first one stays first, the rest get shuffled
        self.bubble_font = pygame.font.Font(FONT_DIR / "PlaywriteFRTrad-Regular.ttf", 22)
        # INSULTS[:1] = just the first one; random.sample(...) = the rest in a random order
        self.insults = INSULTS[:1] + random.sample(INSULTS[1:], len(INSULTS) - 1)
        self.insult_index = 0                # which insult Twat is on
        self.insult_start = self.TALK_START  # when the current insult started
        self.bubble_key = None               # what the saved bubble picture shows
        self.bubble_img = None               # the saved bubble picture (made later)

        self.time = 0.0   # seconds since this screen opened

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:   # a key was pressed
            # Enter only works once everything has been said (no skipping the roast)
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.time > self.HINT_START:
                self.game.show_levels()    # go to the level select
            elif event.key == pygame.K_ESCAPE:
                self.game.show_menu()      # Esc = back to the main menu

    def update(self, dt):
        self.time += dt   # move our clock forward
        # When an insult is fully typed out and has sat there a while, start the next one
        text = self.insults[self.insult_index]                       # the current insult
        finished_at = self.insult_start + len(text) / TYPE_SPEED     # when typing finishes
        if self.time > finished_at + INSULT_PAUSE:                   # typed AND waited?
            # Next insult. % len(...) wraps back to 0 after the last one, so it loops forever
            self.insult_index = (self.insult_index + 1) % len(self.insults)
            self.insult_start = self.time                            # it starts now

    def is_talking(self):
        """True while Twat is still typing out an insult."""
        text = self.insults[self.insult_index]
        # Talking = the insult has started, but not all its letters are out yet
        return 0 <= self.time - self.insult_start < len(text) / TYPE_SPEED

    def draw(self, screen):
        screen.fill(ORANGE)   # orange background (also wipes the last frame)

        # Screen shake for a moment when "Twat!" slams down
        shake_x = shake_y = 0   # no shake normally
        if 0 < self.time - self.LINE_TIMES[2] < 0.25:   # the first quarter second after "Twat!"
            shake_x = random.randint(-7, 7)   # jiggle left/right by up to 7 pixels
            shake_y = random.randint(-7, 7)   # jiggle up/down by up to 7 pixels

        self.draw_twat(screen, shake_x, shake_y)

        # --- The three lines of text, each slamming in with a boing ---
        for i, (img, (x, y), start) in enumerate(self.lines):
            if self.time < start:
                continue   # not its turn yet
            p = min(1.0, (self.time - start) / 0.3)   # 0 -> 1 over 0.3 seconds
            size = ease_out_back(p)                   # boing in
            bob = math.sin(self.time * 2 + i) * 3     # gentle float once it's there
            tilt = math.sin(self.time * 1.5 + i) * 1.5   # gentle lean, up to 1.5 degrees
            final = img.get_rect(midleft=(x, y))      # where the line ends up
            scaled = pygame.transform.rotozoom(img, tilt, max(size, 0.05))   # turn and resize it
            # Stamp it centred on its final spot, plus the bob and any shake
            screen.blit(scaled, scaled.get_rect(center=(final.centerx + shake_x,
                                                        final.centery + bob + shake_y)))

        # --- Twat's speech bubble ---
        if self.time >= self.insult_start:   # only once he's started talking
            self.draw_bubble(screen)

        # --- Blinking "Press Enter" hint at the bottom ---
        # int(time * 2) counts half-seconds; % 2 == 0 is true every other one = blinking
        if self.time > self.HINT_START and int(self.time * 2) % 2 == 0:
            screen.blit(self.hint, self.hint.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20)))

    def draw_twat(self, screen, shake_x, shake_y):
        """Twat drops in from the sky, then bounces on the spot (faster while talking)."""
        # Drop in during the first half second, with a little bounce on landing
        p = min(1.0, self.time / 0.5)            # 0 -> 1 over half a second
        drop = (1 - ease_out_back(p)) * -600     # starts 600 pixels up, lands at 0

        # Squash and stretch: quick hops while talking, slow breathing otherwise
        speed = 14 if self.is_talking() else 3   # how fast he bounces
        hop = abs(math.sin(self.time * speed))   # 0 = down, 1 = up
        sx = 1 + (1 - hop) * 0.05                # a bit wider when down
        sy = 1 - (1 - hop) * 0.05                # a bit shorter when down
        lift = hop * (8 if self.is_talking() else 3)   # how many pixels he rises

        # Plain scale (not smoothscale) keeps the pixel art sharp instead of blurry
        w, h = self.twat.get_size()                                        # normal size
        img = pygame.transform.scale(self.twat, (int(w * sx), int(h * sy)))   # squashed size
        feet_x, feet_y = TWAT_FEET                                         # where he stands
        # Stamp him with his feet (midbottom) on the spot, plus drop, hop and shake
        screen.blit(img, img.get_rect(midbottom=(feet_x + shake_x, feet_y + drop - lift + shake_y)))

    def draw_bubble(self, screen):
        """The insult bubble pops out next to Twat's head and types itself out."""
        text = self.insults[self.insult_index]           # the current insult
        elapsed = self.time - self.insult_start          # seconds since it started
        letters = min(len(text), int(elapsed * TYPE_SPEED))   # how many letters to show

        # Only rebuild the bubble picture when a new letter appears
        key = (self.insult_index, letters)    # describes what the bubble should show
        if key != self.bubble_key:            # changed since last time?
            # text[:letters] = only the first few letters (the typewriter effect)
            self.bubble_img = make_speech_bubble(text, self.bubble_font, text[:letters])
            self.bubble_key = key             # remember what the saved picture shows

        # Pop in: grow from nothing, with a boing
        size = ease_out_back(min(1.0, elapsed / 0.25))
        img = pygame.transform.rotozoom(self.bubble_img, 0, max(size, 0.05))
        # The tail points at the right side of Twat's head
        tip = (TWAT_FEET[0] + 110, TWAT_FEET[1] - 300)
        screen.blit(img, img.get_rect(bottomleft=tip))   # tail tip pinned at that spot
