'''
Main menu file with all subcategories as well
Created by: Manny
Rewritten using only ideas from programarcadegames.com chapters 1-19

The menus are the only place where the full glitch effects are used.
'''

import math
import os
import pygame

# Imports the glitch effects that are drawn on top of the menus
from effects import GlitchEffects

# Folder with all the menu images (backgrounds, buttons, titles, hand)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MENU_FOLDER = os.path.join(BASE_DIR, "menu")

# Colors
WHITE = (255, 255, 255)
YELLOW = (255, 215, 0)
BLACK = (0, 0, 0)

# Every button PNG has this much see-through glow margin around it
GLOW = 14

# Where the web comes out of the hand image (in pixels from the hand's top-left)
HAND_MUZZLE_X = 117
HAND_MUZZLE_Y = 51

# How long things last (in milliseconds)
FIRE_TIME = 460        # The whole "firing" animation when a button is picked
WEB_SHOT_TIME = 150    # How long the web takes to fly to the button

# Keeps track of whether the game sound is muted
muted = False


def load_image(name):
    # Loads a menu PNG (with see-through parts)
    return pygame.image.load(os.path.join(MENU_FOLDER, name)).convert_alpha()


def load_background(name, size):
    # Loads a full-screen background and scales it if the screen is a different size
    image = pygame.image.load(os.path.join(MENU_FOLDER, name)).convert()
    if image.get_size() != size:
        image = pygame.transform.smoothscale(image, size)
    return image


def draw_text(surface, font, text, color, x, y):
    # Draws text with a black shadow, centered on the point (x, y)
    shadow = font.render(text, True, BLACK)
    label = font.render(text, True, color)
    rect = label.get_rect()
    rect.center = (x, y)
    surface.blit(shadow, rect.move(2, 2))
    surface.blit(label, rect)


class Button:
    # One clickable button: a normal picture and a highlighted picture

    def __init__(self, key, normal, hover, x, y):
        # key is the name that the menu gives back when this button is picked
        self.key = key
        self.set_images(normal, hover)
        self.rect = self.normal.get_rect()
        self.rect.center = (x, y)

        # The clickable area (the button without its glow margin)
        self.hit_rect = self.rect.inflate(-GLOW * 2, -GLOW * 2)

    def set_images(self, normal, hover):
        self.normal = load_image(normal)
        self.hover = load_image(hover)


class Menu:
    # A screen with a list of buttons. Works with the arrow keys AND the mouse.
    # The other menu screens below are made from this class (inheritance).

    def __init__(self, screen, background, buttons, effects, escape_result="back",
                 hint="UP / DOWN  choose      ENTER  select      ESC  back"):
        self.screen = screen
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.background = background
        self.buttons = buttons
        self.effects = effects
        self.escape_result = escape_result
        self.hint = hint

        # Which button is highlighted
        self.selected = 0

        # Which button is shooting a web (None = no button), and when it started
        self.fire_index = None
        self.fire_start = 0

        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 26, True)

        # Pictures of the web-shooter hand: two idle frames and two firing frames
        self.hand_idle = [load_image("hand_idle0.png"), load_image("hand_idle1.png")]
        self.hand_fire = [load_image("hand_fire0.png"), load_image("hand_fire1.png")]

        # Pictures of the web splat
        self.splats = []
        for i in range(3):
            self.splats.append(load_image("web_splat_" + str(i) + ".png"))

    def draw_extra(self, now):
        # Each menu screen can replace this to draw its own title, panel, or text
        pass

    def activate(self):
        # Starts the web-shooting animation; the choice is returned when it finishes
        self.fire_index = self.selected
        self.fire_start = pygame.time.get_ticks()

    def run(self):
        # Runs the menu until something is chosen. Returns the button's key,
        # "quit" if the window is closed, or the escape result if ESC is pressed.
        self.fire_index = None

        while True:
            now = pygame.time.get_ticks()

            for event in pygame.event.get():

                # Close the game if the window is closed
                if event.type == pygame.QUIT:
                    return "quit"

                # Ignore input while the web is flying
                if self.fire_index is not None:
                    continue

                if event.type == pygame.KEYDOWN:
                    # Arrow keys move the selection (the % makes it wrap around)
                    if event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % len(self.buttons)
                    elif event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % len(self.buttons)

                    # Enter or Space picks the highlighted button
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER or event.key == pygame.K_SPACE:
                        self.activate()

                    # Escape goes back (or quits on the main menu)
                    elif event.key == pygame.K_ESCAPE:
                        return self.escape_result

                # Moving the mouse over a button highlights it
                elif event.type == pygame.MOUSEMOTION:
                    for i in range(len(self.buttons)):
                        if self.buttons[i].hit_rect.collidepoint(event.pos):
                            self.selected = i

                # Left click on a button picks it
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for i in range(len(self.buttons)):
                        if self.buttons[i].hit_rect.collidepoint(event.pos):
                            self.selected = i
                            self.activate()

            # When the firing animation is over, hand back the choice
            if self.fire_index is not None and now - self.fire_start >= FIRE_TIME:
                chosen = self.buttons[self.fire_index].key
                self.fire_index = None
                return chosen

            self.draw(now)
            pygame.display.flip()
            self.clock.tick(60)

    def draw_title_and_panel(self, title):
        # Draws a title at the top. Returns nothing; used by screens that only have a title.
        title_rect = title.get_rect()
        title_rect.midtop = (self.width // 2, 24)
        self.screen.blit(title, title_rect)

    def draw_panel(self, title, panel):
        # Draws a title at the top and a panel in the middle. Returns the panel's rectangle.
        self.draw_title_and_panel(title)
        panel_rect = panel.get_rect()
        panel_rect.center = (self.width // 2, int(self.height * 0.53))
        self.screen.blit(panel, panel_rect)
        return panel_rect

    def draw(self, now):
        self.screen.blit(self.background, (0, 0))

        # Anything special this screen needs (title, info panel, text)
        self.draw_extra(now)

        # Buttons: the selected one shows its highlighted picture
        for i in range(len(self.buttons)):
            button = self.buttons[i]
            if i == self.selected:
                image = button.hover
            else:
                image = button.normal

            # Flash white when the button is picked
            if self.fire_index == i and ((now - self.fire_start) // 70) % 2 == 0:
                image = image.copy()
                image.fill((110, 110, 110), special_flags=pygame.BLEND_RGB_ADD)

            self.screen.blit(image, button.rect)

        self.draw_hand(now)

        # Small controls hint at the bottom
        draw_text(self.screen, self.font, self.hint, WHITE, self.width // 2, self.height - 24)

        # Glitch effects go on top of everything
        self.effects.draw(self.screen)

    def draw_hand(self, now):
        # The web-shooter hand hovers beside the selected button and fires a web when it is picked
        if self.fire_index is not None:
            index = self.fire_index
        else:
            index = self.selected
        target_rect = self.buttons[index].hit_rect

        if self.fire_index is None:
            # Hovering: the hand bobs up and down and the fingers twitch
            bob = math.sin(now / 170) * 5
            if (now // 350) % 2 == 1:
                frame = self.hand_idle[1]
            else:
                frame = self.hand_idle[0]
            x = target_rect.left - 117 - 26 + bob
            y = target_rect.centery - HAND_MUZZLE_Y + math.sin(now / 230) * 3
            self.screen.blit(frame, (int(x), int(y)))
            return

        # Firing: the hand kicks back, then the web shoots out and splats on the button
        t = now - self.fire_start
        kick = 44 * min(1, t / 90)
        x = target_rect.left - 117 - 26 - kick
        y = target_rect.centery - HAND_MUZZLE_Y
        if t < 110:
            frame = self.hand_fire[0]
        else:
            frame = self.hand_fire[1]
        self.screen.blit(frame, (int(x), int(y)))

        # The web line goes from the hand to the button
        start_x = x + HAND_MUZZLE_X
        start_y = y + HAND_MUZZLE_Y
        end_x = target_rect.left + 16
        end_y = target_rect.centery

        # progress goes from 0 (just fired) to 1 (the web has arrived)
        progress = min(1, t / WEB_SHOT_TIME)
        web_x = start_x + (end_x - start_x) * progress
        web_y = start_y + (end_y - start_y) * progress

        # A gray shadow line, then a white line on top
        pygame.draw.line(self.screen, (150, 156, 180), (start_x + 2, start_y + 2), (web_x + 2, web_y + 2), 5)
        pygame.draw.line(self.screen, (245, 245, 255), (start_x, start_y), (web_x, web_y), 3)

        # When the web arrives, a splat appears and grows
        if progress >= 1:
            splat_number = min(2, int((t - WEB_SHOT_TIME) // 70))
            splat = self.splats[splat_number]
            splat_rect = splat.get_rect()
            splat_rect.center = (end_x, end_y)
            self.screen.blit(splat, splat_rect)


# Returns the y position for a button, scaled to the screen height.
# The numbers we pass in were made for a screen that is 720 pixels tall.
def scale_y(pixel, height):
    return int(height * pixel / 720)


class MovesMenu(Menu):
    # The special moves screen

    def __init__(self, screen, effects):
        pygame.display.set_caption("Web Rush - Special Moves")
        width = screen.get_width()
        height = screen.get_height()

        background = load_background("bg_moves.png", (width, height))
        back_button = Button("back", "btn_back.png", "btn_back_hover.png", width // 2, int(height * 0.89))
        super().__init__(screen, background, [back_button], effects)

        self.title = load_image("title_moves.png")
        self.panel = load_image("panel.png")
        self.big_font = pygame.font.SysFont(None, 44, True)

        # The list of unlocked powerups
        self.unlocked_moves = ["Basic Swing"]

    def draw_extra(self, now):
        panel_rect = self.draw_panel(self.title, self.panel)
        for i in range(len(self.unlocked_moves)):
            draw_text(self.screen, self.big_font, self.unlocked_moves[i], WHITE,
                      self.width // 2, panel_rect.top + 70 + i * 54)


class CreditsMenu(Menu):
    # The credits screen

    def __init__(self, screen, effects):
        pygame.display.set_caption("Web Rush - Credits")
        width = screen.get_width()
        height = screen.get_height()

        background = load_background("bg_credits.png", (width, height))
        back_button = Button("back", "btn_back.png", "btn_back_hover.png", width // 2, int(height * 0.89))
        super().__init__(screen, background, [back_button], effects)

        self.title = load_image("title_credits.png")
        self.panel = load_image("panel.png")
        self.big_font = pygame.font.SysFont(None, 44, True)

        self.names = ["Manny", "Josh", "Kye"]

    def draw_extra(self, now):
        panel_rect = self.draw_panel(self.title, self.panel)
        draw_text(self.screen, self.big_font, "Developers", YELLOW, self.width // 2, panel_rect.top + 70)
        for i in range(len(self.names)):
            draw_text(self.screen, self.big_font, self.names[i], WHITE,
                      self.width // 2, panel_rect.top + 140 + i * 58)


class KeybindsMenu(Menu):
    # The keybinds screen

    def __init__(self, screen, effects):
        pygame.display.set_caption("Web Rush - Keybinds")
        width = screen.get_width()
        height = screen.get_height()

        background = load_background("bg_keybinds.png", (width, height))
        back_button = Button("back", "btn_back.png", "btn_back_hover.png", width // 2, int(height * 0.89))
        super().__init__(screen, background, [back_button], effects)

        self.title = load_image("title_keybinds.png")
        self.panel = load_image("panel.png")
        self.small_font = pygame.font.SysFont(None, 38, True)

        # The game actions and their keys
        self.actions = ["Move Left:", "Move Right:", "Jump:", "Swing:", "Release:"]
        self.keys = ["A / Left Arrow", "D / Right Arrow", "Space / W", "Right Click / E",
                     "Let go of Right Click / Left Shift"]

    def draw_extra(self, now):
        panel_rect = self.draw_panel(self.title, self.panel)
        for i in range(len(self.actions)):
            y = panel_rect.top + 62 + i * 56
            action_text = self.small_font.render(self.actions[i], True, WHITE)
            key_text = self.small_font.render(self.keys[i], True, YELLOW)
            self.screen.blit(action_text, (panel_rect.left + 60, y))
            self.screen.blit(key_text, (panel_rect.left + 250, y))


class SettingsMenu(Menu):
    # The settings screen: sound on/off, keybinds, and back

    def __init__(self, screen, effects):
        pygame.display.set_caption("Web Rush - Settings")
        width = screen.get_width()
        height = screen.get_height()

        background = load_background("bg_settings.png", (width, height))
        self.sound_button = Button("sound", "btn_sound_on.png", "btn_sound_on_hover.png", width // 2, int(height * 0.42))
        keybind_button = Button("keybinds", "btn_keybinds.png", "btn_keybinds_hover.png", width // 2, int(height * 0.58))
        back_button = Button("back", "btn_back.png", "btn_back_hover.png", width // 2, int(height * 0.78))
        super().__init__(screen, background, [self.sound_button, keybind_button, back_button], effects)

        self.title = load_image("title_settings.png")
        self.update_sound_button()

    def update_sound_button(self):
        # Show the muted pictures or the sound-on pictures
        if muted:
            self.sound_button.set_images("btn_sound_muted.png", "btn_sound_muted_hover.png")
        else:
            self.sound_button.set_images("btn_sound_on.png", "btn_sound_on_hover.png")

    def draw_extra(self, now):
        self.draw_title_and_panel(self.title)


# Display the special moves screen
def run_special_moves(screen, effects):
    menu = MovesMenu(screen, effects)
    if menu.run() == "quit":
        return "quit"
    return None


# Display the credits screen
def run_credits(screen, effects):
    menu = CreditsMenu(screen, effects)
    if menu.run() == "quit":
        return "quit"
    return None


# Display the keybinds screen
def run_keybinds(screen, effects):
    menu = KeybindsMenu(screen, effects)
    if menu.run() == "quit":
        return "quit"
    return None


# Display the settings screen
def run_settings(screen, effects):
    # global lets us change the muted variable that lives outside this function
    global muted

    menu = SettingsMenu(screen, effects)

    while True:
        choice = menu.run()

        if choice == "quit":
            return "quit"

        # Switch mute on or off and change the music volume
        if choice == "sound":
            muted = not muted
            try:
                if muted:
                    pygame.mixer.music.set_volume(0.0)
                else:
                    pygame.mixer.music.set_volume(0.5)
            except pygame.error:
                pass   # There is no sound device, so there is nothing to mute
            menu.update_sound_button()

        # Open the keybinds screen
        elif choice == "keybinds":
            if run_keybinds(screen, effects) == "quit":
                return "quit"
            pygame.display.set_caption("Web Rush - Settings")

        # Go back to the main menu
        elif choice == "back":
            return None


# Run the main menu screen
def run_menu(screen):
    width = screen.get_width()
    height = screen.get_height()
    pygame.display.set_caption("Web Rush - Main Menu")

    # The full glitch effects are used in the menus (a little calmer than normal)
    effects = GlitchEffects((width, height), 0.6)
    background = load_background("bg_main.png", (width, height))

    # Button positions line up with the spider's body in the background art
    buttons = [
        Button("start", "btn_start.png", "btn_start_hover.png", width // 2, scale_y(354, height)),
        Button("settings", "btn_settings.png", "btn_settings_hover.png", width // 2, scale_y(441, height)),
        Button("moves", "btn_moves.png", "btn_moves_hover.png", width // 2, scale_y(518, height)),
        Button("credits", "btn_credits.png", "btn_credits_hover.png", width // 2, scale_y(596, height)),
    ]
    menu = Menu(screen, background, buttons, effects, "quit",
                "UP / DOWN  choose      ENTER  select      ESC  quit")

    while True:
        choice = menu.run()

        # Close the game if the window is closed or ESC is pressed
        if choice == "quit":
            return "quit"

        # Start the game when START is chosen
        if choice == "start":
            return "game"

        # Open the settings screen
        elif choice == "settings":
            if run_settings(screen, effects) == "quit":
                return "quit"

        # Open the special moves screen
        elif choice == "moves":
            if run_special_moves(screen, effects) == "quit":
                return "quit"

        # Open the credits screen
        elif choice == "credits":
            if run_credits(screen, effects) == "quit":
                return "quit"

        pygame.display.set_caption("Web Rush - Main Menu")
