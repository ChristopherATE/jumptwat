"""The level select screen: a grid of level cards (unbuilt levels are locked).
"""

import math     # sin() for bobbing and shaking, ceil() for rounding up
import pygame   # the game library: pictures, text, mouse

# Numbers and colours from the settings file
from content.settings import (
    FONT_DIR,
    WIDTH,
    ORANGE,
    SHADOW,
    BLACK,
    WHITE,
    LEVEL_COUNT,
    LEVEL_COLUMNS,
    LEVEL_CARD_SIZE,
    LEVEL_PREVIEW_SIZE,
    CARD_GREY,
    LOCKED_GREY,
    LOCKED_TEXT,
    HEIGHT,
)
from content.levels import LEVELS   # which levels are built (the rest are locked)
from screens.level import Level     # used to draw a little picture of each level
# Drawing tools from helpers.py
from tools.helpers import make_comic_text, draw_padlock, ease_out_back, set_cursor


class LevelSelect:
    """Pick a level: a grid of cards under the title."""

    def __init__(self, game):
        self.game = game   # remember the main Game so we can switch screens

        # Title at the top, same comic style as the intro
        title_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 84)   # big "Levels"
        self.title = make_comic_text(title_font, "Levels", BLACK, WHITE, 5, 7)

        # Work out where every card goes: LEVEL_COLUMNS across, centred on the screen
        card_w, card_h = LEVEL_CARD_SIZE              # one card's width and height
        gap_x, gap_y = 70, 70                         # space between cards
        rows = math.ceil(LEVEL_COUNT / LEVEL_COLUMNS) # how many rows (ceil = round up)
        grid_w = LEVEL_COLUMNS * card_w + (LEVEL_COLUMNS - 1) * gap_x   # width of all cards in a row
        left = (WIDTH - grid_w) // 2                  # left edge, so the grid is centred
        top = 230                                     # how far down the first row starts
        label_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 26)   # "Level 1" text

        # Each card: (level number, clickable box, picture)
        self.cards = []
        for i in range(LEVEL_COUNT):                  # i = 0, 1, 2... one per card
            row, col = divmod(i, LEVEL_COLUMNS)       # divmod = which row and column it's in
            # The card's box: step right one card+gap per column, down one per row
            rect = pygame.Rect(left + col * (card_w + gap_x), top + row * (card_h + gap_y),
                               card_w, card_h)
            card = self.make_card(i + 1, label_font)   # the card's picture
            self.cards.append((i + 1, rect, card))
        # Safety check: stop with an error if there are too many cards to fit
        assert rows * (card_h + gap_y) + top < HEIGHT, "too many rows to fit on screen"

        self.time = 0.0          # seconds since this screen opened
        self.hovered = None      # unlocked level the mouse is on (None = none)
        self.shakes = {}         # locked level -> when someone clicked it (makes it shake)

    def make_preview(self, number):
        """A small picture of a level, drawn by the level itself."""
        level = Level(self.game, number)                  # build the level (it won't be played)
        full = pygame.Surface((WIDTH, HEIGHT))            # a full-size blank picture
        level.draw_scene(full, preview=True)              # let the level draw itself onto it
        small = pygame.transform.smoothscale(full, LEVEL_PREVIEW_SIZE)   # shrink it down
        pygame.draw.rect(small, BLACK, small.get_rect(), width=2)        # thin black frame
        return small   # hand back the little picture

    def make_card(self, number, font):
        """One card with a black outline and a comic shadow.

        Built levels show their name and a little picture of the level.
        Locked levels are darker with a padlock.
        """
        label = f"Level {number}"        # the card's title, e.g. "Level 2"
        locked = number not in LEVELS    # not built yet = locked
        w, h = LEVEL_CARD_SIZE   # the card's width and height
        shadow = 7               # how far the shadow sticks out
        surf = pygame.Surface((w + shadow, h + shadow), pygame.SRCALPHA)   # see-through picture
        pygame.draw.rect(surf, SHADOW, (shadow, shadow, w, h), border_radius=10)   # shadow
        pygame.draw.rect(surf, BLACK, (0, 0, w, h), border_radius=10)              # outline
        colour = LOCKED_GREY if locked else CARD_GREY   # darker grey if locked
        pygame.draw.rect(surf, colour, (3, 3, w - 6, h - 6), border_radius=8)      # card
        if locked:
            # Label near the top, padlock underneath
            words = font.render(label, True, LOCKED_TEXT)            # faded text
            surf.blit(words, words.get_rect(center=(w // 2, 36)))    # near the top
            draw_padlock(surf, (w // 2, 92))                         # padlock below it
        else:
            # Label near the top, the level's picture underneath
            words = font.render(label, True, BLACK)                  # black text
            surf.blit(words, words.get_rect(center=(w // 2, 22)))    # near the top
            preview = self.make_preview(number)                      # little picture of the level
            surf.blit(preview, preview.get_rect(midbottom=(w // 2, h - 7)))   # near the bottom
        return surf   # hand back the finished card

    def card_at(self, pos):
        """Which level's card is at this spot? None if it's not on a card."""
        for level, rect, _ in self.cards:     # check every card (_ = the picture, not needed)
            if rect.collidepoint(pos):        # is the spot inside this card?
                return level                  # yes: this level
        return None                           # not on any card

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:   # left click
            level = self.card_at(event.pos)      # which card was clicked?
            if level in LEVELS:                  # a built level?
                self.game.play_level(level)      # play it
            elif level is not None:              # a locked card?
                self.shakes[level] = self.time   # locked: rattle the padlock at them
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.show_menu()                # Esc = back to the main menu

    def update(self, dt):
        self.time += dt   # move our clock forward

        # Pointing-hand cursor over an unlocked card, normal arrow elsewhere
        hovered = self.card_at(pygame.mouse.get_pos())   # which card is the mouse on?
        if hovered not in LEVELS:                        # locked (or no card)?
            hovered = None                               # then it doesn't count
        # Only change the cursor when going from "no card" to "card" or back
        if (hovered is None) != (self.hovered is None):
            set_cursor(pygame.SYSTEM_CURSOR_ARROW if hovered is None else pygame.SYSTEM_CURSOR_HAND)
        self.hovered = hovered   # remember for next frame

    def draw(self, screen):
        screen.fill(ORANGE)   # orange background

        # --- Title, gently bobbing ---
        bob = math.sin(self.time * 2) * 3                     # float up and down 3 pixels
        tilt = math.sin(self.time * 1.3) * 1.5                # lean up to 1.5 degrees each way
        title = pygame.transform.rotate(self.title, tilt)     # turn it
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 100 + bob)))   # centred at the top

        # --- Cards: they boing in one after another, and wiggle when you point at them ---
        for i, (level, rect, img) in enumerate(self.cards):
            appear = self.time - i * 0.07          # each card starts a little later
            if appear <= 0:
                continue                           # this card's turn hasn't come yet
            size = ease_out_back(min(1.0, appear / 0.3))   # boing in over 0.3 seconds
            tilt = 0                               # no tilt normally
            if level == self.hovered:              # mouse on this card?
                size *= 1.08                       # 8% bigger
                tilt = math.sin(self.time * 10) * 3   # wiggle up to 3 degrees
            # Locked card that was just clicked: shake side to side, calming down
            shake_x = 0
            since_click = self.time - self.shakes.get(level, -99)   # -99 = never clicked
            if since_click < 0.4:                  # shake for 0.4 seconds
                # fast sin() wobble, getting smaller (1 - ...) as time goes on
                shake_x = math.sin(since_click * 60) * 10 * (1 - since_click / 0.4)
            pic = pygame.transform.rotozoom(img, tilt, max(size, 0.05))   # turn and resize
            screen.blit(pic, pic.get_rect(center=(rect.centerx + shake_x, rect.centery)))
