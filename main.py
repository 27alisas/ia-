import pygame
import sys
import json
import os
import random

# -----------------------------
# INITIALIZE PYGAME
# -----------------------------

pygame.init()

WIDTH = 1200
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cafe Rush")
clock = pygame.time.Clock()

# -----------------------------
# COLOURS
# -----------------------------

CREAM = (245, 236, 220)
BROWN = (92, 64, 51)
DARK_BROWN = (60, 42, 34)
WHITE = (255, 255, 255)
LIGHT_BROWN = (220, 195, 165)
GREEN = (60, 140, 80)
RED = (190, 60, 60)
WALL = (235, 210, 180)
FLOOR = (170, 125, 90)
SKY = (170, 210, 235)

# -----------------------------
# FONTS
# -----------------------------

title_font = pygame.font.Font(None, 72)
large_font = pygame.font.Font(None, 40)
normal_font = pygame.font.Font(None, 30)
small_font = pygame.font.Font(None, 22)

# -----------------------------
# CONSTANTS
# -----------------------------

PLAYER_FILE = "data/players.json"
ROUND_SECONDS = 180          # three-minute rounds
POINTS_CORRECT = 10
POINTS_WRONG = 5
POINTS_ORDER = 20
ITEM_SIZE = 90

MENU = {
    "Latte": ["COFFEE", "MILK", "SERVE"],
    "Iced Tea": ["TEA", "ICE", "SERVE"],
    "Sandwich": ["BREAD", "CHEESE", "HAM", "SERVE"],
}

INGREDIENT_COLORS = {
    "COFFEE": (120, 80, 55),
    "MILK": (250, 250, 245),
    "TEA": (200, 140, 70),
    "ICE": (190, 230, 245),
    "BREAD": (225, 185, 120),
    "CHEESE": (250, 210, 70),
    "HAM": (235, 150, 150),
}

# -----------------------------
# PLAYER DATA
# -----------------------------


def load_players():
    try:
        with open(PLAYER_FILE, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_players(data):
    # Create the data folder if it doesn't exist yet
    os.makedirs(os.path.dirname(PLAYER_FILE), exist_ok=True)
    with open(PLAYER_FILE, "w") as file:
        json.dump(data, file, indent=4)


# -----------------------------
# DRAWING HELPERS
# -----------------------------


def draw_text(text, font, colour, pos, center=False):
    surface = font.render(text, True, colour)
    rect = surface.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    screen.blit(surface, rect)


def draw_button(rect, text, colour=LIGHT_BROWN, font=None):
    # Button brightens slightly when the mouse hovers over it
    if rect.collidepoint(pygame.mouse.get_pos()):
        colour = tuple(min(255, c + 20) for c in colour)
    pygame.draw.rect(screen, colour, rect, border_radius=12)
    pygame.draw.rect(screen, BROWN, rect, 3, border_radius=12)
    draw_text(text, font or large_font, DARK_BROWN, rect.center, center=True)


def format_time(seconds):
    seconds = int(seconds)
    return f"{seconds // 60}:{seconds % 60:02d}"


def load_ingredient_image(name):
    """Use assets/<name>.png if it exists, otherwise draw a placeholder."""
    path = os.path.join("assets", name.lower() + ".png")

    if os.path.exists(path):
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.smoothscale(image, (ITEM_SIZE, ITEM_SIZE))

    surface = pygame.Surface((ITEM_SIZE, ITEM_SIZE), pygame.SRCALPHA)
    pygame.draw.rect(surface, INGREDIENT_COLORS[name],
                     surface.get_rect(), border_radius=18)
    pygame.draw.rect(surface, DARK_BROWN,
                     surface.get_rect(), 3, border_radius=18)
    label = small_font.render(name, True, DARK_BROWN)
    surface.blit(label, label.get_rect(center=surface.get_rect().center))
    return surface


# -----------------------------
# INGREDIENT CLASS (DRAGGABLE)
# -----------------------------


class Ingredient:
    def __init__(self, name, home):
        self.name = name
        self.image = load_ingredient_image(name)
        self.home = home
        self.rect = self.image.get_rect(topleft=home)

    def reset(self):
        self.rect.topleft = self.home

    def draw(self):
        screen.blit(self.image, self.rect)


# -----------------------------
# GAME STATE
# -----------------------------

game_state = "welcome"       # welcome / order / kitchen / gameover

players = load_players()
username = ""
username_active = True
pygame.key.start_text_input()

score = 0
round_start = 0
time_left = ROUND_SECONDS
new_high_score = False

current_order = None
current_step = 0
customer_colour = (200, 120, 120)

feedback_text = ""
feedback_colour = GREEN
feedback_until = 0

dragging = None
drag_offset = (0, 0)

# -----------------------------
# LAYOUT RECTS
# -----------------------------

username_box = pygame.Rect(400, 300, 400, 60)
start_button = pygame.Rect(475, 390, 250, 70)

ok_button = pygame.Rect(475, 580, 250, 70)
end_button = pygame.Rect(640, 15, 160, 50)

recipe_panel = pygame.Rect(30, 100, 280, 440)
drop_zone = pygame.Rect(400, 170, 320, 240)
serve_button = pygame.Rect(790, 250, 250, 80)

play_again_button = pygame.Rect(300, 480, 250, 70)
menu_button = pygame.Rect(650, 480, 250, 70)

# Ingredient shelf along the bottom of the kitchen
ingredients = []
all_names = list(INGREDIENT_COLORS.keys())
for index, name in enumerate(all_names):
    ingredients.append(Ingredient(name, (340 + index * 118, 580)))


# -----------------------------
# GAME LOGIC
# -----------------------------


def show_feedback(text, colour):
    global feedback_text, feedback_colour, feedback_until
    feedback_text = text
    feedback_colour = colour
    feedback_until = pygame.time.get_ticks() + 1200


def new_customer():
    global current_order, current_step, customer_colour
    current_order = random.choice(list(MENU.keys()))
    current_step = 0
    customer_colour = random.choice([
        (200, 120, 120), (120, 160, 210),
        (150, 200, 140), (210, 180, 100),
    ])


def start_game():
    global game_state, username, score, round_start, new_high_score

    username = username.strip()
    if username == "":
        return

    if username not in players:
        players[username] = {"high_score": 0, "rounds_played": 0}
        save_players(players)

    score = 0
    new_high_score = False
    round_start = pygame.time.get_ticks()
    new_customer()
    game_state = "order"


def end_round():
    global game_state, new_high_score

    players[username]["rounds_played"] += 1

    if score > players[username]["high_score"]:
        players[username]["high_score"] = score
        new_high_score = True

    save_players(players)
    game_state = "gameover"


def validate_step(action):
    global current_step, score, game_state

    expected_action = MENU[current_order][current_step]

    if action == expected_action:
        score += POINTS_CORRECT
        current_step += 1
        show_feedback("Correct!", GREEN)

        # Order finished?
        if current_step >= len(MENU[current_order]):
            score += POINTS_ORDER
            show_feedback(f"Order complete! +{POINTS_ORDER}", GREEN)
            new_customer()
            game_state = "order"
    else:
        score = max(0, score - POINTS_WRONG)
        show_feedback("Wrong step!", RED)


# -----------------------------
# DRAW: WELCOME SCREEN
# -----------------------------


def draw_welcome_screen():
    screen.fill(CREAM)

    draw_text("CAFE RUSH", title_font, DARK_BROWN, (WIDTH // 2, 120), True)
    draw_text("Welcome to your little cafe!", normal_font, BROWN,
              (WIDTH // 2, 190), True)

    # Username box
    pygame.draw.rect(screen, WHITE, username_box)
    border = DARK_BROWN if username_active else BROWN
    pygame.draw.rect(screen, border, username_box, 3)

    if username == "":
        draw_text("Enter username...", normal_font, LIGHT_BROWN,
                  (username_box.x + 20, username_box.y + 18))
    else:
        draw_text(username, normal_font, DARK_BROWN,
                  (username_box.x + 20, username_box.y + 18))

    # Returning-player message
    name = username.strip()
    if name in players:
        info = players[name]
        draw_text(
            f"Welcome back, {name}! High score: {info['high_score']}"
            f"  |  Rounds: {info['rounds_played']}",
            normal_font, GREEN, (WIDTH // 2, 275), True)

    draw_button(start_button, "START")

    # Top 5 leaderboard
    draw_text("TOP PLAYERS", large_font, DARK_BROWN, (WIDTH // 2, 520), True)
    ranked = sorted(players.items(),
                    key=lambda item: item[1]["high_score"],
                    reverse=True)[:5]

    y = 555
    for rank, (player_name, info) in enumerate(ranked, start=1):
        draw_text(f"{rank}. {player_name} - {info['high_score']}",
                  small_font, BROWN, (WIDTH // 2, y), True)
        y += 24


# -----------------------------
# DRAW: TOP BAR (TIMER + SCORE)
# -----------------------------


def draw_top_bar():
    pygame.draw.rect(screen, BROWN, (0, 0, WIDTH, 80))
    draw_text("CAFE RUSH", large_font, WHITE, (30, 25))
    draw_text(f"PLAYER: {username}", normal_font, WHITE, (400, 28))

    timer_colour = RED if time_left < 30 else WHITE
    draw_text(f"TIME: {format_time(time_left)}", normal_font,
              timer_colour, (850, 28))
    draw_text(f"SCORE: {score}", normal_font, WHITE, (1030, 28))
    draw_button(end_button, "END ROUND", (230, 150, 140), normal_font)


def draw_feedback():
    if pygame.time.get_ticks() < feedback_until:
        draw_text(feedback_text, large_font, feedback_colour,
                  (WIDTH // 2, 100), True)


# -----------------------------
# DRAW: CUSTOMER / ORDER SCREEN
# -----------------------------


def draw_cafe_background():
    # Wall and floor
    screen.fill(WALL)
    pygame.draw.rect(screen, FLOOR, (0, 480, WIDTH, 220))

    # Window
    pygame.draw.rect(screen, SKY, (80, 130, 260, 200))
    pygame.draw.rect(screen, BROWN, (80, 130, 260, 200), 8)
    pygame.draw.line(screen, BROWN, (210, 130), (210, 330), 6)

    # Hanging lamps
    for lamp_x in (520, 680, 840):
        pygame.draw.line(screen, DARK_BROWN, (lamp_x, 80), (lamp_x, 150), 3)
        pygame.draw.circle(screen, (250, 220, 130), (lamp_x, 160), 22)

    # Counter
    pygame.draw.rect(screen, BROWN, (0, 440, WIDTH, 60))
    pygame.draw.rect(screen, DARK_BROWN, (0, 440, WIDTH, 60), 4)


def draw_customer():
    cx = WIDTH // 2
    # Body, head and face
    pygame.draw.rect(screen, customer_colour, (cx - 60, 330, 120, 140),
                     border_radius=30)
    pygame.draw.circle(screen, (240, 205, 170), (cx, 290), 55)
    pygame.draw.circle(screen, DARK_BROWN, (cx - 18, 280), 6)
    pygame.draw.circle(screen, DARK_BROWN, (cx + 18, 280), 6)
    pygame.draw.arc(screen, DARK_BROWN, (cx - 22, 290, 44, 28),
                    3.4, 6.0, 3)


def draw_speech_bubble():
    bubble = pygame.Rect(WIDTH // 2 + 80, 130, 380, 130)
    pygame.draw.rect(screen, WHITE, bubble, border_radius=20)
    pygame.draw.rect(screen, DARK_BROWN, bubble, 3, border_radius=20)

    # Little tail pointing at the customer
    pygame.draw.polygon(screen, WHITE, [
        (bubble.x + 10, bubble.bottom - 30),
        (bubble.x + 10, bubble.bottom - 5),
        (bubble.x - 40, bubble.bottom + 30)])

    draw_text("Hi there! I'd like a", normal_font, DARK_BROWN,
              (bubble.centerx, bubble.y + 35), True)
    draw_text(current_order + ", please!", large_font, DARK_BROWN,
              (bubble.centerx, bubble.y + 80), True)


def draw_order_screen():
    draw_cafe_background()
    draw_customer()
    draw_speech_bubble()
    draw_top_bar()
    draw_button(ok_button, "OK")
    draw_feedback()


# -----------------------------
# DRAW: KITCHEN SCREEN
# -----------------------------


def draw_kitchen_screen():
    screen.fill(CREAM)
    draw_top_bar()

    # Recipe instructions (left)
    pygame.draw.rect(screen, WHITE, recipe_panel, border_radius=12)
    draw_text("RECIPE", large_font, DARK_BROWN, (55, 120))
    draw_text(current_order, normal_font, BROWN, (55, 165))

    y = 220
    for number, step in enumerate(MENU[current_order], start=1):
        if number - 1 < current_step:
            colour, prefix = GREEN, "done  "
        elif number - 1 == current_step:
            colour, prefix = DARK_BROWN, "> "
        else:
            colour, prefix = LIGHT_BROWN, ""
        draw_text(f"{prefix}{number}. {step}", normal_font, colour, (55, y))
        y += 45

    # Drop zone (plate / cup)
    pygame.draw.rect(screen, LIGHT_BROWN, drop_zone, border_radius=20)
    pygame.draw.rect(screen, BROWN, drop_zone, 4, border_radius=20)
    draw_text("DROP INGREDIENTS HERE", normal_font, BROWN,
              drop_zone.center, center=True)

    # Serve button
    draw_button(serve_button, "SERVE", GREEN)

    # Ingredient shelf
    pygame.draw.rect(screen, BROWN, (320, 560, 860, 130), border_radius=12)
    for item in ingredients:
        if item is not dragging:
            item.draw()

    # Draw the dragged item last so it sits on top
    if dragging:
        dragging.draw()

    draw_feedback()


# -----------------------------
# DRAW: GAME OVER SCREEN
# -----------------------------


def draw_gameover_screen():
    screen.fill(CREAM)
    draw_text("TIME'S UP!", title_font, DARK_BROWN, (WIDTH // 2, 150), True)
    draw_text(f"Final score: {score}", large_font, BROWN,
              (WIDTH // 2, 260), True)
    draw_text(f"High score: {players[username]['high_score']}",
              large_font, BROWN, (WIDTH // 2, 320), True)

    if new_high_score:
        draw_text("NEW HIGH SCORE!", large_font, GREEN,
                  (WIDTH // 2, 390), True)

    draw_button(play_again_button, "PLAY AGAIN")
    draw_button(menu_button, "MENU")


# -----------------------------
# EVENT HANDLING
# -----------------------------


def handle_welcome_event(event):
    global username_active, username

    if event.type == pygame.MOUSEBUTTONDOWN:
        username_active = username_box.collidepoint(event.pos)
        if username_active:
            pygame.key.start_text_input()
        else:
            pygame.key.stop_text_input()

        if start_button.collidepoint(event.pos):
            start_game()

    if event.type == pygame.KEYDOWN and username_active:
        if event.key == pygame.K_BACKSPACE:
            username = username[:-1]
        elif event.key == pygame.K_RETURN:
            start_game()

    if event.type == pygame.TEXTINPUT and username_active:
        if len(username) < 15:
            username += event.text


def handle_order_event(event):
    global game_state

    if event.type == pygame.MOUSEBUTTONDOWN:
        if end_button.collidepoint(event.pos):
            end_round()
        elif ok_button.collidepoint(event.pos):
            game_state = "kitchen"


def handle_kitchen_event(event):
    global dragging, drag_offset

    if event.type == pygame.MOUSEBUTTONDOWN:
        # End round button
        if end_button.collidepoint(event.pos):
            dragging = None
            end_round()
            return

        # Serve button
        if serve_button.collidepoint(event.pos):
            validate_step("SERVE")
            return

        # Pick up an ingredient
        for item in ingredients:
            if item.rect.collidepoint(event.pos):
                dragging = item
                drag_offset = (item.rect.x - event.pos[0],
                               item.rect.y - event.pos[1])
                break

    elif event.type == pygame.MOUSEMOTION and dragging:
        dragging.rect.x = event.pos[0] + drag_offset[0]
        dragging.rect.y = event.pos[1] + drag_offset[1]

    elif event.type == pygame.MOUSEBUTTONUP and dragging:
        # Dropped on the plate? Check the step, then send item back home
        if drop_zone.colliderect(dragging.rect):
            validate_step(dragging.name)
        dragging.reset()
        dragging = None


def handle_gameover_event(event):
    global game_state, players

    if event.type == pygame.MOUSEBUTTONDOWN:
        if play_again_button.collidepoint(event.pos):
            start_game()
        elif menu_button.collidepoint(event.pos):
            players = load_players()
            game_state = "welcome"


# -----------------------------
# MAIN GAME LOOP
# -----------------------------

running = True

while running:

    # Update the countdown timer while a round is running
    if game_state in ("order", "kitchen"):
        elapsed = (pygame.time.get_ticks() - round_start) / 1000
        time_left = max(0, ROUND_SECONDS - elapsed)

        if time_left <= 0:
            dragging = None
            end_round()

    # Events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif game_state == "welcome":
            handle_welcome_event(event)

        elif game_state == "order":
            handle_order_event(event)

        elif game_state == "kitchen":
            handle_kitchen_event(event)

        elif game_state == "gameover":
            handle_gameover_event(event)

    # Draw
    if game_state == "welcome":
        draw_welcome_screen()
    elif game_state == "order":
        draw_order_screen()
    elif game_state == "kitchen":
        draw_kitchen_screen()
    elif game_state == "gameover":
        draw_gameover_screen()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()