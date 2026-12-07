"""Playing a level: walking, jumping with the POWER arrow, walls, the door, and rage bait.
"""

import math     # sin/cos for the arrow, dist/hypot for distances
import random   # random taunts, roasts and screen shake
import pygame   # the game library: pictures, shapes, keyboard, mouse

# Numbers and colours from the settings file
from content.settings import (
    FONT_DIR,
    WIDTH,
    ORANGE,
    BLACK,
    WHITE,
    RUN_FPS,
    LANDING_SQUASH,
    GROUND_Y,
    PLAYER_PIXEL_SIZE,
    PLAYER_SPEED,
    GRAVITY,
    PLAYER_HITBOX,
    DOOR_SIZE,
    ARROW_MIN,
    ARROW_MAX,
    POWER_SCALE,
    CANCEL_RADIUS,
    HOLE_SLIDE_SPEED,
    SPIKE_GROW_SPEED,
    SPIKE_TRIGGER_DISTANCE,
    DEATH_PAUSE,
    HEIGHT,
)
# Twat's pictures: running frames and jumping poses
from content.art import TWAT_RUN_FRAMES, TWAT_CROUCH, TWAT_RISE, TWAT_FALL
from content.words import TAUNTS, MISS_ROASTS   # "NOPE!"s and the roasts after a miss
from content.words import DEATH_ROASTS          # the roasts after dying on spikes
from content.levels import LEVELS               # every level's design
# Drawing tools from helpers.py
from tools.helpers import (
    make_creature_surface,
    make_speech_bubble,
    make_comic_text,
    make_burst,
    ease_out_back,
    set_cursor,
)


def point_in_triangle(p, a, b, c):
    """True if spot p is inside the triangle with corners a, b and c.

    For each side of the triangle we check which side of it p is on (the
    "cross" number is positive on one side, negative on the other). If p is on
    the same side of all three edges, it's inside.
    """
    def cross(o, u, v):
        # Which side of the line from o to u is v on? (+ one side, - the other, 0 = on it)
        return (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0])
    d1, d2, d3 = cross(a, b, p), cross(b, c, p), cross(c, a, p)   # one check per edge
    has_neg = d1 < 0 or d2 < 0 or d3 < 0   # on the "minus" side of any edge?
    has_pos = d1 > 0 or d2 > 0 or d3 > 0   # on the "plus" side of any edge?
    return not (has_neg and has_pos)       # inside if it's never on both sides


class Level:
    """A playable level: get Twat to the door."""

    def __init__(self, game, number):
        self.game = game                    # remember the main Game so we can switch screens
        self.number = number                # which level this is (1, 2, 3...)
        cfg = LEVELS[number]                # this level's design from levels.py
        self.has_arrow = cfg["jump_arrow"]  # can you jump in this level?

        # Twat's running frames: facing right (as drawn) and mirrored copies facing left.
        # Frame 0 is also his normal standing pose.
        self.frames_right = [make_creature_surface(f, PLAYER_PIXEL_SIZE) for f in TWAT_RUN_FRAMES]
        # flip(picture, True, False) = mirror it left-to-right (but not upside down)
        self.frames_left = [pygame.transform.flip(f, True, False) for f in self.frames_right]
        self.run_time = 0.0        # how long he's been running (picks the frame)
        # Jumping poses, facing right and mirrored to face left
        # (a lookup: poses_right["crouch"] gives the crouching picture)
        self.poses_right = {name: make_creature_surface(grid, PLAYER_PIXEL_SIZE)
                            for name, grid in (("crouch", TWAT_CROUCH), ("rise", TWAT_RISE),
                                               ("fall", TWAT_FALL))}
        self.poses_left = {name: pygame.transform.flip(img, True, False)
                           for name, img in self.poses_right.items()}
        self.land_time = -99.0     # when he last landed (for the landing squash)

        # Where Twat is: x = middle of his feet, y = bottom of his feet
        self.x = float(cfg["start_x"])   # float = a number that can have decimals
        self.y = float(GROUND_Y)         # start standing on the ground
        self.vx = 0.0              # left/right speed (only used while flying through the air)
        self.vy = 0.0              # up/down speed (negative = going up)
        self.on_ground = True      # is he standing on something?
        self.facing_left = False   # which way he's looking
        self.walking = False       # is he walking right now?

        # Solid things he can't walk or jump through
        self.fixed_walls = [pygame.Rect(w) for w in cfg["walls"]]   # walls that never move
        self.gap = cfg.get("moving_gap")   # None if this level has no moving hole
        if self.gap:                       # this level has the sneaky hole:
            self.hole_top = float(self.gap["start_top"])   # where the hole is now
            self.hole_target = self.hole_top                # where it's sliding to
            self.hole_dodges_left = self.gap["dodges"]      # how many dodges it has left
        self.bursts = []                   # taunt bursts on screen: (picture, x, y, start time)

        # Spikes: touch one and you die. Each spike is a little dictionary we can change
        # (dict(s) makes our own copy, so growing a spike doesn't change levels.py)
        self.spikes = [dict(s) for s in cfg.get("spikes", [])]
        for spike in self.spikes:
            spike["now"] = float(spike["height"])   # how tall it is right now
            spike["target"] = spike["now"]          # how tall it's growing to
        self.start_x = float(cfg["start_x"])        # where Twat comes back after dying
        self.dead_time = None                       # when he died (None = he's alive)

        # Rage bait for missed jumps
        self.misses = 0                    # how many times you've missed
        self.miss_time = -99.0             # when the last miss happened
        self.miss_pics = {}                # ready-made "Misses: 3" pictures
        self.roast = None                  # Twat's speech bubble after a miss
        self.roast_time = -99.0            # when the roast appeared
        self.last_roast = None             # the last roast (so he doesn't repeat it)
        self.shake_time = -99.0            # when the screen last shook (BONK!)
        self.jumped_from_x = None          # where the current jump started
        self.roast_font = pygame.font.Font(FONT_DIR / "PlaywriteFRTrad-Regular.ttf", 20)
        self.miss_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 26)
        # The wall you're meant to jump past (None in levels without one)
        if cfg.get("moving_gap"):
            self.obstacle_x = cfg["moving_gap"]["x"]            # the moving-hole wall
        elif cfg["walls"]:
            self.obstacle_x = min(w[0] for w in cfg["walls"])   # the left-most normal wall
        else:
            self.obstacle_x = None                              # no wall at all
        # Everything is drawn onto this first, so the whole picture can shake
        self.canvas = pygame.Surface((WIDTH, HEIGHT))
        self.taunt_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 28)
        self.time = 0.0                                     # seconds since the level started
        self.walls = self.fixed_walls + self.gap_walls()    # every solid wall right now

        # The exit door, standing on the ground
        # (*DOOR_SIZE unpacks (91, 122) into width and height)
        self.door = pygame.Rect(cfg["door_x"], GROUND_Y - DOOR_SIZE[1], *DOOR_SIZE)

        # The POWER arrow: which way it points (angle, 0 = right, 90 = straight up)
        # and how long it is (longer = stronger jump)
        self.arrow_angle = math.radians(20)   # radians = the angle unit maths functions use
        self.arrow_length = 160.0
        self.dragging = False      # is the player aiming (mouse held down) right now?
        self.cancelling = False    # is the mouse back on Twat (let go = no jump)?
        self.percent_pics = {}     # ready-made "73%" pictures, made the first time each is needed

        # Text: the hint at the top, the level number in the corner, the win burst
        hint_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 60)       # big hint
        label_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 38)      # "Level 2"
        win_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 44)        # win burst
        small_font = pygame.font.Font(FONT_DIR / "PlaywriteFRTrad-Regular.ttf", 20) # help line
        self.arrow_font = pygame.font.Font(FONT_DIR / "HennyPenny-Regular.ttf", 26) # POWER, 73%
        # The hint can have several lines ("\n" starts a new one)
        self.hint_lines = [make_comic_text(hint_font, line, BLACK, WHITE, 4, 6)
                           for line in cfg["hint"].split("\n")]
        self.hint_x = cfg.get("hint_x", 575)   # .get(..., 575) = use 575 if the level doesn't say
        self.sub_hint = None                   # no small help line unless the level has one
        if "sub_hint" in cfg:
            self.sub_hint = make_comic_text(small_font, cfg["sub_hint"], WHITE, BLACK, 2, 3)
        self.label = make_comic_text(label_font, f"Level {number}", BLACK, WHITE, 3, 4)
        self.win_burst = make_burst(cfg["win_text"], win_font)               # "WOW. U WALKED."
        self.power_word = self.arrow_font.render("POWER", True, WHITE)       # text on the arrow
        self.cancel_pic = make_comic_text(self.arrow_font, "CANCEL", WHITE, BLACK, 3, 3)

        self.time = 0.0            # seconds since the level started
        self.won_time = None       # when Twat reached the door (None = not yet)

    def gap_walls(self):
        """The two halves of the moving-hole wall, for where the hole is right now."""
        if not self.gap:
            return []   # no moving hole in this level: no extra walls
        g = self.gap                          # short name for the hole's settings
        hole_top = int(self.hole_top)         # top of the hole
        hole_bottom = hole_top + g["size"]    # bottom of the hole
        # Top half: from way above the screen (-2000) down to the top of the hole
        top_half = pygame.Rect(g["x"], -2000, g["width"], hole_top + 2000)
        # Bottom half: from the bottom of the hole down to the ground
        bottom_half = pygame.Rect(g["x"], hole_bottom, g["width"], GROUND_Y - hole_bottom)
        return [top_half, bottom_half]   # bottom half last (the riding code relies on it)

    def maybe_dodge(self):
        """If Twat is about to fly through the hole, yank the hole out of the way."""
        g = self.gap               # short name for the hole's settings
        w, h = PLAYER_HITBOX       # Twat's width and height
        if self.hole_dodges_left <= 0 or self.on_ground or self.vx <= 0:
            return   # out of dodges, not flying, or not heading towards the wall
        if self.hole_target != self.hole_top:
            return   # already moving
        distance = g["x"] - (self.x + w / 2)   # gap between his front and the wall
        if not 0 < distance < 160:
            return   # not close enough yet (or already past)

        # Guess how high he'll be when he reaches the wall (same maths as the real fall)
        t = distance / self.vx                               # seconds until he gets there
        feet = self.y + self.vy * t + 0.5 * GRAVITY * t * t  # where his feet will be then
        head = feet - h                                      # where his head will be then
        def fits(top):
            # Would he fit through the hole if its top was here?
            return top <= head and feet <= top + g["size"]
        if not fits(self.hole_top) or fits(g["highest"]):
            return   # he's going to miss anyway (or would fit up there too), no need to dodge

        # Zip the hole up to the top, where it stays for good
        self.hole_target = float(g["highest"])   # start sliding up there
        self.hole_dodges_left -= 1               # one dodge used
        pic = make_burst(random.choice(TAUNTS), self.taunt_font)   # a random "NOPE!"-style word
        # Put the burst on the wall, at the height he was going to fly through
        self.bursts.append((pic, g["x"] + g["width"] // 2, int(head + h / 2), self.time))

    def push_out_of_walls(self):
        """If a moving wall slid into Twat, shove him out the shortest way."""
        wall = self.hit_walls()                # is he inside a wall?
        if not wall:
            return                             # no: nothing to do
        left, top, right, bottom = self.hitbox()   # the edges of his bumping box
        # How far he'd have to move in each direction to be free of the wall
        options = {
            "up": bottom - wall.top,
            "down": wall.bottom - top,
            "left": right - wall.left,
            "right": wall.right - left,
        }
        way = min(options, key=options.get)    # the direction with the smallest distance
        if way == "up":
            self.y -= options["up"]            # pop up onto the wall
            self.vy = 0.0                      # stop falling
        elif way == "down":
            self.y += options["down"]          # push down under the wall
            self.vy = max(self.vy, 0.0)   # bonked: stop going up
        elif way == "left":
            self.x -= options["left"]          # push out to the left
        else:
            self.x += options["right"]         # push out to the right

    # ------------------------------------------------------------------
    # The POWER arrow
    # ------------------------------------------------------------------
    def arrow_points(self):
        """Where the arrow starts (tail) and ends (tip) on the screen."""
        dx = math.cos(self.arrow_angle)             # how much the arrow points right
        dy = -math.sin(self.arrow_angle)            # minus, because screen y goes down
        ox, oy = self.x, self.y - 55                # middle of Twat's chest
        tail = (ox + dx * 45, oy + dy * 45)         # start a little away from his body
        # the tip = the tail, moved arrow_length pixels in the arrow's direction
        tip = (tail[0] + dx * self.arrow_length, tail[1] + dy * self.arrow_length)
        return tail, tip                            # hand back both points

    def aim_at(self, pos):
        """Point the arrow at the mouse; how far away it is sets the power."""
        ox, oy = self.x, self.y - 55               # middle of Twat's chest
        dx, dy = pos[0] - ox, pos[1] - oy          # how far the mouse is from it (across, down)
        # Mouse dragged back onto Twat? Then letting go cancels the jump
        # (hypot = the straight-line distance)
        self.cancelling = math.hypot(dx, dy) < CANCEL_RADIUS
        angle = math.atan2(-dy, dx)                # atan2 turns (across, up) into an angle
        # Only allow aiming upwards (between almost-flat right and almost-flat left)
        self.arrow_angle = max(math.radians(5), min(math.radians(175), angle))
        # Arrow length = mouse distance, kept between the shortest and longest allowed
        self.arrow_length = max(ARROW_MIN, min(ARROW_MAX, math.hypot(dx, dy) - 45))
        # Face the way he's about to jump
        if not self.cancelling:
            self.facing_left = math.cos(self.arrow_angle) < 0   # pointing left = face left

    def power_percent(self):
        """How strong the jump is, as a percentage of the strongest possible jump."""
        return round(self.arrow_length / ARROW_MAX * 100)   # round = no decimals

    def jump(self):
        """Launch Twat along the arrow. Longer arrow = faster launch."""
        speed = self.arrow_length * POWER_SCALE          # total launch speed
        self.vx = math.cos(self.arrow_angle) * speed     # the sideways part of it
        self.vy = -math.sin(self.arrow_angle) * speed    # the upwards part (minus = up)
        self.on_ground = False                           # he's in the air now
        self.dragging = False                            # stop aiming
        self.facing_left = self.vx < 0                   # face the way he's flying
        self.jumped_from_x = self.x                      # remember where he jumped from
        self.roast = None          # new jump: Twat stops talking

    # ------------------------------------------------------------------
    # Rage bait
    # ------------------------------------------------------------------
    def bonk(self, x, y):
        """Twat smacked into a wall: shake the screen and pop a BONK! there."""
        self.shake_time = self.time   # start the screen shake now
        # Don't pile a BONK on top of a burst that only just appeared (e.g. the hole's NOPE!)
        # (bursts[-1] = the newest burst; [3] = its start time)
        if not self.bursts or self.time - self.bursts[-1][3] > 0.4:
            self.bursts.append((make_burst("BONK!", self.taunt_font), int(x), int(y), self.time))

    def missed(self, roasts=MISS_ROASTS):
        """Count a miss and have Twat roast the player.

        roasts = which list of roasts to pick from (MISS_ROASTS unless we say otherwise)
        """
        self.misses += 1               # one more miss
        self.miss_time = self.time     # remember when (for the counter's pop)
        if self.misses % 5 == 0:       # every 5th miss (% = remainder after dividing)
            text = f"{self.misses} misses.\nImpressive. Not."
        else:
            # Pick a roast, but not the same one twice in a row
            text = random.choice([r for r in roasts if r != self.last_roast])
            self.last_roast = text     # remember it for next time
        self.roast = make_speech_bubble(text, self.roast_font)   # build the bubble picture
        self.roast_time = self.time                              # it appears now

    # ------------------------------------------------------------------
    # Spikes
    # ------------------------------------------------------------------
    def spike_points(self, spike):
        """The three corners of a spike: bottom-left, the point at the top, bottom-right."""
        half = spike["width"] / 2                              # half its width
        return [(spike["x"] - half, GROUND_Y),                 # bottom-left, on the ground
                (spike["x"], GROUND_Y - spike["now"]),         # the sharp point
                (spike["x"] + half, GROUND_Y)]                 # bottom-right, on the ground

    def touching_spike(self):
        """True if any part of Twat is touching any spike."""
        left, top, right, bottom = self.hitbox()     # the edges of his bumping box
        # Some spots all over his box: the 4 corners, the middle of each side, and his middle
        mid_x, mid_y = (left + right) / 2, (top + bottom) / 2
        spots = [(left, top), (right, top), (left, bottom - 1), (right, bottom - 1),
                 (mid_x, top), (mid_x, bottom - 1), (left, mid_y), (right, mid_y),
                 (mid_x, mid_y)]
        for spike in self.spikes:
            a, b, c = self.spike_points(spike)                 # the spike's 3 corners
            # The spike's point poking into his box counts too
            if left < b[0] < right and top < b[1] < bottom:
                return True
            for spot in spots:
                if point_in_triangle(spot, a, b, c):           # is this spot inside the spike?
                    return True
        return False                                           # not touching any spike

    def maybe_grow_spikes(self):
        """If Twat jumps towards a sneaky spike, make it shoot up in his face."""
        if self.on_ground or self.vx <= 0:
            return   # only while flying forwards
        for spike in self.spikes:
            if "grows_to" not in spike or spike["target"] != spike["height"]:
                continue   # not a sneaky spike, or it has already grown
            distance = spike["x"] - self.x            # how far ahead of him it is
            if 0 < distance < SPIKE_TRIGGER_DISTANCE: # right on top of it, still in front of him
                spike["target"] = float(spike["grows_to"])   # start growing
                pic = make_burst(random.choice(TAUNTS), self.taunt_font)   # a "NOPE!"
                self.bursts.append((pic, int(spike["x"]), int(GROUND_Y - spike["grows_to"] - 40),
                                    self.time))

    def die(self):
        """Twat touched a spike: shake the screen, OUCH!, and get ready to respawn."""
        self.dead_time = self.time       # he's dead as of now
        self.shake_time = self.time      # shake the screen
        self.dragging = False            # stop aiming
        self.jumped_from_x = None        # this jump doesn't count as a normal miss
        # An OUCH! burst where he died (in the middle of his body)
        self.bursts.append((make_burst("OUCH!", self.taunt_font), int(self.x),
                            int(self.y - PLAYER_HITBOX[1] / 2), self.time))

    def respawn(self):
        """Bring Twat back at the start, and roast the player for dying."""
        self.dead_time = None            # alive again
        self.x = self.start_x            # back at the start
        self.y = float(GROUND_Y)         # standing on the ground
        self.vx = self.vy = 0.0          # not moving
        self.on_ground = True
        self.facing_left = False         # facing right again
        # Reset the scenery: sneaky spikes shrink back to normal, so the player
        # has to remember which one is the trap
        for spike in self.spikes:
            spike["now"] = spike["target"] = float(spike["height"])
        self.missed(DEATH_ROASTS)        # count it, and roast them with a spike roast

    # ------------------------------------------------------------------
    # Scene jobs
    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:              # a key was pressed
            if event.key == pygame.K_ESCAPE:
                self.game.show_levels()               # Esc = back to the level select
        # Click and drag anywhere to aim (only while standing, in levels with jumping)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if (self.has_arrow and self.on_ground and self.won_time is None
                    and self.dead_time is None):      # (and he isn't dead)
                self.dragging = True                  # start aiming
                self.aim_at(event.pos)                # point the arrow at the mouse
        elif event.type == pygame.MOUSEMOTION and self.dragging:   # mouse moved while aiming
            self.aim_at(event.pos)                    # follow it
        # Let go to jump (unless the mouse was dragged back onto Twat to cancel)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
            self.dragging = False                     # stop aiming
            if not self.cancelling and self.on_ground:
                self.jump()                           # launch!

    def hitbox(self):
        """Twat's bumping box as (left, top, right, bottom), using exact decimals."""
        w, h = PLAYER_HITBOX   # how wide and tall the box is
        # x is the middle of his feet and y is the bottom of his feet, so:
        return self.x - w / 2, self.y - h, self.x + w / 2, self.y

    def hit_walls(self):
        """The first wall Twat is overlapping right now, or None."""
        left, top, right, bottom = self.hitbox()
        for wall in self.walls:
            # Two boxes overlap if each one starts before the other one ends (both ways)
            if left < wall.right and right > wall.left and top < wall.bottom and bottom > wall.top:
                return wall    # found one
        return None            # not touching any wall

    def update(self, dt):
        self.time += dt   # move our clock forward

        # Already won? Wait a moment so they can read the burst, then go back
        if self.won_time is not None:
            if self.time - self.won_time > 2.0:   # after 2 seconds
                self.game.show_levels()
            return   # nothing else moves once you've won

        # Dead? Lie still for a moment, then come back at the start
        if self.dead_time is not None:
            if self.time - self.dead_time > DEATH_PAUSE:   # waited long enough?
                self.respawn()
            return   # nothing else moves while he's dead

        # --- Sneaky spikes: grow if he jumps at one, sliding up towards their target ---
        self.maybe_grow_spikes()
        for spike in self.spikes:
            step = SPIKE_GROW_SPEED * dt                       # how much it can grow this frame
            spike["now"] = min(spike["target"], spike["now"] + step)   # grow, but not past it

        # --- The sneaky hole (if this level has one) ---
        if self.gap:
            self.maybe_dodge()   # dodge if he's about to make it
            # Slide quickly towards where it wants to be
            step = HOLE_SLIDE_SPEED * dt                       # how far it can move this frame
            if abs(self.hole_target - self.hole_top) <= step:  # close enough to finish?
                self.hole_top = self.hole_target               # snap onto the target
            else:
                # move one step up or down, towards the target
                self.hole_top += step if self.hole_target > self.hole_top else -step
            # Standing on top of the bottom half? Then he rides along with it
            bottom_half = self.walls[-1]   # [-1] = the last wall in the list
            riding = (self.on_ground and self.y == bottom_half.top
                      and bottom_half.left < self.x + PLAYER_HITBOX[0] / 2
                      and self.x - PLAYER_HITBOX[0] / 2 < bottom_half.right)
            self.walls = self.fixed_walls + self.gap_walls()   # rebuild walls at the new spot
            if riding:
                self.y = self.walls[-1].top   # keep his feet on the (moved) wall
            self.push_out_of_walls()          # if the wall slid into him, push him out

        # Walked off a ledge while aiming? Drop the aim
        if self.dragging and not self.on_ground:
            self.dragging = False
        # Keep the arrow pointing at the mouse as Twat walks around while aiming
        if self.dragging:
            self.aim_at(pygame.mouse.get_pos())

        # --- Walking: D / Right goes right, A / Left goes left (only on the ground) ---
        keys = pygame.key.get_pressed()   # which keys are being held down right now
        move = 0                          # -1 = left, 0 = still, 1 = right
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move -= 1
        self.walking = self.on_ground and move != 0   # walking = on the ground and moving
        if self.on_ground:
            self.vx = move * PLAYER_SPEED   # in the air he keeps the speed from his jump
        if self.walking:
            self.facing_left = move < 0     # face the way he's walking
            self.run_time += dt             # move the running animation along
        else:
            self.run_time = 0.0    # stopped: next run starts from the first frame

        # --- Move left/right, then push him back out of any wall he walked into ---
        self.x += self.vx * dt             # speed x time = distance moved this frame
        wall = self.hit_walls()            # did that put him inside a wall?
        if wall:
            w = PLAYER_HITBOX[0]           # his width
            if self.vx > 0:                # was moving right:
                self.x = wall.left - w / 2 # put him just left of the wall
                contact_x = wall.left      # where he hit it
            else:                          # was moving left:
                self.x = wall.right + w / 2   # put him just right of the wall
                contact_x = wall.right
            # Smacked a wall mid-jump? BONK! Bounce off it a little
            if not self.on_ground and abs(self.vx) > 150:   # abs = speed ignoring direction
                self.bonk(contact_x, self.y - PLAYER_HITBOX[1] / 2)
            # In the air: bounce back at 30% speed. On the ground: just stop.
            self.vx = -self.vx * 0.3 if not self.on_ground else 0.0
        # Don't let him go off the edges of the screen
        half = PLAYER_HITBOX[0] / 2
        self.x = max(half, min(WIDTH - half, self.x))   # keep x between the two edges

        # --- Move up/down: gravity pulls him down until he lands on something ---
        was_flying = not self.on_ground    # remember if he was in the air before this
        fall_speed = self.vy               # and how fast he was falling
        self.vy += GRAVITY * dt            # gravity makes him fall faster every frame
        self.y += self.vy * dt             # move him up/down
        self.on_ground = False             # assume he's in the air until we find ground
        wall = self.hit_walls()            # did he move into a wall?
        if wall:
            if self.vy > 0:                               # falling down onto it:
                self.y = wall.top                         # landed on top of a wall
                self.on_ground = True
            else:                                         # going up into it:
                self.y = wall.bottom + PLAYER_HITBOX[1]   # bonked his head
                self.bonk(self.x, wall.bottom)
            self.vy = 0.0                                 # stop moving up/down
        if self.y >= GROUND_Y:             # reached the ground?
            self.y = GROUND_Y              # stand exactly on it
            self.vy = 0.0                  # stop falling
            self.on_ground = True
        # Just landed from a proper jump or fall? Squash down for a moment
        if was_flying and self.on_ground and fall_speed > 200:
            self.land_time = self.time
        # Landed after a jump: did he end up back on the near side of the wall? That's a miss
        if self.on_ground and self.jumped_from_x is not None:
            if (self.obstacle_x is not None and self.y == GROUND_Y
                    and self.jumped_from_x < self.obstacle_x and self.x < self.obstacle_x):
                self.missed()              # roast them!
            self.jumped_from_x = None      # this jump is finished either way

        # --- Touched a spike? Dead. ---
        if self.touching_spike():
            self.die()
            return

        # --- Reached the door? His middle has to be inside the doorway, and low
        # enough to actually be in it (walking in, or jumping/falling into it both count)
        in_doorway = self.door.left + 15 < self.x < self.door.right - 15
        low_enough = self.y > self.door.top + 30
        if in_doorway and low_enough:
            self.won_time = self.time                  # you win!
            set_cursor(pygame.SYSTEM_CURSOR_ARROW)     # normal mouse pointer

    def draw(self, screen):
        # Draw everything onto the canvas, then put the canvas on the screen,
        # shaken about for a moment after a BONK!
        self.draw_scene(self.canvas)
        shake_x = shake_y = 0                      # no shake normally
        since_bonk = self.time - self.shake_time   # seconds since the last BONK
        if since_bonk < 0.25:                      # shake for a quarter of a second
            strength = 9 * (1 - since_bonk / 0.25) # starts at 9 pixels, calms down to 0
            shake_x = random.uniform(-strength, strength)   # random jiggle left/right
            shake_y = random.uniform(-strength, strength)   # random jiggle up/down
        screen.fill(BLACK)                               # black behind, in case of gaps at the edges
        screen.blit(self.canvas, (shake_x, shake_y))     # stamp the whole picture, shifted

    def draw_scene(self, screen, preview=False):
        # preview=True draws a clean picture of the level for its card on the
        # level select screen: just the ground, walls, door and Twat, no text
        screen.fill(ORANGE)   # orange background

        # Ground and walls
        pygame.draw.rect(screen, BLACK, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))   # the ground
        for wall in self.walls:
            pygame.draw.rect(screen, BLACK, wall)   # each wall is a black box
        for spike in self.spikes:
            # each spike is a black triangle standing on the ground
            pygame.draw.polygon(screen, BLACK, self.spike_points(spike))

        # Door: thick black frame with a white doorway inside
        pygame.draw.rect(screen, BLACK, self.door)   # the whole door in black
        frame = 15                                   # how thick the frame is
        # a smaller white box inside it, leaving the black frame showing round the edges
        doorway = pygame.Rect(self.door.x + frame, self.door.y + frame + 5,
                              self.door.width - frame * 2, self.door.height - frame - 5)
        pygame.draw.rect(screen, WHITE, doorway)

        # Preview for a level card? Just Twat standing at the start, then stop here
        if preview:
            img = self.frames_right[0]   # his normal standing pose
            screen.blit(img, img.get_rect(midbottom=(self.x, self.y)))
            return

        # Hint text and level number, gently bobbing
        bob = math.sin(self.time * 2) * 3   # float up and down by 3 pixels
        for i, line in enumerate(self.hint_lines):
            # each line 85 pixels below the one before
            screen.blit(line, line.get_rect(center=(self.hint_x, 117 + i * 85 + bob)))
        if self.sub_hint:   # only if this level has a small help line
            screen.blit(self.sub_hint, self.sub_hint.get_rect(center=(self.hint_x, 180 + bob)))
        screen.blit(self.label, self.label.get_rect(topright=(WIDTH - 10, 6)))   # top-right corner

        # Miss counter under the level number (boings bigger each time it goes up)
        if self.misses:   # only once you've missed at least once
            if self.misses not in self.miss_pics:   # not made this number's picture yet?
                self.miss_pics[self.misses] = make_comic_text(
                    self.miss_font, f"Misses: {self.misses}", WHITE, BLACK, 3, 3)
            pic = self.miss_pics[self.misses]
            pop = min(1.0, (self.time - self.miss_time) / 0.3)   # 0 -> 1 over 0.3 seconds
            size = 1 + 0.5 * (1 - ease_out_back(pop))   # starts big, settles to normal
            pic = pygame.transform.rotozoom(pic, 0, size)
            screen.blit(pic, pic.get_rect(topright=(WIDTH - 10, 58)))   # under "Level N"

        if self.won_time is not None:
            # The win burst boings in, in the middle of the screen
            size = ease_out_back(min(1.0, (self.time - self.won_time) / 0.3))
            pic = pygame.transform.rotozoom(self.win_burst, -6, max(size, 0.05))
            screen.blit(pic, pic.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
            return   # Twat has gone through the door

        # The POWER arrow: only while you're aiming
        if self.dragging:
            if self.cancelling:
                # Mouse is back on Twat: show that letting go will cancel
                spot = self.cancel_pic.get_rect(midbottom=(self.x, self.y - 115))
                screen.blit(self.cancel_pic, spot.clamp(screen.get_rect()))   # keep it on screen
            else:
                self.draw_arrow(screen)

        # Twat
        # Pick the left- or right-facing set of pictures
        frames = self.frames_left if self.facing_left else self.frames_right
        poses = self.poses_left if self.facing_left else self.poses_right
        img = frames[0]     # standing still: his normal pose
        lift = 0            # how many pixels to raise him (for the running bob)
        if not self.on_ground:
            # In the air: arms up, legs together going up, legs flailing coming down
            img = poses["rise"] if self.vy < 0 else poses["fall"]
        elif self.dragging or self.time - self.land_time < LANDING_SQUASH:
            img = poses["crouch"]   # charging up a jump, or squashed from landing
        elif self.walking:
            # Which running frame: RUN_FPS frames a second, looping (% = wrap round)
            frame = int(self.run_time * RUN_FPS) % len(frames)
            img = frames[frame]
            # Bob up a little when the legs pass under him, like a real run
            if frame % 2 == 1:   # frames 1 and 3 (the passing ones)
                lift = 3
        # Stamp him with his feet (midbottom) at (x, y), unless he's dead (then he's gone)
        if self.dead_time is None:
            screen.blit(img, img.get_rect(midbottom=(self.x, self.y - lift)))

        # Taunt bursts (e.g. when the sneaky hole dodges): boing in, hang, shrink away
        for pic, bx, by, start in self.bursts:
            age = (self.time - start) / 0.9   # 0 = just appeared, 1 = finished (0.9 seconds)
            if age >= 1:
                continue                      # finished: don't draw it
            if age < 0.25:
                size = ease_out_back(age / 0.25)    # boing in
            elif age < 0.8:
                size = 1.0                          # hang around
            else:
                size = 1 - (age - 0.8) / 0.2        # shrink away
            img = pygame.transform.rotozoom(pic, 10, max(size, 0.05))   # tilted 10 degrees
            screen.blit(img, img.get_rect(center=(bx, by)))

        # Twat roasting you after a miss: a speech bubble by his head for a couple of seconds
        if self.roast is not None:
            age = self.time - self.roast_time      # seconds since he started talking
            if age < 2.5:                          # show it for 2.5 seconds
                size = ease_out_back(min(1.0, age / 0.25))   # pop in
                bubble = pygame.transform.rotozoom(self.roast, 0, max(size, 0.05))
                spot = bubble.get_rect(bottomleft=(self.x + 22, self.y - 100))   # by his head
                screen.blit(bubble, spot.clamp(screen.get_rect()))   # keep it on screen

    def draw_arrow(self, screen):
        """A thick black arrow with POWER written along it."""
        tail, _ = self.arrow_points()            # where the arrow starts (_ = tip, not needed)
        length = self.arrow_length               # how long it is
        head_len, head_w, shaft_w = 55, 46, 20   # arrowhead length, arrowhead half-width, shaft half-width

        # The arrow's outline, as if it pointed straight right from (0, 0)...
        shape = [(0, -shaft_w), (length - head_len, -shaft_w), (length - head_len, -head_w),
                 (length, 0), (length - head_len, head_w), (length - head_len, shaft_w),
                 (0, shaft_w)]
        # ...then turned to the arrow's angle and moved to its tail
        dx, dy = math.cos(self.arrow_angle), -math.sin(self.arrow_angle)   # the arrow's direction
        # Each corner: go px along the arrow and py across it, starting at the tail
        points = [(tail[0] + px * dx - py * dy, tail[1] + px * dy + py * dx) for px, py in shape]

        # Wiggle a little while being dragged, so you can tell you've grabbed it
        if self.dragging:
            wiggle = math.sin(self.time * 30) * 1.5          # fast, tiny side-to-side shake
            points = [(x + wiggle, y) for x, y in points]    # nudge every corner
        pygame.draw.polygon(screen, BLACK, points)           # draw the black arrow

        # POWER along the middle of the shaft, shrunk if the arrow is short
        shaft_len = length - head_len   # length without the arrowhead
        scale = min(1.0, (shaft_len - 12) / self.power_word.get_width())   # shrink to fit
        if scale > 0.3:   # too tiny to read? then don't bother
            # turn the word to match the arrow's angle (degrees = normal angle units)
            word = pygame.transform.rotozoom(self.power_word, math.degrees(self.arrow_angle), scale)
            # Keep the word the right way up when the arrow points left
            if dx < 0:
                word = pygame.transform.rotate(word, 180)
            mid = (tail[0] + dx * shaft_len / 2, tail[1] + dy * shaft_len / 2)   # middle of the shaft
            screen.blit(word, word.get_rect(center=mid))

        # The power percentage, just past the arrow's tip
        percent = self.power_percent()
        if percent not in self.percent_pics:   # not made this number's picture yet?
            self.percent_pics[percent] = make_comic_text(self.arrow_font, f"{percent}%",
                                                         WHITE, BLACK, 3, 3)
        pic = self.percent_pics[percent]
        tip_x = tail[0] + dx * (length + 40)   # 40 pixels beyond the tip
        tip_y = tail[1] + dy * (length + 40)
        screen.blit(pic, pic.get_rect(center=(tip_x, tip_y)))
