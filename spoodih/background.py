'''
Background file
Draws the pixel-art NYC skyline as parallax layers that scroll with the camera.
Also animates: drifting clouds, twinkling stars, and blinking red aviation lights.
Rewritten using only ideas from programarcadegames.com chapters 1-19
'''

import os
import json
import math
import random
import pygame

# Folder this file lives in, so the images load no matter where the game is run from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BG_FOLDER = os.path.join(BASE_DIR, "backgrounds")

# Each layer is [image file, camera speed, auto drift in pixels per second, blinking lights name].
# Camera speed 0.2 means the layer moves at 20% of the camera speed, so far layers
# move slowly and near layers move faster. That is what creates the depth effect.
LAYERS = [
    ["sky.png", 0.05, 0, ""],           # Dusk sky and moon
    ["clouds.png", 0.10, 6, ""],        # Pixel clouds that slowly drift on their own
    ["far_skyline.png", 0.20, 0, "far"],     # Hazy skyline
    ["mid_buildings.png", 0.40, 0, "mid"],   # Mid-distance buildings with lit windows
    ["near_buildings.png", 0.70, 0, "near"], # Dark close buildings
]

# How many twinkling stars there are
NUM_STARS = 130


class Background:

    def __init__(self):
        # Load every layer (must be called after pygame.display.set_mode)
        self.layers = []
        for layer in LAYERS:
            filename = layer[0]
            image = pygame.image.load(os.path.join(BG_FOLDER, filename))

            # The sky is solid, the rest have see-through parts
            if filename == "sky.png":
                image = image.convert()
            else:
                image = image.convert_alpha()

            # Save [image, speed, drift, lights name]
            self.layers.append([image, layer[1], layer[2], layer[3]])

        # Positions of the blinking red lights on antennas and spires.
        # The json file has a list of lights for each lights name ("far", "mid", "near").
        # Each light is [x, y, period, phase].
        self.lights = {}
        lights_path = os.path.join(BG_FOLDER, "lights.json")
        if os.path.exists(lights_path):
            with open(lights_path) as f:
                self.lights = json.load(f)

        # Soft red glow drawn behind each blinking light
        self.glow = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.circle(self.glow, (255, 40, 40, 70), (4, 4), 4)

        # Make the random stars. Seeding first means they are always in the same places.
        self.stars = []
        random.seed(5)
        while len(self.stars) < NUM_STARS:
            x = random.randint(0, 2047)
            y = random.randint(0, 270)
            period = random.randint(900, 2600)
            phase = random.randint(0, 3000)

            # Most stars are 2 pixels wide, some are 4
            if random.randint(1, 3) == 3:
                size = 4
            else:
                size = 2

            # Keep stars off the moon (the moon is around x=500, y=124)
            dx = x - 500
            dy = y - 124
            distance = math.sqrt(dx * dx + dy * dy)
            if distance >= 75:
                self.stars.append([x, y, period, phase, size])

        # Go back to truly random numbers for everything else in the game
        random.seed()

    def draw_stars(self, surface, offset, width, t):
        for star in self.stars:
            x = star[0]
            y = star[1]
            period = star[2]
            phase = star[3]
            size = star[4]

            # Where the star is on the screen (wraps around the layer)
            screen_x = (x - offset) % width
            if screen_x < surface.get_width():
                # Brightness goes up and down like a wave, and is dimmer lower in the sky
                twinkle = 0.5 + 0.5 * math.sin((t + phase) / period * 6.283)
                brightness = int((80 + 150 * twinkle) * (1 - y / 300))
                color = (brightness, brightness, min(255, brightness + 25))
                surface.fill(color, (screen_x, y, size, size))

    def draw_lights(self, surface, name, offset, width, t):
        # Some layers have no blinking lights
        if name not in self.lights:
            return

        for light in self.lights[name]:
            x = light[0]
            y = light[1]
            period = light[2]
            phase = light[3]

            screen_x = (x - offset) % width
            if screen_x < surface.get_width() + 8:
                # The light is on for the first 35% of each cycle
                if (t + phase) % period < period * 0.35:
                    surface.blit(self.glow, (screen_x - 3, y - 3))
                    surface.fill((255, 70, 60), (screen_x, y, 2, 2))

    def draw(self, surface, camera_x=0):
        # camera_x is how far the camera has moved to the right in the world, in pixels
        t = pygame.time.get_ticks()

        for i in range(len(self.layers)):
            image = self.layers[i][0]
            speed = self.layers[i][1]
            drift = self.layers[i][2]
            name = self.layers[i][3]

            # The % makes the layer wrap around so it loops forever
            width = image.get_width()
            offset = int(camera_x * speed + t / 1000 * drift) % width

            # Draw the picture twice, side by side, so there is never a gap
            surface.blit(image, (-offset, 0))
            surface.blit(image, (-offset + width, 0))

            # Stars go on top of the sky (layer 0), behind the clouds
            if i == 0:
                self.draw_stars(surface, offset, width, t)

            self.draw_lights(surface, name, offset, width, t)
