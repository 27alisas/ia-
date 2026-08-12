import pygame
import sys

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
current_order = "Sandwich"

current_step = 0

score = 0 

# -----------------------------
# VALIDATE STEP FUNCTION
# -----------------------------

def validate_step(action):
    global current_step
    global score

    # Check if the recipe is already complete
    if current_step >= len(menu[current_order]):
        print("ORDER ALREADY COMPLETE!")
        return

    # Find the step the player is supposed to do
    expected_action = menu[current_order][current_step]

    # Check whether the player's action is correct
    if action == expected_action:

        print("CORRECT!")

        score += 10
        current_step += 1

        # Check if the entire recipe has been completed
        if current_step >= len(menu[current_order]):

            print("ORDER COMPLETE!")

            score += 20

    else:

        print("WRONG STEP!")

        score -= 5

    print("Score:", score)

# -----------------------------
# MAIN GAME LOOP
# -----------------------------

running = True

while running:
    # Create buttons based on the current recipe
    recipe_steps = menu[current_order]

    button_width = 200
    button_height = 70
    button_gap = 30

    start_x = 100
    button_y = 560

    buttons = []

    for step_number, action in enumerate(recipe_steps):

        x_position = start_x + step_number * (button_width + button_gap)

        button_rect = pygame.Rect(
            x_position,
            button_y,
            button_width,
            button_height
        )

        buttons.append((action, button_rect))

    # Check for events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            mouse_x, mouse_y = event.pos

            for action, button_rect in buttons:

                if button_rect.collidepoint(mouse_x, mouse_y):

                    validate_step(action)


    # -----------------------------
    # DRAW BACKGROUND
    # -----------------------------

    screen.fill(CREAM)


    # -----------------------------
    # DRAW TOP BAR
    # -----------------------------

    pygame.draw.rect(
        screen,
        BROWN,
        (0, 0, WIDTH, 80)
    )


    # Title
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
    # DRAW CURRENT ORDER PANEL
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


    # Current order
    order_text = normal_font.render(
        current_order,
        True,
        DARK_BROWN
    )

    screen.blit(
        order_text,
        (55, 190)
    )


    # Recipe steps
    recipe_steps = menu[current_order]

    y_position = 250

    for number, step in enumerate(recipe_steps, start=1):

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
    # DRAW ORDER QUEUE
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


    orders = [
        "1. Latte",
        "2. Sandwich",
        "3. Iced Tea"
    ]

    y_position = 200

    for order in orders:

        order_text = normal_font.render(
            order,
            True,
            DARK_BROWN
        )

        screen.blit(
            order_text,
            (650, y_position)
        )

        y_position += 50

    # -----------------------------
    # DRAW DYNAMIC BUTTONS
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
            text_rect
        )

    pygame.display.flip()
    clock.tick(60)


# -----------------------------
# QUIT PYGAME
# -----------------------------

pygame.quit()
sys.exit()