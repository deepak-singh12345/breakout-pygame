import pygame
import sys

# === Setup ===
pygame.init()
pygame.mixer.init()

pygame.mixer.music.load("game_music.mp3")
pygame.mixer.music.play(-1)

font = pygame.font.SysFont(None, 36)

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Breakout")
clock = pygame.time.Clock()

lives = 3
score = 0
game_over = False

# === Paddle ===
paddle_width, paddle_height = 100, 30
paddle_x = (SCREEN_WIDTH - paddle_width) / 2
paddle_y = SCREEN_HEIGHT - paddle_height - 20
paddle_speed = 600

# === Ball ===
ball_radius = 10
ball_x = SCREEN_WIDTH / 2
ball_y = paddle_y - ball_radius
ball_vel_x = 400
ball_vel_y = -400

# === Bricks ===
brick_colors = [
    (255, 0, 0),      # Red
    (255, 165, 0),    # Orange
    (255, 255, 0),    # Yellow
    (0, 255, 0),      # Green
    (0, 255, 255),    # Cyan
]

bricks = []
brick_width = 60
brick_height = 20
rows = 5
cols = 10
padding = 1
offset_top = 50
offset_left = 35

for row in range(rows):
    for col in range(cols):
        x = offset_left + col * (brick_width + padding)
        y = offset_top + row * (brick_height + padding)
        rect = pygame.Rect(x, y, brick_width, brick_height)
        color = brick_colors[row % len(brick_colors)]
        bricks.append({"rect": rect, "color": color})

def reset_ball_and_paddle():
    global ball_x, ball_y, ball_vel_x, ball_vel_y, paddle_x
    ball_x = SCREEN_WIDTH / 2
    ball_y = paddle_y - ball_radius
    ball_vel_x = 400
    ball_vel_y = -400
    paddle_x = (SCREEN_WIDTH - paddle_width) / 2


# === Main Loop ===
running = True
while running:
    dt = clock.tick(60) / 1000.0  # Delta time

    # --- Events ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # --- Paddle Movement ---
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        paddle_x -= paddle_speed * dt
    if keys[pygame.K_RIGHT]:
        paddle_x += paddle_speed * dt

    # Clamp paddle within screen bounds
    paddle_x = max(0, min(paddle_x, SCREEN_WIDTH - paddle_width))

    # --- Ball Movement ---
    ball_x += ball_vel_x * dt
    ball_y += ball_vel_y * dt

    # Update ball rect based on new position
    ball_rect = pygame.Rect(ball_x - ball_radius, ball_y - ball_radius, ball_radius * 2, ball_radius * 2)

    # --- Wall Collisions ---
    if ball_x - ball_radius <= 0 or ball_x + ball_radius >= SCREEN_WIDTH:
        ball_vel_x = -ball_vel_x
    if ball_y - ball_radius <= 0:
        ball_vel_y = -ball_vel_y

    # --- Paddle Collision ---
    if (
        ball_y + ball_radius >= paddle_y and
        paddle_x <= ball_x <= paddle_x + paddle_width and
        ball_vel_y > 0
    ):
        ball_vel_y = -ball_vel_y

    if ball_y - ball_radius > SCREEN_HEIGHT:
        lives -= 1
        if lives <= 0:
            # print("Game Over!")
            # running = False
            game_over = True
        else:
            reset_ball_and_paddle()

    # --- Brick Collisions ---
    for brick in bricks[:]:
        if ball_rect.colliderect(brick["rect"]):
            bricks.remove(brick)
            score += 10

            # Simple bounce logic
            if abs(ball_rect.bottom - brick["rect"].top) < 10 and ball_vel_y > 0:
                ball_vel_y = -ball_vel_y
            elif abs(ball_rect.top - brick["rect"].bottom) < 10 and ball_vel_y < 0:
                ball_vel_y = -ball_vel_y
            else:
                ball_vel_x = -ball_vel_x
            break  # Only handle one brick per frame

    # --- Drawing ---
    screen.fill((0, 0, 0))  # Clear screen

    # Draw paddle
    pygame.draw.rect(screen, (255, 255, 255), (int(paddle_x), int(paddle_y), paddle_width, paddle_height))

    # Draw ball
    pygame.draw.circle(screen, (255, 0, 0), (int(ball_x), int(ball_y)), ball_radius)

    # Draw bricks
    for brick in bricks:
        pygame.draw.rect(screen, brick["color"], brick["rect"])

    lives_text = font.render(f"Lives: {lives}", True, (255, 255, 233))

    text_rect = lives_text.get_rect(topright=(SCREEN_WIDTH -20, 10))

    screen.blit(lives_text, text_rect)

    # --- Draw Score (top-left) ---
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (20, 10))  # 20px from left, 10 from top

    if game_over:
        screen.fill((0,0,0))

        game_over_text = font.render("Game Over!", True, (255, 0, 233))
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT //2 -30))
        screen.blit(game_over_text, game_over_rect)

        #restart instructions
        restart_text = font.render("Press R to Restart", True, (255, 255, 255))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        screen.blit(restart_text, restart_rect)

        pygame.display.flip()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_r]:
            #reset everything
            bricks.clear()
            for row in range(rows):
                for col in range(cols):
                    x = offset_left + col * (brick_width + padding)
                    y = offset_top + row * (brick_height + padding)
                    rect = pygame.Rect(x, y, brick_width, brick_height)
                    color = brick_colors[row % len(brick_colors)]
                    bricks.append({"rect": rect, "color": color})

            lives = 3
            score = 0
            reset_ball_and_paddle()
            game_over = False

        continue

    pygame.display.flip()

pygame.quit()
sys.exit()
