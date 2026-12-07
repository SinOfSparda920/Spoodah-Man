'''
Checkpoints file
A checkpoint is a flag on a rooftop. When Spider-Man touches it, it turns on
and he will come back to it if he falls or runs out of health.
Written using only ideas from programarcadegames.com chapters 1-19
'''

import os
import pygame

# Folder this file lives in, so the images load no matter where the game is run from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ITEMS_FOLDER = os.path.join(BASE_DIR, "items")

# The checkpoint pictures are 40 pixels wide and 64 pixels tall
WIDTH = 40
HEIGHT = 64


class Checkpoint:

    def __init__(self, x, ground_y):
        # x is the left side of the flag, ground_y is the top of the roof it stands on
        self.rect = pygame.Rect(x, ground_y - HEIGHT, WIDTH, HEIGHT)

        # False = the flag is off, True = Spider-Man has touched it
        self.active = False

        # Load the two pictures (must be called after pygame.display.set_mode)
        self.image_off = pygame.image.load(os.path.join(ITEMS_FOLDER, "checkpoint_off.png")).convert_alpha()
        self.image_on = pygame.image.load(os.path.join(ITEMS_FOLDER, "checkpoint_on.png")).convert_alpha()

    def check(self, player):
        # Turns the flag on when the player touches it.
        # Returns True only the first time it is touched.
        if not self.active and self.rect.colliderect(player.rect):
            self.active = True
            return True
        return False

    def spawn_x(self):
        # Where the player's left side goes when he comes back here
        return self.rect.x

    def spawn_y(self):
        # Where the player's top goes when he comes back here (just above the roof)
        return self.rect.bottom - 62

    def draw(self, screen, camera_x=0):
        draw_rect = self.rect.move(-camera_x, 0)

        # Skip checkpoints that are completely off screen
        if draw_rect.right < 0 or draw_rect.left > screen.get_width():
            return

        if self.active:
            screen.blit(self.image_on, draw_rect)
        else:
            screen.blit(self.image_off, draw_rect)
