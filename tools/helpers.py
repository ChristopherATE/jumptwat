"""Helpers: small reusable drawing tools used by all the screens.
"""

import math     # sin(), cos(), pi: used for circles, spikes and wobbles
import pygame   # the game library: pictures, shapes, text

# Colours we need from the settings file
from content.settings import SHADOW, BLACK, WHITE, LOCKED_GREY


def make_creature_surface(pixels, size):
    """Turn a letter grid (from art.py) into a picture pygame can draw."""
    # Work out how big the whole picture is: number of squares x square size
    w = len(pixels[0]) * size   # width  = letters in one row x square size
    h = len(pixels) * size      # height = number of rows x square size

    # Make a blank, see-through image (SRCALPHA = allow transparency)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)

    # Go through every row, then every letter in that row
    for row, line in enumerate(pixels):        # row = row number, line = the letters
        for col, ch in enumerate(line):        # col = column number, ch = one letter
            # Pick the colour for this letter
            if ch == "X":
                color = BLACK                  # X = black square
            elif ch == "W":
                color = WHITE                  # W = white square (the eyes)
            else:
                continue   # "." = leave it empty and skip to the next letter

            # Paint one square at the right spot: (left, top, width, height)
            surf.fill(color, (col * size, row * size, size, size))
    return surf   # hand back the finished picture


def make_speech_bubble(text, font, shown=None):
    """Draw a white speech bubble with a black outline and a tail at the bottom-left.

    text  = everything the bubble will say ("\\n" starts a new line); sets the size
    shown = how much of it to actually write so far (for the typewriter effect)
    """
    if shown is None:          # nothing given for "shown"?
        shown = text           # then show all the words
    lines = text.split("\n")                                  # cut the text into separate lines
    line_height = font.get_linesize()                         # how tall one line of text is
    text_width = max(font.size(line)[0] for line in lines)    # width of the longest line
    border = 3                 # thickness of the black outline, in pixels
    tail = 40   # how far the tail sticks out to the left and below

    # The main rounded box, sized to fit ALL the words with some padding
    # Rect(left, top, width, height): 36 = padding left+right, 24 = padding top+bottom
    body = pygame.Rect(tail + border, border, text_width + 36, line_height * len(lines) + 24)
    # A see-through picture big enough for the box plus the tail
    surf = pygame.Surface((body.right + border, body.bottom + tail), pygame.SRCALPHA)

    # The tail: a triangle from inside the box down to a point at the bottom-left corner
    tip = (border, surf.get_height() - border)    # the sharp point, bottom-left
    base1 = (body.left + 12, body.bottom - 14)    # one corner, hidden inside the box
    base2 = (body.left + 46, body.bottom - 14)    # other corner, also inside the box
    tail_points = [tip, base1, base2]             # the triangle's three corners

    # Trick for a clean outline: draw everything in black first, then a slightly
    # smaller white copy on top, so only a thin black edge is left showing.
    pygame.draw.polygon(surf, BLACK, tail_points)    # black tail
    # black box, made a bit bigger (inflate) so it peeks out around the white one
    pygame.draw.rect(surf, BLACK, body.inflate(border * 2, border * 2), border_radius=22)
    pygame.draw.rect(surf, WHITE, body, border_radius=20)   # white box on top
    # Shrink the tail triangle a little towards its middle for the white part
    cx = sum(p[0] for p in tail_points) / 3    # middle of the triangle (left-right)
    cy = sum(p[1] for p in tail_points) / 3    # middle of the triangle (up-down)
    # Move each corner 25% of the way towards the middle (0.75 = keep 75% of the distance)
    inner = [(cx + (px - cx) * 0.75, cy + (py - cy) * 0.75) for px, py in tail_points]
    pygame.draw.polygon(surf, WHITE, inner)    # white tail on top of the black one

    # Write the words that should be showing so far, one line under the other
    for i, line in enumerate(shown.split("\n")):     # i = line number (0, 1, ...)
        if line:                                     # skip empty lines
            words = font.render(line, True, BLACK)   # turn the words into a picture
            # stamp it inside the box, each line one line_height lower than the last
            surf.blit(words, (body.left + 18, body.top + 12 + i * line_height))
    return surf   # hand back the finished bubble


def make_comic_text(font, text, fill, outline, thickness, shadow_offset):
    """Text with a thick outline and a hard drop shadow, like in a comic."""
    inside = font.render(text, True, fill)       # the text in its main colour
    edge = font.render(text, True, outline)      # the same text in the outline colour
    shade = font.render(text, True, SHADOW)      # the same text in the shadow colour
    pad = thickness + shadow_offset              # extra room needed around the text
    # A see-through picture big enough for the text plus outline and shadow
    surf = pygame.Surface((inside.get_width() + pad * 2, inside.get_height() + pad * 2),
                          pygame.SRCALPHA)

    # Stamp the text many times in a little circle to make a fat outline.
    # First the shadow (shifted down-right), then the outline on top of it.
    for color_img, shift in ((shade, shadow_offset), (edge, 0)):
        for angle in range(0, 360, 15):          # every 15 degrees round a circle
            # cos/sin turn an angle into a left-right and up-down step
            dx = round(math.cos(math.radians(angle)) * thickness)
            dy = round(math.sin(math.radians(angle)) * thickness)
            # stamp one copy, nudged out by (dx, dy)
            surf.blit(color_img, (thickness + dx + shift, thickness + dy + shift))

    # Finally the real text in the middle
    surf.blit(inside, (thickness, thickness))
    return surf   # hand back the finished comic text


def make_burst(text, font):
    """A spiky comic explosion shape with a word in it (like 'POW!')."""
    words = font.render(text, True, BLACK)   # the word as a black picture
    # How wide and tall the burst is. The spiky dips cut inwards, so the burst
    # has to be quite a bit bigger than the words for them to fit inside.
    rx = words.get_width() / 2 * 1.55 + 12    # half the burst's width
    ry = words.get_height() / 2 * 3.0 + 10    # half the burst's height
    # A see-through picture to draw the burst on (+10 leaves room for the outline)
    surf = pygame.Surface((rx * 2 + 10, ry * 2 + 10), pygame.SRCALPHA)
    cx, cy = surf.get_width() / 2, surf.get_height() / 2   # the middle of the picture

    def spiky_points(extra):
        # Go round in a circle, alternating far (spike) and near (dip) points
        points = []                     # the corners of the spiky shape
        spikes = 14                     # how many spikes
        for i in range(spikes * 2):     # 2 corners per spike: a tip and a dip
            angle = math.pi * i / spikes            # how far round the circle we are
            reach = 1.0 if i % 2 == 0 else 0.72     # even = spike tip, odd = dip (72% as far)
            # cos/sin give the left-right / up-down position for this angle
            points.append((cx + math.cos(angle) * (rx * reach + extra),
                           cy + math.sin(angle) * (ry * reach + extra)))
        return points   # hand back the list of corners

    # Same outline trick as the speech bubble: big black shape, white shape on top
    pygame.draw.polygon(surf, BLACK, spiky_points(4))   # black, 4 pixels bigger
    pygame.draw.polygon(surf, WHITE, spiky_points(0))   # white, normal size
    surf.blit(words, words.get_rect(center=(cx, cy)))   # the word in the middle
    return surf   # hand back the finished burst


def draw_padlock(surf, center):
    """Draw a chunky black padlock centred on `center`."""
    cx, cy = center   # split the centre into left-right (cx) and up-down (cy)
    # The loop on top (the shackle): a thick rounded outline, half hidden by the body
    # width=7 means "only draw a 7-pixel outline", not a filled box
    pygame.draw.rect(surf, BLACK, (cx - 15, cy - 34, 30, 40), width=7, border_radius=15)
    # The body: a filled rounded box
    body = pygame.Rect(cx - 22, cy - 12, 44, 36)
    pygame.draw.rect(surf, BLACK, body, border_radius=6)
    # Keyhole: a circle with a little slot under it (in the card's grey so it looks cut out)
    pygame.draw.circle(surf, LOCKED_GREY, (cx, cy + 2), 5)           # the round bit
    pygame.draw.rect(surf, LOCKED_GREY, (cx - 2, cy + 2, 4, 11))     # the slot below it


def squash(img, sx, sy):
    """Stretch a picture: sx = width multiplier, sy = height multiplier."""
    w = max(1, int(img.get_width() * sx))    # new width (never smaller than 1 pixel)
    h = max(1, int(img.get_height() * sy))   # new height (never smaller than 1 pixel)
    return pygame.transform.smoothscale(img, (w, h))   # resize it smoothly


def ease_out_back(p):
    """Goes from 0 to 1, but shoots a bit past 1 and settles back: a cartoon 'boing'.

    p is how far through the animation we are: 0 = start, 1 = finished.
    """
    c = 1.7   # how much it overshoots (bigger = bouncier)
    # A maths formula that starts at 0, goes a little above 1, then lands on exactly 1
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def set_cursor(cursor):
    """Change the mouse pointer (e.g. to a pointing hand)."""
    try:                                 # "try" = attempt this, and catch it if it fails
        pygame.mouse.set_cursor(cursor)
    except pygame.error:
        pass  # some systems can't change the cursor; not a big deal
