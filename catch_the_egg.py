#!/usr/bin/env python3
"""
Catch the Egg - Pygame

How to play:
- Move the basket with LEFT/RIGHT arrow keys (or A/D). You can also use the mouse.
- Catch falling eggs to score points.
- Missed eggs cost you a life. Lose all lives and it's game over.
- Press R to restart after game over. Press ESC or close the window to quit.

Socratic checkpoints are included as comments throughout the code to help you understand the logic.
"""

import sys
import random
import math
import pygame

# ---------------------------
# 1) Setup
# ---------------------------
pygame.init()
pygame.display.set_caption("Catch the Egg")

# Window size – Socratic: If you increase WIDTH or HEIGHT,
# what other values might you also want to tweak (e.g., basket size, speeds)?
WIDTH, HEIGHT = 480, 640
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (250, 220, 85)
BROWN = (120, 72, 0)
GRAY = (60, 60, 60)
RED = (220, 40, 40)

# Fonts
FONT = pygame.font.SysFont("arial", 24)
BIG = pygame.font.SysFont("arial", 48, bold=True)

# Game tuning – try tweaking these and predict the effect before you run:
BASKET_WIDTH = 80
BASKET_HEIGHT = 20
BASKET_SPEED = 7  # keys
MOUSE_CONTROL = True  # Try True vs False

EGG_RADIUS = 12
EGG_SPAWN_MS = 900   # initial spawn interval (ms)
EGG_MIN_SPAWN_MS = 350
EGG_SPEED_BASE = 3.2
EGG_SPEED_SCALE = 0.04  # extra speed per point of score

LIVES_START = 3
MAX_EGGS_ON_SCREEN = 6  # prevents overwhelming spawns

# ---------------------------
# 2) Entities
# ---------------------------

class Basket:
    """Player basket; represented by a pygame.Rect for easy collision checks."""
    def __init__(self):
        self.rect = pygame.Rect(
            WIDTH // 2 - BASKET_WIDTH // 2,
            HEIGHT - 60,
            BASKET_WIDTH,
            BASKET_HEIGHT
        )

    def update(self, keys):
        # Keyboard movement
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= BASKET_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += BASKET_SPEED

        self.rect.x += dx

        # Optional mouse follow – Socratic: Which control feels more precise?
        if MOUSE_CONTROL:
            mx, _ = pygame.mouse.get_pos()
            self.rect.centerx = mx

        # Clamp to screen
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH

    def draw(self, surf):
        # Draw a simple "basket": rim + body
        # Socratic: Why draw multiple shapes instead of one? (visual affordance)
        rim = pygame.Rect(self.rect.x, self.rect.y, self.rect.w, 6)
        body = pygame.Rect(self.rect.x + 10, self.rect.y + 6, self.rect.w - 20, self.rect.h - 6)
        pygame.draw.rect(surf, BROWN, body, border_radius=6)
        pygame.draw.rect(surf, GRAY, rim, border_radius=3)


class Egg:
    """Falling egg; stored as center (x, y) for ellipse draw, plus speed."""
    def __init__(self, x, speed):
        self.x = x
        self.y = -EGG_RADIUS * 2  # start above screen
        self.speed = speed

    @property
    def rect(self):
        # Approximate the egg with a rectangle for collisions
        return pygame.Rect(int(self.x - EGG_RADIUS), int(self.y - EGG_RADIUS*1.2), EGG_RADIUS*2, int(EGG_RADIUS*2.4))

    def update(self):
        self.y += self.speed

    def draw(self, surf):
        # Draw an "egg" as a tall ellipse
        r = self.rect
        pygame.draw.ellipse(surf, YELLOW, r)


# ---------------------------
# 3) Game Helpers
# ---------------------------

def spawn_egg(score, eggs):
    """Spawn an egg at a random x with difficulty scaling."""
    if len(eggs) >= MAX_EGGS_ON_SCREEN:
        return
    x = random.randint(EGG_RADIUS, WIDTH - EGG_RADIUS)
    # Socratic: What happens to speed as score increases?
    speed = EGG_SPEED_BASE + score * EGG_SPEED_SCALE + random.uniform(-0.5, 0.8)
    eggs.append(Egg(x, speed))

def draw_hud(surf, score, lives):
    text = FONT.render(f"Score: {score}", True, BLACK)
    surf.blit(text, (10, 10))
    lives_text = FONT.render(f"Lives: {lives}", True, BLACK)
    surf.blit(lives_text, (WIDTH - lives_text.get_width() - 10, 10))

def game_over_screen(surf, score):
    # Socratic: What's a good next action for the player here? (Restart/quit)
    title = BIG.render("Game Over", True, RED)
    prompt = FONT.render("Press R to restart or ESC to quit", True, BLACK)
    final = FONT.render(f"Final Score: {score}", True, BLACK)
    surf.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 80))
    surf.blit(final, (WIDTH//2 - final.get_width()//2, HEIGHT//2 - 20))
    surf.blit(prompt, (WIDTH//2 - prompt.get_width()//2, HEIGHT//2 + 30))

# ---------------------------
# 4) Main Game Loop
# ---------------------------

def run_game():
    basket = Basket()
    eggs = []
    score = 0
    lives = LIVES_START

    spawn_timer = 0
    spawn_interval = EGG_SPAWN_MS
    running = True
    game_over = False

    while running:
        dt = clock.tick(60)  # milliseconds per frame
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if game_over and event.key == pygame.K_r:
                    # Restart
                    return True  # signal to outer loop to restart

        keys = pygame.key.get_pressed()

        # Update
        if not game_over:
            basket.update(keys)
            # Spawn logic – Socratic: What two knobs regulate difficulty here?
            spawn_timer += dt
            # Decrease spawn interval slowly as score rises (to a floor)
            target_interval = max(EGG_MIN_SPAWN_MS, EGG_SPAWN_MS - score * 10)
            # Smoothly approach target interval
            spawn_interval = 0.95 * spawn_interval + 0.05 * target_interval

            if spawn_timer >= spawn_interval:
                spawn_timer = 0
                spawn_egg(score, eggs)

            # Update eggs
            for egg in eggs[:]:
                egg.update()

                # Check catch – Socratic: Which is simpler: rect overlap or distance?
                if egg.rect.colliderect(basket.rect):
                    score += 1
                    eggs.remove(egg)
                    continue

                # Missed egg
                if egg.y - EGG_RADIUS > HEIGHT:
                    lives -= 1
                    eggs.remove(egg)
                    if lives <= 0:
                        game_over = True

        # Draw
        screen.fill(WHITE)
        for egg in eggs:
            egg.draw(screen)
        basket.draw(screen)
        draw_hud(screen, score, lives)

        if game_over:
            game_over_screen(screen, score)

        pygame.display.flip()

    return False  # window closed or ESC pressed

# ---------------------------
# 5) Program Entry
# ---------------------------
if __name__ == "__main__":
    # Outer loop so we can restart cleanly with R.
    while True:
        again = run_game()
        if not again:
            break
    pygame.quit()
    sys.exit()
