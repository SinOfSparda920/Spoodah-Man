'''
HUD file
Draws the pixel-art HUD as an overlay on top of the game:
  - bottom center: the web fluid panel (left) and the health panel (right)
  - top center: the score (coins)
The inside of the HUD is see-through, so the game shows behind it.
Written using only ideas from programarcadegames.com chapters 1-19
'''

import os
import pygame

# Folder this file lives in, so the images load no matter where the game is run from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_FOLDER = os.path.join(BASE_DIR, "hud_images")

# Gap between the edge of the HUD and the edge of the screen
HUD_MARGIN = 10

# The two panels inside the HUD picture.
# These positions are relative to the HUD image (0, 0 = top-left corner of the HUD).
# Left panel: the webshooter, the fluid cartridges, and the fluid number
WEB_AREA = pygame.Rect(14, 36, 516, 78)
# Right panel: the spider heads
HEALTH_AREA = pygame.Rect(562, 36, 344, 78)

# Web fluid cartridges
NUM_CARTRIDGES = 5         # How many cartridges are shown
CARTRIDGE_SPACING = 30     # Pixels from the left side of one cartridge to the next
LIQUID_TOP = 10            # The white fluid inside the cartridge picture starts at this row...
LIQUID_BOTTOM = 46         # ...and ends at this row

# Spider heads: 10 fit in one row, so 20 heads (the most) fit in two rows
HEADS_PER_ROW = 10
HEAD_SPACING = 34          # Pixels from the left side of one head to the next
ROW_SPACING = 36           # Pixels from the top of one row to the next

WHITE = (255, 255, 255)
BLACK = (8, 6, 16)
YELLOW = (255, 215, 0)


def load_image(name):
    # Loads a PNG from the hud_images folder (with see-through parts)
    return pygame.image.load(os.path.join(IMAGE_FOLDER, name)).convert_alpha()


def draw_text(surface, font, text, color, x, y):
    # Draws text with a dark shadow. (x, y) is the middle of the left side of the text.
    shadow = font.render(text, True, BLACK)
    label = font.render(text, True, color)
    rect = label.get_rect()
    rect.midleft = (x, y)
    surface.blit(shadow, rect.move(2, 2))
    surface.blit(label, rect)


class HUD:

    def __init__(self, screen_size):
        # Load the pictures (must be called after pygame.display.set_mode)
        # The HUD background picture sits next to this file
        self.image = pygame.image.load(os.path.join(BASE_DIR, "hud_bg.png")).convert_alpha()
        self.webshooter = load_image("webshooter.png")
        self.cartridge_empty = load_image("cartridge_empty.png")
        self.cartridge_full = load_image("cartridge_full.png")
        self.head_full = load_image("spider_head_full.png")
        self.head_empty = load_image("spider_head_empty.png")
        self.score_bg = load_image("score_bg.png")
        self.coin = load_image("coin.png")

        # Fonts for the numbers
        self.fluid_font = pygame.font.SysFont(None, 56, True)
        self.score_font = pygame.font.SysFont(None, 44, True)

        # Place the HUD at the bottom center of the screen
        screen_width = screen_size[0]
        screen_height = screen_size[1]
        self.rect = self.image.get_rect()
        self.rect.midbottom = (screen_width // 2, screen_height - HUD_MARGIN)

        # Place the score panel at the top center of the screen
        self.score_rect = self.score_bg.get_rect()
        self.score_rect.midtop = (screen_width // 2, HUD_MARGIN)

        # The HUD is drawn on this see-through surface, then copied onto the screen
        self.surface = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)

    def draw_health(self, player):
        # One spider head for each hit point. Full heads are health left, dark heads are health lost.
        # Only max_health heads are shown, so new heads appear when Spider-Man gets upgrades.
        rows = (player.max_health + HEADS_PER_ROW - 1) // HEADS_PER_ROW

        # Center the heads up and down inside the panel
        total_height = rows * ROW_SPACING
        start_y = HEALTH_AREA.y + (HEALTH_AREA.height - total_height) // 2

        for i in range(player.max_health):
            column = i % HEADS_PER_ROW
            row = i // HEADS_PER_ROW
            x = HEALTH_AREA.x + 2 + column * HEAD_SPACING
            y = start_y + row * ROW_SPACING

            if i < player.health:
                self.surface.blit(self.head_full, (x, y))
            else:
                self.surface.blit(self.head_empty, (x, y))

    def draw_web_fluid(self, player):
        # The webshooter picture on the left
        shooter_x = WEB_AREA.x + 8
        shooter_y = WEB_AREA.y + (WEB_AREA.height - self.webshooter.get_height()) // 2
        self.surface.blit(self.webshooter, (shooter_x, shooter_y))

        # Each cartridge holds an equal share of the fluid
        fluid_per_cartridge = player.max_web_fluid / NUM_CARTRIDGES
        cartridge_width = self.cartridge_empty.get_width()
        cartridge_height = self.cartridge_empty.get_height()
        cartridge_y = WEB_AREA.y + (WEB_AREA.height - cartridge_height) // 2
        first_x = shooter_x + self.webshooter.get_width() + 14

        for i in range(NUM_CARTRIDGES):
            x = first_x + i * CARTRIDGE_SPACING

            # Draw the empty cartridge first
            self.surface.blit(self.cartridge_empty, (x, cartridge_y))

            # How full is this cartridge? 0.0 = empty, 1.0 = full
            amount = player.web_fluid - i * fluid_per_cartridge
            fraction = max(0, min(1, amount / fluid_per_cartridge))

            # Draw only the bottom part of the full cartridge on top of it
            if fraction > 0:
                cut = LIQUID_TOP + int((LIQUID_BOTTOM - LIQUID_TOP) * (1 - fraction))
                area = (0, cut, cartridge_width, cartridge_height - cut)
                self.surface.blit(self.cartridge_full, (x, cartridge_y + cut), area)

        # The number of fluid left, next to the cartridges
        number_x = first_x + NUM_CARTRIDGES * CARTRIDGE_SPACING + 8
        number_y = WEB_AREA.y + WEB_AREA.height // 2
        draw_text(self.surface, self.fluid_font, str(int(player.web_fluid)), WHITE, number_x, number_y)

    def draw_score(self, screen, coins):
        # The score panel at the top of the screen, with a coin and the number of coins
        screen.blit(self.score_bg, self.score_rect)

        coin_rect = self.coin.get_rect()
        coin_rect.midleft = (self.score_rect.left + 16, self.score_rect.centery)
        screen.blit(self.coin, coin_rect)

        draw_text(screen, self.score_font, str(coins), YELLOW, coin_rect.right + 12, self.score_rect.centery)

    def draw(self, screen, player, coins):
        # Draw the HUD image first, then everything that goes on top of it
        self.surface.fill((0, 0, 0, 0))
        self.surface.blit(self.image, (0, 0))
        self.draw_health(player)
        self.draw_web_fluid(player)
        screen.blit(self.surface, self.rect.topleft)

        # The score at the top of the screen
        self.draw_score(screen, coins)
