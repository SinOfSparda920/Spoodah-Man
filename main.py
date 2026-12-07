'''
Main game file
Created by: Kye and Josh
Rewritten using only ideas from programarcadegames.com chapters 1-19
'''

# Import the pygame library to create and run the game
import pygame

# Import our own files (each one is a module)
import main_menu                        # From Manny
import game_over                        # The MISSION FAILED screen
from enemies import Enemy               # From Kye
from player import Player               # From Josh and Kye
from rope_physics import Rope           # From Josh
from hud import HUD
from background import Background
from platforms import PlatformRenderer
from checkpoints import Checkpoint
from effects import GlitchEffects

# Set this to False if you want to play in a window instead of full screen
FULLSCREEN = True

# The game is drawn at 1280 x 720 and automatically scaled to fill the screen
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720

# How wide the whole level is in pixels (the level is wider than the screen)
WORLD_WIDTH = 5200

# Where Spider-Man starts the level (he comes back to the last checkpoint he touched)
START_X = 100
START_Y = 300

# How much web fluid one swing uses (he has 100 fluid, so that is 10 swings)
WEB_FLUID_COST = 10

# How many coins you get for defeating an enemy
COINS_PER_ENEMY = 5


# 1. Initialize Pygame and set up the window

pygame.init()

# SCALED keeps the game at 1280 x 720 no matter how big the monitor is
if FULLSCREEN:
    flags = pygame.SCALED | pygame.FULLSCREEN
else:
    flags = pygame.SCALED
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), flags)

# Used to control how fast the game runs
clock = pygame.time.Clock()

# Run the main menu first. The program waits here until the player picks something.
menu_result = main_menu.run_menu(screen)


# 2. Create everything in the game

# The platforms (rooftops). Each roof reaches the bottom of the screen.
# The gaps are about 120 pixels, which is a jump.
platforms = [
    pygame.Rect(0, 520, 480, 200),       # 0: Starting building
    pygame.Rect(600, 450, 320, 270),     # 1
    pygame.Rect(1040, 500, 300, 220),    # 2
    pygame.Rect(1460, 430, 280, 290),    # 3
    pygame.Rect(1860, 500, 340, 220),    # 4
    pygame.Rect(2320, 440, 260, 280),    # 5
    pygame.Rect(2700, 390, 300, 330),    # 6
    pygame.Rect(3120, 470, 340, 250),    # 7
    pygame.Rect(3580, 410, 280, 310),    # 8
    pygame.Rect(3980, 500, 320, 220),    # 9
    pygame.Rect(4420, 440, 300, 280),    # 10
    pygame.Rect(4840, 520, 360, 200),    # 11: Last building
    # Floating platforms / fire escapes (about 110 pixels above a roof)
    pygame.Rect(240, 410, 220, 25),
    pygame.Rect(1480, 320, 220, 25),
    pygame.Rect(2720, 280, 220, 25),
    pygame.Rect(3600, 300, 220, 25),
]

# The visual extras (these never change, so they are made just once)
hud = HUD(screen.get_size())
background = Background()
platform_renderer = PlatformRenderer(platforms)

# In the level we only want the flickering static (the glitch bursts are only in the menus)
effects = GlitchEffects(screen.get_size(), 1.0, True)


def make_enemies():
    # Makes a new list of enemies. Their y uses platforms[i].top, so they sit right on their roofs.
    return [
        Enemy(700, platforms[1].top - 60, platforms[1].left, platforms[1].right),
        Enemy(1100, platforms[2].top - 60, platforms[2].left, platforms[2].right, 100, 3),
        Enemy(1520, platforms[3].top - 60, platforms[3].left, platforms[3].right),
        Enemy(1950, platforms[4].top - 60, platforms[4].left, platforms[4].right, 100, 4),
        Enemy(2380, platforms[5].top - 60, platforms[5].left, platforms[5].right),
        Enemy(3200, platforms[7].top - 60, platforms[7].left, platforms[7].right, 100, 3),
        Enemy(3650, platforms[8].top - 60, platforms[8].left, platforms[8].right),
        Enemy(4050, platforms[9].top - 60, platforms[9].left, platforms[9].right, 100, 4),
        Enemy(4500, platforms[10].top - 60, platforms[10].left, platforms[10].right),
        Enemy(4950, platforms[11].top - 60, platforms[11].left, platforms[11].right, 100, 3),
    ]


def make_checkpoints():
    # Makes new checkpoint flags that stand on top of some of the roofs
    return [
        Checkpoint(platforms[3].right - 70, platforms[3].top),
        Checkpoint(platforms[6].right - 70, platforms[6].top),
        Checkpoint(platforms[8].right - 70, platforms[8].top),
        Checkpoint(platforms[10].right - 70, platforms[10].top),
    ]


def start_level():
    # Sets up a brand new level. This runs when the game starts and every time you pick Replay.
    # global lets this function change the variables that live outside of it.
    global spidey, rope, enemies, checkpoints, coins, camera_float, camera_x

    # Create Spider-Man and his rope, and connect them to each other
    spidey = Player(START_X, START_Y)
    rope = Rope(spidey)
    spidey.rope = rope

    enemies = make_enemies()
    checkpoints = make_checkpoints()

    # The score: how many coins Spider-Man has collected
    coins = 0

    # camera_x is how far the camera has moved to the right in the world.
    # camera_float keeps the smooth (decimal) value; camera_x is the whole number used for drawing.
    camera_float = 0.0
    camera_x = 0


start_level()


def shoot_web(anchor_x, anchor_y):
    # Swinging uses web fluid. If there is not enough fluid, the web does not shoot.
    if spidey.use_web_fluid(WEB_FLUID_COST):
        rope.attach(anchor_x, anchor_y)


# Only start the game if "Start" was picked in the menu
if menu_result == "game":
    running = True
    pygame.display.set_caption("Spiderman Game")
else:
    running = False


# 3. The main game loop

while running:

    # --- STEP A: HANDLE INPUT ---

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            # Right click: shoot the rope (but not at the HUD)
            if event.button == 3:
                if not hud.rect.collidepoint(event.pos):
                    # Add camera_x to turn the mouse position into a spot in the world
                    shoot_web(event.pos[0] + camera_x, event.pos[1])

        if event.type == pygame.MOUSEBUTTONUP:
            # Let go of right click: let go of the rope
            if event.button == 3:
                rope.detach()

        if event.type == pygame.KEYDOWN:

            # ESC closes the game (there is no X button in full screen)
            if event.key == pygame.K_ESCAPE:
                running = False

            # E attaches the rope high up and a little ahead of Spider-Man
            if event.key == pygame.K_e:
                if not rope.attached:
                    shoot_web(spidey.rect.centerx + 150, 60)

            # Left Shift lets go of the rope
            if event.key == pygame.K_LSHIFT:
                if rope.attached:
                    rope.detach()

    # --- STEP B: UPDATE ---

    spidey.update(platforms)
    rope.update()

    # Keep Spider-Man inside the level (he can't walk off the left or right end)
    spidey.rect.left = max(0, spidey.rect.left)
    spidey.rect.right = min(WORLD_WIDTH, spidey.rect.right)

    # Move the enemies and check if Spider-Man touches them.
    # enemies[:] is a copy of the list, so it is safe to remove enemies inside the loop.
    for enemy in enemies[:]:
        enemy.update()

        if spidey.rect.colliderect(enemy.rect):
            if spidey.vel_y > 0 and spidey.rect.bottom - spidey.vel_y <= enemy.rect.top + 15:
                # Spider-Man landed on the enemy's head: hurt the enemy and bounce
                enemy.take_damage(50)
                spidey.vel_y = -12
                if not enemy.is_alive():
                    enemies.remove(enemy)
                    coins += COINS_PER_ENEMY
            else:
                # Spider-Man ran into the enemy: knock him back and hurt him
                # (he is protected for a second after each hit)
                spidey.rect.x -= 40 * enemy.direction
                spidey.take_damage(1)

    # Check if Spider-Man touched a checkpoint. The first time he does, it turns on
    # and he will come back to it from now on.
    for checkpoint in checkpoints:
        if checkpoint.check(spidey):
            spidey.set_checkpoint(checkpoint.spawn_x(), checkpoint.spawn_y())

    # The camera glides toward the spot that keeps Spider-Man in the middle of the screen.
    # It stops at the ends of the level so we never see past the edge.
    camera_target = spidey.rect.centerx - SCREEN_WIDTH // 2
    camera_target = max(0, min(camera_target, WORLD_WIDTH - SCREEN_WIDTH))
    camera_float += (camera_target - camera_float) * 0.12
    camera_x = int(camera_float)

    # --- STEP C: DRAW ---

    # Background and rooftops (everything in the world is shifted left by camera_x)
    background.draw(screen, camera_x)
    platform_renderer.draw(screen, platforms, camera_x)

    # The checkpoint flags
    for checkpoint in checkpoints:
        checkpoint.draw(screen, camera_x)

    # The rope
    if rope.attached:
        start_pos = (rope.anchor_x - camera_x, rope.anchor_y)
        end_pos = (spidey.rect.centerx - camera_x, spidey.rect.centery)
        pygame.draw.line(screen, (255, 255, 255), start_pos, end_pos, 3)

    # Spider-Man and the enemies
    spidey.draw(screen, camera_x)
    for enemy in enemies:
        enemy.draw(screen, camera_x)

    # The HUD goes on top of the game (the inside of the HUD is see-through)
    hud.draw(screen, spidey, coins)

    # The static effect goes on top of everything
    effects.draw(screen)

    # Show everything we drew
    pygame.display.flip()

    # If Spider-Man runs out of spider heads, the mission is over.
    # The web splats on the screen where he was, then the player picks what to do next.
    if spidey.health <= 0:
        rope.detach()
        choice = game_over.run_game_over(screen, spidey.rect.centerx - camera_x, spidey.rect.centery)

        if choice == "replay":
            # Start the level over from the beginning
            start_level()
        elif choice == "menu":
            # Go back to the main menu. Picking Start there starts a new level.
            if main_menu.run_menu(screen) == "game":
                start_level()
                pygame.display.set_caption("Spiderman Game")
            else:
                running = False
        else:
            running = False

    # --- STEP D: LIMIT TO 60 FRAMES PER SECOND ---
    clock.tick(60)

# 4. Clean up
pygame.quit()
