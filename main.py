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

coffee_button = pygame.Rect(250, 560, 200, 70)
milk_button = pygame.Rect(500, 560, 200, 70)
serve_button = pygame.Rect(750, 560, 200, 70)

# -----------------------------
# RECIPE
# -----------------------------

latte_recipe = [
    "COFFEE",
    "MILK",
    "SERVE"
]

current_step = 0

score = 0 

# -----------------------------
# VALIDATE STEP FUNCTION
# -----------------------------

def validate_step(action):
    global current_step
    global score

    # Check if the recipe is already complete
    if current_step >= len(latte_recipe):
        print("ORDER ALREADY COMPLETE!")
        return

    # Find the step the player is supposed to do
    expected_action = latte_recipe[current_step]

    # Check whether the player's action is correct
    if action == expected_action:

        print("CORRECT!")

        score += 10
        current_step += 1

        # Check if the entire recipe has been completed
        if current_step >= len(latte_recipe):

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

    # Check for events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            mouse_x, mouse_y = event.pos

            if coffee_button.collidepoint(mouse_x, mouse_y):
                validate_step("COFFEE")
            elif milk_button.collidepoint(mouse_x, mouse_y):
                validate_step("MILK")
            elif serve_button.collidepoint(mouse_x, mouse_y):
                validate_step("SERVE")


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
    latte_text = normal_font.render(
        "☕ Latte",
        True,
        DARK_BROWN
    )

    screen.blit(
        latte_text,
        (55, 190)
    )


    # Recipe steps
    step1 = normal_font.render(
        "1. Add coffee",
        True,
        DARK_BROWN
    )

    step2 = normal_font.render(
        "2. Add milk",
        True,
        DARK_BROWN
    )

    step3 = normal_font.render(
        "3. Serve",
        True,
        DARK_BROWN
    )

    screen.blit(step1, (75, 250))
    screen.blit(step2, (75, 290))
    screen.blit(step3, (75, 330))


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
    # DRAW BUTTONS
    # -----------------------------

    buttons = [
        ("COFFEE", 250),
        ("MILK", 500),
        ("SERVE", 750)
    ]

    for button_text, x_position in buttons:

        pygame.draw.rect(
            screen,
            LIGHT_BROWN,
            (x_position, 560, 200, 70)
        )

        text = normal_font.render(
            button_text,
            True,
            DARK_BROWN
        )

        text_rect = text.get_rect(
            center=(x_position + 100, 595)
        )

        screen.blit(
            text,
            text_rect
        )


    # Update display
    pygame.display.flip()

    # Limit game to 60 FPS
    clock.tick(60)


# -----------------------------
# QUIT PYGAME
# -----------------------------

pygame.quit()
sys.exit()