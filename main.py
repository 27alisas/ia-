import pygame
import sys
import json 
from collections import deque

# -----------------------------
# INITIALIZE PYGAME
# -----------------------------

pygame.init()

# -----------------------------
# WINDOW SETTINGS
# -----------------------------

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


# -----------------------------
# FONTS
# -----------------------------

title_font = pygame.font.Font(None, 42)
large_font = pygame.font.Font(None, 36)
normal_font = pygame.font.Font(None, 28)

# -----------------------------
# PLAYER DATA
# -----------------------------

PLAYER_FILE = "data/players.json"


def load_players():
    try:
        with open(PLAYER_FILE, "r") as file:
            return json.load(file)

    except FileNotFoundError:
        return {}


def save_players(players):
    with open(PLAYER_FILE, "w") as file:
        json.dump(players, file, indent=4)

# -----------------------------
# GAME STATE
# -----------------------------

game_state = "welcome"

username = ""
username_active = False

players = load_players()

username_box = pygame.Rect(400, 300, 400, 60)
start_button = pygame.Rect(475, 400, 250, 70)

def start_game():
    global game_state
    global username
    global score

    username = username.strip()

    if username == "":
        return

    if username not in players:
        players[username] = {
            "high_score": 0,
            "rounds_played": 0
        }

        save_players(players)

    score = 0
    game_state = "game"

# ------- 
# WELCME SCREEN
#--------- 

def draw_welcome_screen():

    screen.fill(CREAM)

    # Title
    title_text = title_font.render(
        "CAFE RUSH",
        True,
        DARK_BROWN
    )

    title_rect = title_text.get_rect(
        center=(WIDTH // 2, 150)
    )

    screen.blit(title_text, title_rect)

    # Subtitle
    subtitle_text = normal_font.render(
        "Welcome to your little cafe!",
        True,
        BROWN
    )

    subtitle_rect = subtitle_text.get_rect(
        center=(WIDTH // 2, 210)
    )

    screen.blit(subtitle_text, subtitle_rect)

    # Username box
    pygame.draw.rect(
        screen,
        WHITE,
        username_box
    )

    pygame.draw.rect(
        screen,
        BROWN,
        username_box,
        3
    )

    # Username text
    if username == "":
        display_text = "Enter username..."
    else:
        display_text = username

    username_text = normal_font.render(
        display_text,
        True,
        DARK_BROWN
    )

    screen.blit(
        username_text,
        (username_box.x + 20, username_box.y + 16)
    )

    # Start button
    pygame.draw.rect(
        screen,
        LIGHT_BROWN,
        start_button
    )

    start_text = large_font.render(
        "START",
        True,
        DARK_BROWN
    )

    start_rect = start_text.get_rect(
        center=start_button.center
    )

    screen.blit(
        start_text,
        start_rect
    )




# -----------------------------
# BUTTONS
# -----------------------------

buttons = []

# -----------------------------
# RECIPE
# -----------------------------

menu = {
    "Latte": [
        "COFFEE",
        "MILK",
        "SERVE"
    ],

    "Iced Tea": [
        "TEA",
        "ICE",
        "SERVE"
    ],

    "Sandwich": [
        "BREAD",
        "CHEESE",
        "HAM",
        "SERVE"
    ]
}
order_queue = deque([
    "Latte",
    "Sandwich",
    "Iced Tea"
])

current_order = order_queue[0]

current_step = 0

score = 0 

# -----------------------------
# VALIDATE STEP FUNCTION
# -----------------------------

def validate_step(action):
    global current_step
    global score
    global current_order

    # Check if the recipe is already complete
    if current_step >= len(menu[current_order]):
        print("ORDER ALREADY COMPLETE!")
        return

    # Find the correct action for the current step
    expected_action = menu[current_order][current_step]

    # Check whether the player's action is correct
    if action == expected_action:

        print("CORRECT!")

        score += 10
        current_step += 1

        # Check if the entire order has been completed
        if current_step >= len(menu[current_order]):

            print("ORDER COMPLETE!")

            score += 20

            # Remove the completed order from the queue
            order_queue.popleft()

            # Check whether there are more orders
            if len(order_queue) > 0:

                # Move to the next customer
                current_order = order_queue[0]

                # Start the new recipe from step 1
                current_step = 0

                print("NEXT ORDER:", current_order)

            else:

                print("ALL ORDERS COMPLETE!")

    else:

        print("WRONG STEP!")

        score -= 5

    print("Score:", score)
# -----------------------------
# MAIN GAME LOOP
# -----------------------------

running = True

while running:

    # -----------------------------
    # CREATE GAME BUTTONS
    # -----------------------------

    if game_state == "game":

        recipe_steps = menu[current_order]

        button_width = 200
        button_height = 70
        button_gap = 30

        start_x = 100
        button_y = 560

        buttons = []

        for step_number, action in enumerate(recipe_steps):

            x_position = start_x + step_number * (
                button_width + button_gap
            )

            button_rect = pygame.Rect(
                x_position,
                button_y,
                button_width,
                button_height
            )

            buttons.append((action, button_rect))


    # -----------------------------
    # CHECK FOR EVENTS
    # -----------------------------

    for event in pygame.event.get():

        # Quit
        if event.type == pygame.QUIT:

            running = False


        # -----------------------------
        # WELCOME SCREEN
        # -----------------------------

        if game_state == "welcome":

            if event.type == pygame.MOUSEBUTTONDOWN:

                # Username box
                if username_box.collidepoint(event.pos):

                    username_active = True
                    pygame.key.start_text_input()

                else:

                    username_active = False
                    pygame.key.stop_text_input()


                # Start button
                if start_button.collidepoint(event.pos):

                    start_game()


            # Typing
            if event.type == pygame.KEYDOWN and username_active:

                if event.key == pygame.K_BACKSPACE:

                    username = username[:-1]

                elif event.key == pygame.K_RETURN:

                    start_game()


            if event.type == pygame.TEXTINPUT and username_active:

                if len(username) < 15:

                    username += event.text


        # -----------------------------
        # GAME SCREEN
        # -----------------------------

        elif game_state == "game":

            if event.type == pygame.MOUSEBUTTONDOWN:

                mouse_x, mouse_y = event.pos

                for action, button_rect in buttons:

                    if button_rect.collidepoint(
                        mouse_x,
                        mouse_y
                    ):

                        validate_step(action)


    # -----------------------------
    # DRAW SCREEN
    # -----------------------------

    if game_state == "welcome":

        draw_welcome_screen()


    elif game_state == "game":

        # Background
        screen.fill(CREAM)


        # -----------------------------
        # TOP BAR
        # -----------------------------

        pygame.draw.rect(
            screen,
            BROWN,
            (0, 0, WIDTH, 80)
        )


        title_text = title_font.render(
            "CAFE RUSH",
            True,
            WHITE
        )

        screen.blit(
            title_text,
            (30, 22)
        )


        # Timer
        timer_text = normal_font.render(
            "TIME: 60",
            True,
            WHITE
        )

        screen.blit(
            timer_text,
            (850, 27)
        )


        # Score
        score_text = normal_font.render(
            f"SCORE: {score}",
            True,
            WHITE
        )

        screen.blit(
            score_text,
            (1030, 27)
        )


        # -----------------------------
        # CURRENT ORDER PANEL
        # -----------------------------

        pygame.draw.rect(
            screen,
            WHITE,
            (30, 110, 550, 400)
        )


        order_title = large_font.render(
            "CURRENT ORDER",
            True,
            DARK_BROWN
        )

        screen.blit(
            order_title,
            (55, 135)
        )


        order_text = normal_font.render(
            current_order,
            True,
            DARK_BROWN
        )

        screen.blit(
            order_text,
            (55, 190)
        )


        # Recipe
        recipe_steps = menu[current_order]

        y_position = 250

        for number, step in enumerate(
            recipe_steps,
            start=1
        ):

            step_text = normal_font.render(
                f"{number}. {step}",
                True,
                DARK_BROWN
            )

            screen.blit(
                step_text,
                (75, y_position)
            )

            y_position += 40


        # -----------------------------
        # ORDER QUEUE
        # -----------------------------

        pygame.draw.rect(
            screen,
            WHITE,
            (610, 110, 560, 400)
        )


        queue_title = large_font.render(
            "ORDER QUEUE",
            True,
            DARK_BROWN
        )

        screen.blit(
            queue_title,
            (635, 135)
        )


        order_number = 1

        y_position = 200

        for order in order_queue:

            order_text = normal_font.render(
                f"{order_number}. {order}",
                True,
                DARK_BROWN
            )

            screen.blit(
                order_text,
                (650, y_position)
            )

            order_number += 1

            y_position += 50


        # -----------------------------
        # BUTTONS
        # -----------------------------

        for action, button_rect in buttons:

            pygame.draw.rect(
                screen,
                LIGHT_BROWN,
                button_rect
            )

            button_text = normal_font.render(
                action,
                True,
                DARK_BROWN
            )

            text_rect = button_text.get_rect(
                center=button_rect.center
            )

            screen.blit(
                button_text,
                text_rect)


    # -----------------------------
    # UPDATE DISPLAY
    # -----------------------------

    pygame.display.flip()

    clock.tick(60)


# -----------------------------
# QUIT PYGAME
# -----------------------------

pygame.quit()
sys.exit()