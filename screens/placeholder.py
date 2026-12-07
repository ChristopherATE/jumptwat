"""Stand-in screen for levels that haven't been built yet.
"""

import pygame   # the game library: text, keyboard

# Settings we need: where the fonts are, the screen size and colours
from content.settings import FONT_DIR, WIDTH, ORANGE, BLACK, HEIGHT


class GamePlaceholder:
    """Stand-in screen until we build the actual levels."""

    def __init__(self, game, level):
        self.game = game     # remember the main Game so we can switch screens
        self.level = level   # which level number was picked
        # Load the font (the number is the text size)
        self.font = pygame.font.Font(FONT_DIR / "PlaywriteFRTrad-Regular.ttf", 32)

    def handle_event(self, event):
        # Esc goes back to the level select
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.show_levels()

    def update(self, dt):
        pass   # nothing moves here yet

    def draw(self, screen):
        screen.fill(ORANGE)   # orange background
        # f"..." puts the level number into the text, e.g. "Level 5 goes here!"
        text = self.font.render(f"Level {self.level} goes here! (Esc = back)", True, BLACK)
        # Stamp the text in the middle of the screen (// = divide and round down)
        screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
