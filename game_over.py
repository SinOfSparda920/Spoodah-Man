'''
Game over file
When Spider-Man runs out of spider heads, a giant web splats across the screen,
"MISSION FAILED" shows up, and the player picks Replay or Main Menu.
Written using only ideas from programarcadegames.com chapters 1-19
'''

import math
import random
import pygame

# Colors
WHITE = (245, 246, 255)
GRAY = (150, 156, 180)
RED = (222, 30, 40)
BLACK = (8, 6, 16)
NAVY = (10, 14, 52)
BLUE = (70, 150, 255)
YELLOW = (255, 215, 0)

# The web
SPOKES = 16                                          # Lines that go out from the middle
RING_RADII = [70, 140, 225, 330, 460, 620, 800]      # How far out each ring of the web is
MAX_RADIUS = 900                                     # How far the spokes reach (past the screen)

# When things happen (in milliseconds after Spider-Man dies)
WEB_TIME = 900       # The web spreads out
TEXT_TIME = 1100     # "MISSION FAILED" fades in
BUTTON_TIME = 1700   # The buttons show up and can be used

# The two buttons: what they say, and what this file gives back when they are picked
BUTTON_LABELS = ["REPLAY", "MAIN MENU"]
BUTTON_RESULTS = ["replay", "menu"]
BUTTON_WIDTH = 360
BUTTON_HEIGHT = 70


def draw_text(surface, font, text, color, x, y):
    # Draws text with a dark shadow, centered on the point (x, y)
    shadow = font.render(text, True, BLACK)
    label = font.render(text, True, color)
    rect = label.get_rect()
    rect.center = (x, y)
    surface.blit(shadow, rect.move(3, 3))
    surface.blit(label, rect)


def draw_web(screen, center_x, center_y, angles, radius):
    # Draws the spokes and rings of the web, out as far as radius

    # The spokes (a gray line under a white line makes a shadow)
    for angle in angles:
        end_x = center_x + math.cos(angle) * radius
        end_y = center_y + math.sin(angle) * radius
        pygame.draw.line(screen, GRAY, (center_x + 2, center_y + 2), (end_x + 2, end_y + 2), 5)
        pygame.draw.line(screen, WHITE, (center_x, center_y), (end_x, end_y), 3)

    # The rings. Each one joins a spoke to the next spoke, drooping a little toward the middle.
    for ring in RING_RADII:
        if ring <= radius:
            for i in range(SPOKES):
                angle1 = angles[i]
                angle2 = angles[(i + 1) % SPOKES]

                x1 = center_x + math.cos(angle1) * ring
                y1 = center_y + math.sin(angle1) * ring
                x2 = center_x + math.cos(angle2) * ring
                y2 = center_y + math.sin(angle2) * ring

                # The middle of the strand, pulled a bit toward the center so it sags
                mid_x = center_x + ((x1 + x2) / 2 - center_x) * 0.9
                mid_y = center_y + ((y1 + y2) / 2 - center_y) * 0.9

                pygame.draw.line(screen, GRAY, (x1 + 2, y1 + 2), (mid_x + 2, mid_y + 2), 4)
                pygame.draw.line(screen, GRAY, (mid_x + 2, mid_y + 2), (x2 + 2, y2 + 2), 4)
                pygame.draw.line(screen, WHITE, (x1, y1), (mid_x, mid_y), 2)
                pygame.draw.line(screen, WHITE, (mid_x, mid_y), (x2, y2), 2)


def draw_blob(screen, center_x, center_y, blob_radii, scale):
    # The sticky splat of web in the middle. blob_radii are the random sizes of its points.
    points = []
    count = len(blob_radii)
    for i in range(count):
        angle = i * 2 * math.pi / count
        x = center_x + math.cos(angle) * blob_radii[i] * scale
        y = center_y + math.sin(angle) * blob_radii[i] * scale
        points.append((x, y))

    pygame.draw.polygon(screen, WHITE, points)
    pygame.draw.polygon(screen, GRAY, points, 3)


def run_game_over(screen, hit_x, hit_y):
    # Plays the game over screen. (hit_x, hit_y) is where on the screen the web splats.
    # Returns "replay", "menu", or "quit".
    width = screen.get_width()
    height = screen.get_height()

    # Take a picture of the last frame of the game to use as the background
    picture = screen.copy()

    # A dark red layer that slowly covers the picture
    overlay = pygame.Surface((width, height))
    overlay.fill((30, 0, 8))

    # A dark stripe behind the "MISSION FAILED" text
    stripe = pygame.Surface((width, 150))
    stripe.fill((0, 0, 0))
    stripe.set_alpha(150)

    # The spokes are evenly spaced, with a little wiggle so the web looks hand-made
    angles = []
    for i in range(SPOKES):
        angles.append(i * 2 * math.pi / SPOKES + random.uniform(-0.08, 0.08))

    # The splat in the middle has points with random sizes (every other one is bigger)
    blob_radii = []
    for i in range(24):
        if i % 2 == 0:
            blob_radii.append(random.randint(45, 70))
        else:
            blob_radii.append(random.randint(25, 40))

    # The "MISSION FAILED" picture (made once, then faded in)
    title_font = pygame.font.SysFont(None, 130, True)
    title = pygame.Surface((width, 150), pygame.SRCALPHA)
    draw_text(title, title_font, "MISSION FAILED", RED, width // 2, 75)

    button_font = pygame.font.SysFont(None, 52, True)

    # Make the button rectangles, one under the other
    button_rects = []
    for i in range(len(BUTTON_LABELS)):
        rect = pygame.Rect(0, 0, BUTTON_WIDTH, BUTTON_HEIGHT)
        rect.center = (width // 2, int(height * 0.62) + i * 95)
        button_rects.append(rect)

    selected = 0
    start_time = pygame.time.get_ticks()
    clock = pygame.time.Clock()

    while True:
        t = pygame.time.get_ticks() - start_time

        # --- Input (the buttons only work once they have shown up) ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if t < BUTTON_TIME:
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    selected = (selected + 1) % len(BUTTON_LABELS)
                elif event.key == pygame.K_UP or event.key == pygame.K_w:
                    selected = (selected - 1) % len(BUTTON_LABELS)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    return BUTTON_RESULTS[selected]
                elif event.key == pygame.K_ESCAPE:
                    return "menu"

            elif event.type == pygame.MOUSEMOTION:
                for i in range(len(button_rects)):
                    if button_rects[i].collidepoint(event.pos):
                        selected = i

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i in range(len(button_rects)):
                    if button_rects[i].collidepoint(event.pos):
                        return BUTTON_RESULTS[i]

        # --- Drawing ---

        # The picture of the game. It shakes for a moment when the web hits.
        shake = max(0, 8 - t // 30)
        shake_x = random.randint(-shake, shake)
        shake_y = random.randint(-shake, shake)
        screen.fill(BLACK)
        screen.blit(picture, (shake_x, shake_y))

        # The dark red layer fades in
        overlay.set_alpha(min(170, int(170 * t / WEB_TIME)))
        screen.blit(overlay, (0, 0))

        # The web spreads out fast and then slows down
        progress = min(1, t / WEB_TIME)
        eased = 1 - (1 - progress) * (1 - progress)
        draw_web(screen, hit_x + shake_x, hit_y + shake_y, angles, MAX_RADIUS * eased)

        # The splat in the middle pops open quickly
        blob_scale = min(1, t / 150)
        draw_blob(screen, hit_x + shake_x, hit_y + shake_y, blob_radii, blob_scale)

        # "MISSION FAILED" fades in
        if t >= TEXT_TIME:
            alpha = min(255, int((t - TEXT_TIME) * 255 / 400))
            title.set_alpha(alpha)
            stripe.set_alpha(min(150, alpha))
            screen.blit(stripe, (0, int(height * 0.2)))
            screen.blit(title, (0, int(height * 0.2)))

        # The buttons
        if t >= BUTTON_TIME:
            for i in range(len(BUTTON_LABELS)):
                rect = button_rects[i]
                if i == selected:
                    border_color = YELLOW
                    text_color = YELLOW
                else:
                    border_color = RED
                    text_color = WHITE

                pygame.draw.rect(screen, NAVY, rect, border_radius=8)
                pygame.draw.rect(screen, border_color, rect, 5, border_radius=8)
                pygame.draw.rect(screen, BLUE, rect.inflate(-14, -14), 2, border_radius=6)
                draw_text(screen, button_font, BUTTON_LABELS[i], text_color, rect.centerx, rect.centery)

        pygame.display.flip()
        clock.tick(60)
