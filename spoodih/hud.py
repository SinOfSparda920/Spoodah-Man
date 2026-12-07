'''
HUD file
Draws the pixel-art HUD as an overlay on top of the game (bottom center of the screen).
The inside of the HUD is see-through, so the game shows behind it.
Rewritten using only ideas from programarcadegames.com chapters 1-19
'''

import os
import pygame

# Folder this file lives in, so the image loads no matter where the game is run from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Gap between the bottom of the HUD and the bottom of the screen
HUD_MARGIN = 10

# Empty slots inside the HUD panels where your PNGs go.
# These positions are relative to the HUD image (0, 0 = top-left corner of the HUD).
# Left panel: webshooters, shots left, swings left
WEB_AREA = pygame.Rect(14, 36, 516, 78)
# Right panel: spider heads
HEALTH_AREA = pygame.Rect(562, 36, 344, 78)


class HUD:

    def __init__(self, screen_size):
        # Load the HUD image (must be called after pygame.display.set_mode)
        self.image = pygame.image.load(os.path.join(BASE_DIR, "hud_bg.png")).convert_alpha()

        # Place the HUD at the bottom center of the screen
        screen_width = screen_size[0]
        screen_height = screen_size[1]
        self.rect = self.image.get_rect()
        self.rect.midbottom = (screen_width // 2, screen_height - HUD_MARGIN)

        # The HUD is drawn on this see-through surface, then copied onto the screen
        self.surface = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)

    def draw_health(self, health):
        # TODO: blit the spider head PNGs inside HEALTH_AREA
        # Example: self.surface.blit(head_img, (HEALTH_AREA.x + i * 34, HEALTH_AREA.y))
        pass

    def draw_web_fluid(self):
        # TODO: blit the webshooter PNGs and draw shots / swings inside WEB_AREA
        pass

    def draw(self, screen, health=None):
        # Draw the HUD image first, then everything that goes on top of it
        self.surface.fill((0, 0, 0, 0))
        self.surface.blit(self.image, (0, 0))
        self.draw_health(health)
        self.draw_web_fluid()
        screen.blit(self.surface, self.rect.topleft)
