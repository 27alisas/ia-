import pygame
import sys

# ------------------------------------
# Initialize Pygame
# ------------------------------------
pygame.init()

# ------------------------------------
# Window Settings
# ------------------------------------
WIDTH = 1200
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cafe Rush")

clock = pygame.time.Clock()

# ------------------------------------
# Colours
# ------------------------------------
CREAM = (245, 236, 220)

# ------------------------------------
# Main Game Loop
# ------------------------------------
running = True

while running:

    # Check events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    # Draw background
    screen.fill(CREAM)

    # Update screen
    pygame.display.flip()

    # Run at 60 FPS
    clock.tick(60)

pygame.quit()
sys.exit()