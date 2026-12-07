'''
Player file
Created by: Kye and Manny
Rewritten using only ideas from programarcadegames.com chapters 1-19
'''

import pygame

# Where Spider-Man starts, and where he comes back to after falling
START_X = 100
START_Y = 300


class Player:
    # Spider-Man: walking, jumping, gravity, health, and drawing

    def __init__(self, x, y):
        # The player is 40 pixels wide and 60 pixels tall
        self.rect = pygame.Rect(x, y, 40, 60)

        # How fast he is moving right now
        self.vel_x = 0
        self.vel_y = 0

        # Movement settings (a negative jump power means up)
        self.speed = 6
        self.jump_power = -16
        self.gravity = 0.8

        # True when standing on a platform
        self.on_ground = False

        # Health
        self.health = 100
        self.max_health = 250

        # The time (in milliseconds) when Spider-Man can be hurt again
        self.invulnerable_until = 0

    def handle_input(self):
        # Look at the keyboard to decide how to move
        keys = pygame.key.get_pressed()

        self.vel_x = 0

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vel_x = -self.speed

        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vel_x = self.speed

        # Jump only when standing on something
        if (keys[pygame.K_SPACE] or keys[pygame.K_w]) and self.on_ground:
            self.vel_y = self.jump_power
            self.on_ground = False

    def take_damage(self, amount):
        # Takes health away. Returns True if the hit counted,
        # or False if he is still protected from the last hit.
        now = pygame.time.get_ticks()

        if now < self.invulnerable_until:
            return False

        self.health = max(0, self.health - amount)

        # Protect him for one second
        self.invulnerable_until = now + 1000
        return True

    def update(self, platforms):
        # While swinging on the rope, the rope controls the movement
        if self.rope.attached:
            return

        self.handle_input()

        # 1. Move left/right, then check the sides of the platforms
        self.rect.x += self.vel_x

        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.vel_x > 0:
                    self.rect.right = platform.left
                elif self.vel_x < 0:
                    self.rect.left = platform.right

        # 2. Move up/down (gravity), then check the tops and bottoms
        self.vel_y += self.gravity
        self.rect.y += self.vel_y

        self.on_ground = False

        for platform in platforms:
            if self.rect.colliderect(platform):
                if self.vel_y > 0:
                    # Landing on top of a platform
                    self.rect.bottom = platform.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    # Bumping his head on the bottom of a platform
                    self.rect.top = platform.bottom
                    self.vel_y = 0

        # Fell into a gap between buildings: go back to the start
        if self.rect.top > 850:
            self.rect.topleft = (START_X, START_Y)
            self.vel_y = 0

    def draw(self, screen, camera_x=0):
        # Blink while protected after being hit
        now = pygame.time.get_ticks()
        if now < self.invulnerable_until and (now // 80) % 2 == 0:
            return

        # A red rectangle for now (shifted left by camera_x)
        pygame.draw.rect(screen, (220, 20, 60), self.rect.move(-camera_x, 0))
