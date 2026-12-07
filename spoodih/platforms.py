'''
Platforms file
Draws the rectangular platforms as 2.5D pixel-art rooftops.
The platform rectangles are still used for collisions; this only changes how they look.
Rewritten using only ideas from programarcadegames.com chapters 1-19
'''

import os
import random
import pygame

# Folder this file lives in, so the images load no matter where the game is run from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOF_FOLDER = os.path.join(BASE_DIR, "rooftops")
PROP_FOLDER = os.path.join(ROOF_FOLDER, "props")

TILE = 64          # Width and height of one facade tile in pixels
STRIP_H = 28       # Height of the roof strip (back wall + roof deck + front lip)
STRIP_TOP = 14     # How far above rect.top the strip starts, so the player stands on the deck
HEAD = 80          # Extra room above the roof for props like water towers
THIN_HEIGHT = 40   # Platforms this thin or thinner are drawn as fire escapes
THIN_ANCHOR = 24   # Where rect.top sits inside the fire escape image


def load_image(folder, name):
    # Loads a PNG that has see-through parts
    return pygame.image.load(os.path.join(folder, name)).convert_alpha()


class PlatformRenderer:

    def __init__(self, platforms):
        # Load all the rooftop images (must be called after pygame.display.set_mode)
        self.deck_strip = load_image(ROOF_FOLDER, "deck_strip.png")
        self.cap_left = load_image(ROOF_FOLDER, "deck_cap_left.png")
        self.cap_right = load_image(ROOF_FOLDER, "deck_cap_right.png")
        self.fire_escape = load_image(ROOF_FOLDER, "fire_escape_tile.png")

        # Building front tiles. Each list is [dark window, lit window, plain wall]
        self.brick_tiles = [
            load_image(ROOF_FOLDER, "facade_brick_dark.png"),
            load_image(ROOF_FOLDER, "facade_brick_lit.png"),
            load_image(ROOF_FOLDER, "facade_brick_plain.png"),
        ]
        self.concrete_tiles = [
            load_image(ROOF_FOLDER, "facade_concrete_dark.png"),
            load_image(ROOF_FOLDER, "facade_concrete_lit.png"),
            load_image(ROOF_FOLDER, "facade_concrete_plain.png"),
        ]

        # Things that sit on top of the roofs
        self.ac_unit = load_image(PROP_FOLDER, "ac_unit.png")
        self.vent = load_image(PROP_FOLDER, "vent.png")
        self.water_tower = load_image(PROP_FOLDER, "water_tower.png")

        # Build one picture for each platform (same order as the platforms list).
        # They are built once here and then reused every frame.
        self.images = []
        self.anchors = []
        for rect in platforms:
            if rect.height <= THIN_HEIGHT:
                self.images.append(self.build_fire_escape(rect))
                self.anchors.append(THIN_ANCHOR)
            else:
                self.images.append(self.build_rooftop(rect))
                self.anchors.append(HEAD + STRIP_TOP)

        # Go back to truly random numbers for everything else in the game
        random.seed()

    def build_fire_escape(self, rect):
        surf = pygame.Surface((rect.width, THIN_HEIGHT), pygame.SRCALPHA)

        # Repeat the fire escape tile across the whole width
        for x in range(0, rect.width, self.fire_escape.get_width()):
            surf.blit(self.fire_escape, (x, 0))

        # End post on the right
        surf.fill((40, 34, 50), (rect.width - 2, 0, 2, THIN_HEIGHT))
        return surf

    def build_rooftop(self, rect):
        w = rect.width
        h = rect.height
        total_h = HEAD + STRIP_TOP + h
        surf = pygame.Surface((w, total_h), pygame.SRCALPHA)
        y0 = HEAD

        # Same seed = the same look every time the game is run
        random.seed(rect.x * 31 + w)

        # Roof strip: back wall, roof deck, and front lip
        for x in range(0, w, self.deck_strip.get_width()):
            surf.blit(self.deck_strip, (x, y0))
        surf.blit(self.cap_left, (0, y0))
        surf.blit(self.cap_right, (w - self.cap_right.get_width(), y0))

        # Building front (facade): pick brick or concrete for the whole building
        if random.random() < 0.5:
            tiles = self.brick_tiles
        else:
            tiles = self.concrete_tiles

        # A row of tiles repeated down to the bottom
        facade_top = y0 + STRIP_H
        for cx in range(0, w, TILE):
            # Pick dark (45%), lit (30%), or plain (25%)
            roll = random.randint(1, 100)
            if roll <= 45:
                tile = tiles[0]
            elif roll <= 75:
                tile = tiles[1]
            else:
                tile = tiles[2]

            for fy in range(facade_top, total_h, TILE):
                surf.blit(tile, (cx, fy))

        # Edge lines: dark on the left, sunset glow on the right
        surf.fill((50, 34, 40), (0, facade_top, 2, total_h - facade_top))
        surf.fill((200, 120, 92), (w - 2, facade_top, 2, total_h - facade_top))

        # Shading: dark right under the roof lip, then gradually darker toward the bottom
        for row in range(total_h - facade_top):
            if row < 20:
                alpha = max(0, 120 - row * 6)
            else:
                alpha = min(110, int((row - 20) * 0.7))

            if alpha > 0:
                shade = pygame.Surface((w, 1), pygame.SRCALPHA)
                shade.fill((20, 14, 34, alpha))
                surf.blit(shade, (0, facade_top + row))

        # Rooftop props (AC units, vents, a water tower) at the back of the roof deck
        if w >= 200:
            # Small roofs only get AC units and vents
            if w >= 240:
                options = [self.ac_unit, self.vent, self.water_tower]
            else:
                options = [self.ac_unit, self.vent]

            # Wide roofs get two props, smaller roofs get one
            if w < 300:
                number_of_props = 1
            else:
                number_of_props = 2

            used_tower = False
            for i in range(number_of_props):
                sprite = options[random.randint(0, len(options) - 1)]

                # Only one water tower per roof
                if sprite == self.water_tower and used_tower:
                    sprite = self.ac_unit
                if sprite == self.water_tower:
                    used_tower = True

                prop_x = random.randint(24, max(25, w - 24 - sprite.get_width()))
                surf.blit(sprite, (prop_x, HEAD + 12 - sprite.get_height()))

        return surf

    def draw(self, surface, platforms, camera_x=0):
        for i in range(len(platforms)):
            rect = platforms[i]

            # Skip platforms that are completely off screen
            if rect.right - camera_x < 0 or rect.left - camera_x > surface.get_width():
                continue

            surface.blit(self.images[i], (rect.x - camera_x, rect.top - self.anchors[i]))
