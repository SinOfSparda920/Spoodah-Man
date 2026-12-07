'''
Enemies file
Created by: Kye
Rewritten using only ideas from programarcadegames.com chapters 1-19
'''

import pygame

# Colors used to draw the robot
ARMOR_PURPLE = (110, 40, 150)
DARK_SUIT = (45, 30, 60)
VISOR_GREEN = (80, 255, 100)
HEALTH_RED = (180, 30, 30)
HEALTH_GREEN = (50, 220, 80)


class Enemy:
    # One robot that walks back and forth on a rooftop

    def __init__(self, x, y, patrol_left, patrol_right, health=100, speed=2):
        # The enemy is 40 pixels wide and 60 pixels tall
        self.rect = pygame.Rect(x, y, 40, 60)

        # The enemy walks back and forth between these two x positions
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right

        self.health = health
        self.speed = speed

        # 1 = moving right, -1 = moving left
        self.direction = 1

    def update(self):
        # Move the enemy
        self.rect.x += self.speed * self.direction

        # Turn around at the left edge of the patrol area
        if self.rect.left <= self.patrol_left:
            self.rect.left = self.patrol_left
            self.direction = 1

        # Turn around at the right edge of the patrol area
        elif self.rect.right >= self.patrol_right:
            self.rect.right = self.patrol_right
            self.direction = -1

    def take_damage(self, amount):
        self.health -= amount

    def is_alive(self):
        return self.health > 0

    def draw(self, screen, camera_x=0):
        # Shift the enemy left by camera_x so it shows up in the right place
        draw_rect = self.rect.move(-camera_x, 0)

        '''
        This graphic of the current robots was made by AI
        '''

        # Legs
        pygame.draw.rect(screen, DARK_SUIT, (draw_rect.x + 8, draw_rect.y + 42, 10, 18))
        pygame.draw.rect(screen, DARK_SUIT, (draw_rect.x + 22, draw_rect.y + 42, 10, 18))

        # Chest armor
        pygame.draw.rect(screen, ARMOR_PURPLE, (draw_rect.x + 5, draw_rect.y + 20, 30, 24), border_radius=4)

        # Helmet
        pygame.draw.rect(screen, ARMOR_PURPLE, (draw_rect.x + 8, draw_rect.y + 2, 24, 18), border_radius=6)

        # Glowing green visor on the side the robot is walking toward
        if self.direction == 1:
            pygame.draw.rect(screen, VISOR_GREEN, (draw_rect.x + 20, draw_rect.y + 8, 9, 4))
        else:
            pygame.draw.rect(screen, VISOR_GREEN, (draw_rect.x + 11, draw_rect.y + 8, 9, 4))

        # Health bar above the head: red is the full bar, green is the health left
        bar_width = 40
        bar_height = 6
        health_ratio = max(0, self.health / 100)
        pygame.draw.rect(screen, HEALTH_RED, (draw_rect.x, draw_rect.y - 10, bar_width, bar_height))
        pygame.draw.rect(screen, HEALTH_GREEN, (draw_rect.x, draw_rect.y - 10, int(bar_width * health_ratio), bar_height))
