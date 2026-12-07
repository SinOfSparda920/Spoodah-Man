'''
Player file
Created by: Kye and Manny
Rewritten using only ideas from programarcadegames.com chapters 1-19
'''

import pygame

# Where Spider-Man starts the level (until he touches a checkpoint)
START_X = 100
START_Y = 300

# The most spider heads (hit points) Spider-Man can ever have
HEALTH_LIMIT = 20

# Web fluid settings
FLUID_REFILL = 0.1     # How much fluid comes back each frame while standing on a roof


class Player:
    # Spider-Man: walking, jumping, gravity, health, web fluid, and drawing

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

        # Health: each spider head is one hit point.
        # max_health is how many heads he has now (upgrades will raise it, up to HEALTH_LIMIT).
        self.max_health = 10
        self.health = 10

        # Web fluid: every swing uses some of it
        self.max_web_fluid = 100
        self.web_fluid = 100

        # The time (in milliseconds) when Spider-Man can be hurt again
        self.invulnerable_until = 0

        # Where Spider-Man comes back to after falling or losing all his health
        self.respawn_x = x
        self.respawn_y = y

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
        # Takes away spider heads. Returns True if the hit counted,
        # or False if he is still protected from the last hit.
        now = pygame.time.get_ticks()

        if now < self.invulnerable_until:
            return False

        self.health = max(0, self.health - amount)

        # Protect him for one second
        self.invulnerable_until = now + 1000
        return True

    def add_head(self):
        # For upgrades later on: gives Spider-Man one more spider head (up to 20)
        if self.max_health < HEALTH_LIMIT:
            self.max_health += 1
            self.health += 1

    def use_web_fluid(self, amount):
        # Uses fluid for a swing. Returns True if there was enough fluid,
        # or False if there was not (so the swing should not happen).
        if self.web_fluid >= amount:
            self.web_fluid -= amount
            return True
        return False

    def set_checkpoint(self, x, y):
        # Remember the spot where Spider-Man will come back to
        self.respawn_x = x
        self.respawn_y = y

    def respawn(self):
        # Move Spider-Man back to his last checkpoint
        self.rect.topleft = (self.respawn_x, self.respawn_y)
        self.vel_x = 0
        self.vel_y = 0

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

        # Web fluid slowly fills back up while he stands on a roof
        if self.on_ground:
            self.web_fluid = min(self.max_web_fluid, self.web_fluid + FLUID_REFILL)

        # Fell into a gap between buildings: go back to the last checkpoint
        if self.rect.top > 850:
            self.respawn()

    def draw(self, screen, camera_x=0):
        # Blink while protected after being hit
        now = pygame.time.get_ticks()
        if now < self.invulnerable_until and (now // 80) % 2 == 0:
            return

        # A red rectangle for now (shifted left by camera_x)
        pygame.draw.rect(screen, (220, 20, 60), self.rect.move(-camera_x, 0))
