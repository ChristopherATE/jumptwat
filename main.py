"""Jump Twat - start here!

Run this file to start the game:  python3 main.py

How the files are organised:

  main.py              - this file: starts the game
  game.py              - the window, the main loop, switching between screens

  content/             - the stuff you edit to change the game
    levels.py          - the level designs (add one here to unlock its card)
    words.py           - everything the game says (taunts, insults, roasts)
    art.py             - the pixel art for Twat and friends
    settings.py        - numbers and colours (sizes, speeds, gravity...)

  screens/             - one file for each screen of the game
    menu.py            - the main menu with the runaway PLAY! button
    intro.py           - the intro where you meet Twat
    level_select.py    - the level select screen
    level.py           - playing a level
    placeholder.py     - stand-in for levels that aren't built yet

  tools/
    helpers.py         - drawing tools (speech bubbles, bursts, comic text...)

  assets/
    fonts/             - the font files the game uses
    downloads/         - the original font .zip downloads
"""

from game import Game

# This only runs when you start this file directly (python3 main.py)
if __name__ == "__main__":
    Game().run()
