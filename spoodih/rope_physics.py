import math
import pygame


class Rope:
    def __init__(self, player):
        self.player = player
        self.attached = False
        self.anchor_x = 0.0
        self.anchor_y = 0.0
        self.length = 0.0
        self.target_length = 0.0

        # --- TUNING SETTINGS (Adjust these to change the feel!) ---
        self.gravity = 0.45        # Lower = slower, floatier swing (was effectively ~1.6)
        self.swing_force = 0.25    # How strongly A/D pushes the swing
        self.reel_speed = 1.5      # How fast the rope pulls you up (was 4.0)
        self.damping = 0.995       # Air resistance (0.995 = very smooth, 1.0 = no friction)
        self.max_speed = 14.0      # Caps top speed so swinging never gets out of control

    def attach(self, anchor_x, anchor_y):
        self.anchor_x = float(anchor_x)
        self.anchor_y = float(anchor_y)

        # Sync exact float positions from the player's rect so curves stay smooth
        self.player.pos_x = float(self.player.rect.centerx)
        self.player.pos_y = float(self.player.rect.centery)

        dx = self.player.pos_x - self.anchor_x
        dy = self.player.pos_y - self.anchor_y

        self.length = math.hypot(dx, dy)
        # Gently pull the player up to 75% of the initial rope length
        self.target_length = self.length * 0.75
        self.attached = True

    def detach(self):
        self.attached = False

    def update(self):
        if not self.attached:
            return

        # 1. Smoothly reel in the rope toward target_length
        if self.length > self.target_length:
            self.length = max(self.target_length, self.length - self.reel_speed)

        # 2. Direction vector from anchor to player (using exact floats)
        dx = self.player.pos_x - self.anchor_x
        dy = self.player.pos_y - self.anchor_y
        distance = math.hypot(dx, dy)

        if distance == 0:
            return

        nx = dx / distance
        ny = dy / distance

        # 3. Apply Gravity ONCE
        self.player.vel_y += self.gravity

        # 4. Player Controls (Fixed if/elif/else structure)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.player.vel_x -= self.swing_force
        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.player.vel_x += self.swing_force
        else:
            # Gentle forward momentum when no keys are pressed (remove if unwanted)
            self.player.vel_x += 0.08

        # 5. Apply slight air damping for fluid motion
        self.player.vel_x *= self.damping
        self.player.vel_y *= self.damping

        # 6. Cap the maximum swing speed
        speed = math.hypot(self.player.vel_x, self.player.vel_y)
        if speed > self.max_speed:
            scale = self.max_speed / speed
            self.player.vel_x *= scale
            self.player.vel_y *= scale

        # 7. Move player using exact floats
        self.player.pos_x += self.player.vel_x
        self.player.pos_y += self.player.vel_y

        # 8. Constrain position to the exact rope length (creates the smooth arc)
        dx = self.player.pos_x - self.anchor_x
        dy = self.player.pos_y - self.anchor_y
        distance = math.hypot(dx, dy)

        if distance != 0:
            nx = dx / distance
            ny = dy / distance

            # Snap exact float position onto the circle's arc
            self.player.pos_x = self.anchor_x + nx * self.length
            self.player.pos_y = self.anchor_y + ny * self.length

            # Remove radial velocity so momentum converts smoothly along the curve
            radial_velocity = self.player.vel_x * nx + self.player.vel_y * ny
            if radial_velocity > 0:  # Only cancel outward pull so rope can slacken naturally
                self.player.vel_x -= radial_velocity * nx
                self.player.vel_y -= radial_velocity * ny

        # 9. Update the Pygame rect at the very end for rendering
        self.player.rect.centerx = round(self.player.pos_x)
        self.player.rect.centery = round(self.player.pos_y)
