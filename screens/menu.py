"""The main menu: the title, the wobbling creatures and the PLAY! button that runs away.
"""

import math     # sin() for wobbling, dist() for distances
import random   # picks random spots and random taunts
import pygame   # the game library: pictures, text, mouse, keyboard

# Numbers and colours from the settings file
from content.settings import (
    FONT_DIR,
    WIDTH,
    ORANGE,
    BLACK,
    WHITE,
    PIXEL_SIZE,
    MENU_CREATURES,
    PLAY_FONT_SIZE,
    PLAY_DODGES,
    BUBBLE_TIP,
    BURST_LIFE,
    HEIGHT,
)
from content.art import CREATURE_PIXELS            # the little guy's letter grid
from content.words import BUBBLE_TEXT, TAUNTS      # "Try the Enter button!" and the NOPE!s
# Drawing tools from helpers.py
from tools.helpers import (
    make_creature_surface,
    make_speech_bubble,
    make_comic_text,
    make_burst,
    squash,
    ease_out_back,
    set_cursor,
)


class Menu:
    """The title screen with the creatures and the PLAY! button."""

    def __init__(self, game):
        # Runs once when the menu is first created: load and prepare everything
        self.game = game   # remember the main Game so we can tell it to switch screens

        # Build the creature picture once (no need to rebuild it every frame)
        self.creature = make_creature_surface(CREATURE_PIXELS, PIXEL_SIZE)

        # Load the fonts from the fonts folder (the number is the text size)
        self.title_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 120)
        self.play_font = pygame.font.Font(FONT_DIR / "PlaywriteFRTrad-Regular.ttf", PLAY_FONT_SIZE)

        # Turn the title words into a comic-style picture:
        # black letters, thick white outline, dark-orange shadow
        self.title = make_comic_text(self.title_font, "Jump Twat", BLACK, WHITE, 6, 8)
        # Where the title sits: centred left-to-right (WIDTH // 2), 207 pixels down
        self.title_rect = self.title.get_rect(center=(WIDTH // 2, 207))

        # PLAY! in the same comic style: white letters, black outline
        self.play_img = make_comic_text(self.play_font, "PLAY!", WHITE, BLACK, 3, 4)

        # The speech bubble picture, built once
        bubble_font = pygame.font.Font(FONT_DIR / "PlaywriteFRTrad-Regular.ttf", 22)
        self.bubble = make_speech_bubble(BUBBLE_TEXT, bubble_font)

        # One ready-made burst picture per taunt (plus "POOF!" for when it vanishes)
        burst_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 28)
        # {word: picture for word in ...} builds a lookup: give it a word, get its picture
        self.burst_imgs = {word: make_burst(word, burst_font) for word in TAUNTS + ["POOF!"]}

        self.time = 0.0            # seconds since the menu started (drives the wobbling)
        self.was_hovered = False   # was the mouse on PLAY! last frame?
        self.reset()               # set up PLAY! in its starting spot

    def reset(self):
        """Put PLAY! back where it started, with all its dodges."""
        # An invisible box around PLAY!; clicking inside it starts the game
        self.play_rect = self.play_img.get_rect()   # same size as the PLAY! picture
        self.play_rect.center = (WIDTH // 2, 512)   # centred left-to-right, lower down
        self.dodges_left = PLAY_DODGES   # runs away this many more times
        self.play_gone = False           # True once PLAY! has vanished
        self.gone_time = 0.0             # when it vanished (for the bubble pop)
        self.intro_time = self.time      # when the title starts slamming in
        self.play_pop_time = self.time   # when PLAY! last popped into place
        self.bursts = []                 # comic bursts on screen: (word, x, y, start time)

    def add_burst(self, word):
        """Put a comic burst where PLAY! is right now."""
        x, y = self.play_rect.center                 # the middle of PLAY!
        self.bursts.append((word, x, y, self.time))  # add it to the list of bursts

    def move_play_button(self):
        """Teleport PLAY! to a random spot: far from the mouse, off the title and creatures."""
        mouse = pygame.mouse.get_pos()   # where the mouse is right now
        # Some extra room around the title, because it bobs and squishes
        title_zone = self.title_rect.inflate(40, 40)
        for _ in range(200):   # try up to 200 random spots, keep the first good one
            x = random.randint(100, WIDTH - 100)   # random spot left-to-right
            y = random.randint(60, HEIGHT - 60)    # random spot top-to-bottom
            far_from_mouse = math.dist((x, y), mouse) > 300   # at least 300 pixels away?
            # all(...) = True only if it's far from EVERY creature
            far_from_creatures = all(math.dist((x, y), (cx, cy)) > 140
                                     for cx, cy, _ in MENU_CREATURES)
            new_rect = self.play_rect.copy()   # a copy of PLAY!'s box...
            new_rect.center = (x, y)           # ...moved to the new spot
            # colliderect = do the two boxes overlap?
            if far_from_mouse and far_from_creatures and not new_rect.colliderect(title_zone):
                self.play_rect = new_rect      # good spot: move PLAY! there
                return                         # and stop looking

    def handle_event(self, event):
        # Left mouse click (button 1) inside the PLAY! box -> start the game
        # (good luck catching it)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # collidepoint = is this point inside the box?
            if not self.play_gone and self.play_rect.collidepoint(event.pos):
                self.game.start_game()
        # Enter always works, even before PLAY! vanishes (the creature only tells you later)
        # (K_RETURN = the big Enter key, K_KP_ENTER = the Enter on the number pad)
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.game.start_game()

    def update(self, dt):
        # dt = seconds since the last frame (about 0.016 at 60 FPS)
        self.time += dt   # add it to our clock

        # The moment the mouse touches PLAY!, it runs away.
        # When it runs out of dodges, it vanishes completely.
        if not self.play_gone and self.play_rect.collidepoint(pygame.mouse.get_pos()):
            self.dodges_left -= 1                       # one dodge used up
            if self.dodges_left > 0:                    # still has dodges left?
                self.add_burst(random.choice(TAUNTS))   # taunt them where it was
                self.move_play_button()                 # jump somewhere else
                self.play_pop_time = self.time          # make it boing in at the new spot
            else:                                       # no dodges left:
                self.add_burst("POOF!")                 # one last burst
                self.play_gone = True                   # PLAY! is gone for good
                self.gone_time = self.time              # remember when (for the bubble)

        # Throw away bursts that have finished
        # (keep only the bursts younger than BURST_LIFE; b[3] is a burst's start time)
        self.bursts = [b for b in self.bursts if self.time - b[3] < BURST_LIFE]

    def draw(self, screen):
        # Paint the whole background orange (this also wipes the last frame)
        screen.fill(ORANGE)

        # --- Creatures ---
        for i, (x, y, tilt) in enumerate(MENU_CREATURES):   # i = 0, 1, 2... for each creature
            # sin() swings smoothly between -1 and 1, so wobble goes -5 to +5 degrees.
            # "i * 1.3" gives each creature a different timing so they don't move together.
            wobble = math.sin(self.time * 2 + i * 1.3) * 5
            img = pygame.transform.rotate(self.creature, tilt + wobble)   # turn the picture
            # blit = "stamp this picture onto the screen", centred on (x, y)
            screen.blit(img, img.get_rect(center=(x, y)))

        # --- Title ---
        self.draw_title(screen)

        # --- PLAY! button (or the speech bubble, once it's gone) ---
        hovered = False   # is the mouse on PLAY!? (assume not)
        if self.play_gone:
            # Pop the bubble in: grow from tiny to full size in 0.2 seconds
            grow = min(1.0, (self.time - self.gone_time) / 0.2)
            # rotozoom(picture, angle, size): size 1 = normal (never below 0.05)
            bubble = pygame.transform.rotozoom(self.bubble, 0, max(grow, 0.05))
            # Keep the tail tip pinned next to the creature while it grows
            screen.blit(bubble, bubble.get_rect(bottomleft=BUBBLE_TIP))
        else:
            # Is the mouse pointer inside the PLAY! box right now?
            hovered = self.play_rect.collidepoint(pygame.mouse.get_pos())
            self.draw_play(screen, hovered)

        # --- Comic bursts (drawn last so they sit on top of everything) ---
        for word, x, y, start in self.bursts:
            age = (self.time - start) / BURST_LIFE   # 0 = just appeared, 1 = finished
            if age < 0.3:
                size = ease_out_back(age / 0.3)        # boing in
            elif age < 0.75:
                size = 1.0                             # hang around
            else:
                size = 1 - (age - 0.75) / 0.25         # shrink away
            tilt = -12 if len(word) % 2 else 12        # each word leans one way
            img = pygame.transform.rotozoom(self.burst_imgs[word], tilt, max(size, 0.05))
            screen.blit(img, img.get_rect(center=(x, y)))   # stamp it on the screen

        # Swap to a pointing-hand cursor over PLAY!, normal arrow elsewhere.
        # Only change it when hovering starts/stops, not every single frame.
        if hovered != self.was_hovered:
            set_cursor(pygame.SYSTEM_CURSOR_HAND if hovered else pygame.SYSTEM_CURSOR_ARROW)
            self.was_hovered = hovered   # remember for next frame

    def draw_title(self, screen):
        """The title slams down from the sky, squishes like jelly, then bobs gently."""
        t = self.time - self.intro_time   # seconds since the slam started
        x, y = self.title_rect.center     # where the title normally sits

        if t < 0.35:
            # 1. Falling: starts huge and high up, shrinks down onto its spot
            p = t / 0.35                     # how far through the fall: 0 = start, 1 = landed
            scale = 1 + 1.5 * (1 - p) ** 2   # 2.5x size at the start, normal size when landed
            sx = sy = scale                  # same stretch for width and height
            y -= (1 - p) * 250               # starts 250 pixels higher up
        else:
            # 2. Landed: squash flat-and-wide, then tall-and-thin, wobbling less and less
            since_landing = t - 0.35
            # sin() makes it wobble; exp(-...) makes the wobble die down over time
            jelly = math.sin(since_landing * 18) * math.exp(-since_landing * 4) * 0.25
            # 3. Forever after: a gentle breathing squash
            breathe = math.sin(self.time * 2.5) * 0.02
            sx = 1 + jelly + breathe   # wider...
            sy = 1 - jelly - breathe   # ...means shorter (like squishing jelly)

        # A slow side-to-side tilt and a little up-and-down bob
        tilt = math.sin(self.time * 1.3) * 2   # leans up to 2 degrees each way
        y += math.sin(self.time * 2) * 5       # floats up to 5 pixels up and down

        # Squash it, then turn it, then stamp it centred on (x, y)
        img = pygame.transform.rotate(squash(self.title, sx, sy), tilt)
        screen.blit(img, img.get_rect(center=(x, y)))

    def draw_play(self, screen, hovered):
        """PLAY! bounces like a rubber ball and boings in after every teleport."""
        # Boing in after a teleport: grows from nothing, overshoots, settles
        pop = min(1.0, (self.time - self.play_pop_time) / 0.3)   # 0 -> 1 over 0.3 seconds
        size = ease_out_back(pop)

        # Bouncy squash and stretch, like it's hopping on the spot
        bounce = abs(math.sin(self.time * 5))    # 0 = on the ground, 1 = in the air
        sx = size * (1 + (1 - bounce) * 0.12)    # wider when it lands
        sy = size * (1 - (1 - bounce) * 0.12)    # flatter when it lands
        x, y = self.play_rect.center             # where PLAY! sits
        y -= bounce * 8                          # hop up a little

        angle = 0   # no tilt normally
        if hovered:
            # Rock back and forth quickly, and make it 15% bigger
            angle = math.sin(self.time * 10) * 4
            sx *= 1.15   # *= means "multiply by and keep the result"
            sy *= 1.15

        # Squash it (never smaller than 0.05), turn it, then stamp it
        img = pygame.transform.rotate(squash(self.play_img, max(sx, 0.05), max(sy, 0.05)), angle)
        screen.blit(img, img.get_rect(center=(x, y)))
