'''
Rope swing physics file
Created by: Josh
'''

# Imports the math library for calculations involving distance and square roots
import math

# Imports pygame to access keyboard controls and game features
import pygame


# Creates the Rope class, which controls Spider-Man's rope swinging mechanics
class Rope:

    # Constructor that runs whenever a new rope is created
    # The player parameter connects the rope to the player character
    def __init__(self, player):

        # Stores the player so the rope can access their position and movement
        self.player = player

        # Tracks whether the rope is currently attached to an anchor point
        # False means the rope is not being used
        self.attached = False

        # Stores the horizontal position of the rope's attachment point
        self.anchor_x = 0

        # Stores the vertical position of the rope's attachment point
        self.anchor_y = 0

        # Stores the length of the rope between Spider-Man and the anchor point
        self.length = 0


    # Attaches the rope to a specific point in the game
    # anchor_x and anchor_y determine where the rope connects
    def attach(self, anchor_x, anchor_y):

        # Saves the horizontal position of the anchor point
        self.anchor_x = anchor_x

        # Saves the vertical position of the anchor point
        self.anchor_y = anchor_y

        # Calculates the horizontal distance between the player and anchor point
        dx = self.player.rect.centerx - anchor_x

        # Calculates the vertical distance between the player and anchor point
        dy = self.player.rect.centery - anchor_y

        # Uses the Pythagorean theorem to calculate the distance between the player and anchor
        # This becomes the fixed length of the rope
        self.length = math.sqrt(dx**2 + dy**2)
        self.target_length = self.length * 0.6

        # Changes attached to True to activate the rope swinging mechanics
        self.attached = True


    # Detaches the rope from its anchor point
    def detach(self):

        # Changes attached to False so the player is no longer connected to the rope
        self.attached = False


    # Updates the rope's physics and the player's swinging movement
    # This function runs repeatedly while the game is active
    def update(self):

        # Checks if the rope is currently detached
        if not self.attached:

            # Stops the function because there is no rope to swing from
            return

        if self.length > self.target_length:
            self.length = max(self.target_length, self.length - 4)

        # Direction from anchor to player

        # Calculates the horizontal distance from the anchor point to the player
        dx = self.player.rect.centerx - self.anchor_x

        # Calculates the vertical distance from the anchor point to the player
        dy = self.player.rect.centery - self.anchor_y

        # Calculates the total distance between the player and the anchor point
        distance = math.sqrt(dx**2 + dy**2)

        # Prevents division by zero if the player is exactly at the anchor point
        if distance == 0:
            return

        # Calculates the horizontal direction from the anchor to the player
        # Dividing by distance creates a normalized direction value
        nx = dx / distance

        # Calculates the vertical direction from the anchor to the player
        # Together, nx and ny represent the direction of the rope
        ny = dy / distance

        # Gravity

        # Sets the gravity value that pulls Spider-Man downward
        gravity = 0.8

        # Apply gravity to velocity

        # Adds gravity to the player's vertical velocity
        # This makes Spider-Man naturally accelerate downward
        self.player.vel_y += gravity

        # Calculate gravity along the rope

        # Calculates how much gravity acts in the direction of the rope
        radial_gravity = gravity * ny

        # Remove the radial part of gravity

        # Calculates the horizontal part of gravity that affects the swinging movement
        tangent_x = -radial_gravity * nx

        # Calculates the vertical part of gravity that affects the swinging movement
        tangent_y = gravity - radial_gravity * ny

        # Apply gravity along the swinging direction

        # Adds the horizontal swinging force to the player's horizontal velocity
        self.player.vel_x += tangent_x

        # Adds the vertical swinging force to the player's vertical velocity
        self.player.vel_y += tangent_y

        # Player controls

        # Gets the current state of all keyboard keys
        keys = pygame.key.get_pressed()

        # Checks if A or the left arrow key is being held down
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:

            # Applies a small force to move Spider-Man toward the left
            self.player.vel_x -= 0.3

        # Checks if D or the right arrow key is being held down
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:

            # Applies a small force to move Spider-Man toward the right
            self.player.vel_x += 0.3

        else:
            self.player.vel_x += 0.15

        # Calculate velocity toward/away from anchor

        # Calculates how much of the player's velocity is moving along the rope
        # This determines how much the player is moving toward or away from the anchor
        radial_velocity = (
            self.player.vel_x * nx +
            self.player.vel_y * ny
        )

        # Remove radial velocity

        # Removes the horizontal part of the movement that goes along the rope
        self.player.vel_x -= radial_velocity * nx

        # Removes the vertical part of the movement that goes along the rope
        # This keeps the player moving around the anchor instead of toward or away from it
        self.player.vel_y -= radial_velocity * ny

        # Move player

        # Moves the player horizontally using their current velocity
        # round() converts the movement into a whole number of pixels
        self.player.rect.centerx += round(self.player.vel_x)

        # Moves the player vertically using their current velocity
        self.player.rect.centery += round(self.player.vel_y)

        # Keep player at fixed rope length

        # Recalculates the horizontal distance between the player and anchor
        dx = self.player.rect.centerx - self.anchor_x

        # Recalculates the vertical distance between the player and anchor
        dy = self.player.rect.centery - self.anchor_y

        # Calculates the player's new distance from the anchor point
        distance = math.sqrt(dx**2 + dy**2)

        # Checks that the player is not directly on top of the anchor point
        if distance != 0:

            # Adjusts the player's horizontal position to maintain the original rope length
            # Uses the direction from the anchor and the stored rope length
            self.player.rect.centerx = round(
                self.anchor_x + dx / distance * self.length
            )

            # Adjusts the player's vertical position to maintain the original rope length
            # Together, these calculations keep Spider-Man attached to the rope
            self.player.rect.centery = round(
                self.anchor_y + dy / distance * self.length
            )
