'''
Effects file
Live glitch / retro-screen effects that are drawn on top of everything.

There are two ways to use it:
  GlitchEffects(size, 0.6)         Full effect (used in the menus): scanlines, a dark
                                   vignette, flickering static, and random glitch bursts.
  GlitchEffects(size, 1.0, True)   Static only (used in the level): just the flickering
                                   static, with no glitch bursts.

Rewritten using only ideas from programarcadegames.com chapters 1-19
'''

import os
import random
import pygame

# Folder this file lives in, so the images load no matter where the game is run from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FX_FOLDER = os.path.join(BASE_DIR, "effects")


def load_image(name):
    # Loads a PNG from the effects folder (with see-through parts)
    return pygame.image.load(os.path.join(FX_FOLDER, name)).convert_alpha()


def fit_to_size(image, size):
    # Stretches an image to the screen size if it is a different size
    if image.get_size() != size:
        image = pygame.transform.scale(image, size)
    return image


class GlitchEffects:

    def __init__(self, size, strength=1.0, static_only=False):
        # size is the screen size.
        # strength 1.0 = full effect, lower = calmer (used in the menus).
        # static_only=True turns off everything except the flickering static.
        # Must be called after pygame.display.set_mode.
        self.size = size
        self.strength = strength
        self.static_only = static_only

        # Small static images blown up to full size so the noise looks chunky
        self.static = []
        for i in range(4):
            image = load_image("static_" + str(i) + ".png")
            self.static.append(pygame.transform.scale(image, size))

        # Nothing else is needed when only the static is used
        if static_only:
            return

        # Scanlines and vignette never change, so they are merged into one image
        self.overlay = pygame.Surface(size, pygame.SRCALPHA)
        self.overlay.blit(fit_to_size(load_image("vignette.png"), size), (0, 0))
        self.overlay.blit(fit_to_size(load_image("scanlines.png"), size), (0, 0))

        # Little glitch pieces that flash in random places during a burst
        self.blocks = []
        for i in range(6):
            self.blocks.append(load_image("glitch_block_" + str(i) + ".png"))

        self.bars = []
        for i in range(3):
            self.bars.append(load_image("glitch_bar_" + str(i) + ".png"))

        # A quick white flash at the start of each burst
        self.flash = pygame.Surface(size)
        self.flash.fill((255, 255, 255))
        self.flash.set_alpha(34)

        # Timers for the glitches (in milliseconds)
        now = pygame.time.get_ticks()
        self.next_burst = now + self.wait(1500, 4000)
        self.next_micro = now + self.wait(400, 1200)
        self.burst_end = 0
        self.micro_frames = 0
        self.flash_pending = False

    def wait(self, low, high):
        # A random wait in milliseconds. A higher strength means shorter waits.
        return int(random.randint(low, high) / max(0.1, self.strength))

    def draw_slices(self, screen, count, max_shift, color_split):
        # Cuts random horizontal bands out of the picture and shifts them sideways
        width = self.size[0]
        height = self.size[1]

        for i in range(count):
            band_height = random.randint(4, 44)
            y = random.randint(0, height - band_height - 1)
            dx = random.randint(-max_shift, max_shift)

            # Copy the band and draw it again, moved sideways
            band = screen.subsurface((0, y, width, band_height)).copy()
            screen.blit(band, (dx, y))

            if color_split:
                # A red copy shifted left and a cyan copy shifted right
                red = band.copy()
                red.fill((150, 0, 0), special_flags=pygame.BLEND_RGB_MULT)
                screen.blit(red, (dx - 6, y), special_flags=pygame.BLEND_RGB_ADD)

                cyan = band.copy()
                cyan.fill((0, 150, 150), special_flags=pygame.BLEND_RGB_MULT)
                screen.blit(cyan, (dx + 6, y), special_flags=pygame.BLEND_RGB_ADD)

    def draw_glitches(self, screen, now):
        width = self.size[0]
        height = self.size[1]

        # Time for the next big burst?
        if now >= self.next_burst:
            self.burst_end = now + random.randint(140, 360)
            self.next_burst = now + self.wait(2500, 7000)
            self.flash_pending = True

        # Time for the next tiny one-frame twitch?
        if now >= self.next_micro:
            self.micro_frames = random.randint(1, 2)
            self.next_micro = now + self.wait(500, 1800)

        if now < self.burst_end:
            # Big burst: many shifted, color-split bands plus flashing blocks and bars
            self.draw_slices(screen, random.randint(4, 9), 56, True)

            for i in range(random.randint(2, 5)):
                block = self.blocks[random.randint(0, len(self.blocks) - 1)]
                x = random.randint(0, width - block.get_width())
                y = random.randint(0, height - block.get_height())
                screen.blit(block, (x, y))

            for i in range(random.randint(1, 2)):
                bar = self.bars[random.randint(0, len(self.bars) - 1)]
                x = random.randint(0, width - bar.get_width())
                y = random.randint(0, height - bar.get_height())
                screen.blit(bar, (x, y))

            # White flash on the first frame of the burst
            if self.flash_pending:
                screen.blit(self.flash, (0, 0))
                self.flash_pending = False

        elif self.micro_frames > 0:
            # Tiny twitch: one or two thin bands nudged sideways
            self.micro_frames -= 1
            self.draw_slices(screen, random.randint(1, 2), 14, False)

    def draw(self, screen):
        now = pygame.time.get_ticks()

        # Glitch bursts (menus only)
        if not self.static_only:
            self.draw_glitches(screen, now)

        # Flickering static: switches to the next static picture every 80 milliseconds
        screen.blit(self.static[(now // 80) % len(self.static)], (0, 0))

        # Scanlines and vignette (menus only)
        if not self.static_only:
            screen.blit(self.overlay, (0, 0))
