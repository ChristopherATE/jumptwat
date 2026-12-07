"""Game: opens the window, keeps track of which screen is showing,
and runs the main loop that keeps everything going.

Every screen ("scene") has the same three jobs, called by the main loop each frame:
  handle_event() - react to clicks and key presses
  update()       - move things / change things over time
  draw()         - paint everything onto the screen
"""

import sys      # lets us close the program cleanly with sys.exit()
import pygame   # the game library: windows, drawing, keyboard, mouse

from content.settings import WIDTH, FPS, HEIGHT    # window size and frame rate
from content.levels import LEVELS                  # which levels have been built
from tools.helpers import set_cursor               # changes the mouse pointer
from screens.menu import Menu                      # the main menu screen
from screens.intro import Intro                    # the "This is u!" screen
from screens.level_select import LevelSelect       # the level cards screen
from screens.level import Level                    # playing a level
from screens.placeholder import GamePlaceholder    # stand-in for unbuilt levels


class Game:
    def __init__(self):
        pygame.init()                                        # start up pygame
        pygame.display.set_caption("Jump Twat")              # text in the window's title bar
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))  # open the window
        self.clock = pygame.time.Clock()                     # used to keep a steady speed
        self.menu = Menu(self)                               # build the menu once and keep it
        self.scene = self.menu                               # the scene showing right now

    # --- Switching screens: the screens call these to move to another screen ---
    def start_game(self):
        # Put the normal cursor back, then show the intro where you meet Twat
        set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        self.menu.was_hovered = False          # the menu forgets the mouse was on PLAY!
        self.scene = Intro(self)               # switch to a brand new intro screen

    def show_levels(self):
        # After the intro (or leaving a level): pick a level
        set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        self.scene = LevelSelect(self)         # switch to a fresh level select screen

    def play_level(self, level):
        set_cursor(pygame.SYSTEM_CURSOR_ARROW)         # normal mouse pointer
        if level in LEVELS:                            # is this level in levels.py?
            self.scene = Level(self, level)            # a level that's been built
        else:
            self.scene = GamePlaceholder(self, level)  # not built yet

    def show_menu(self):
        # Coming back to the menu? PLAY! returns with all its dodges. Enjoy.
        self.menu.reset()          # put PLAY! back in the middle
        self.scene = self.menu     # switch back to the menu we built at the start

    def run(self):
        # The main loop: runs about 60 times a second until the window is closed
        while True:
            # Wait so we don't go faster than FPS; dt = seconds since last frame
            dt = self.clock.tick(FPS) / 1000   # tick() gives milliseconds; /1000 = seconds

            # 1. Handle input: every click, key press, etc. since the last frame
            for event in pygame.event.get():
                if event.type == pygame.QUIT:   # the window's close button
                    pygame.quit()               # shut pygame down
                    sys.exit()                  # and close the program
                self.scene.handle_event(event)  # let the current screen react to it

            # 2. Update: move things along
            self.scene.update(dt)

            # 3. Draw: paint the new frame, then show it on screen
            self.scene.draw(self.screen)
            pygame.display.flip()   # flip = show the finished picture in the window
