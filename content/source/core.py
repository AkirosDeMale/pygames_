import pygame
import sys

from libs_constantas.col import col
from registers.object_data import goal_rect, TILE_SIZE
from registers.player_data import player_rect, PLAYER_SIZE, PLAYER_SPEED
from registers.map import MAP, generate_map\
from menus import settings

pygame.init()

FPS = 60
clock = pygame.time.Clock()

font = pygame.font.SysFont("consolas", 22, bold=True)
walls = []
hazard = []
boloto = []

ACTUAL_PLY_SPEED = PLAYER_SPEED
player_col = col["player"]
was_in_boloto = False

SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("The Game")

walls.clear()

def make_map_colliders():
    global player_rect, goal_rect

    for row_idx, row in enumerate(MAP):
        for col_idx, cell in enumerate(row):
            x = col_idx * TILE_SIZE
            y = row_idx * TILE_SIZE

            if cell == "W":
                walls.append(pygame.Rect(x, y, TILE_SIZE, TILE_SIZE))
            elif cell == "P":
                offset = (TILE_SIZE - PLAYER_SIZE) // 2
                player_rect = pygame.Rect(
                    x + offset, y + offset, PLAYER_SIZE, PLAYER_SIZE
                )
            elif cell == "G":
                goal_rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)

            elif cell == "L":
                hazard.append(pygame.Rect(x, y, TILE_SIZE, TILE_SIZE))
            elif cell == "B":
                boloto.append(pygame.Rect(x, y, TILE_SIZE, TILE_SIZE))

make_map_colliders()
is_level_completed = False
is_running = True

while is_running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            is_running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and is_level_completed:
                for row_idx, row in enumerate(MAP):
                    for col_idx, cell in enumerate(row):
                        if cell == "P":
                            offset = (TILE_SIZE - PLAYER_SIZE) // 2
                            player_rect.topleft = (
                                col_idx * TILE_SIZE + offset,
                                row_idx * TILE_SIZE + offset,
                            )
                            MAP = generate_map()
                            walls.clear()
                            hazard.clear()
                            boloto.clear()
                            make_map_colliders()
                            break
                is_level_completed = False

    if not is_level_completed:
        keys = pygame.key.get_pressed()
        dx = dy = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= ACTUAL_PLY_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += ACTUAL_PLY_SPEED
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= ACTUAL_PLY_SPEED
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += ACTUAL_PLY_SPEED

        player_rect.x += dx
        for wall in walls:
            if player_rect.colliderect(wall):
                if dx > 0:
                    player_rect.right = wall.left
                elif dx < 0:
                    player_rect.left = wall.right

        player_rect.y += dy
        for wall in walls:
            if player_rect.colliderect(wall):
                if dy > 0:
                    player_rect.bottom = wall.top
                elif dy < 0:
                    player_rect.top = wall.bottom

        for lava in hazard:
            if player_rect.colliderect(lava):
                for row_idx, row in enumerate(MAP):
                    for col_idx, cell in enumerate(row):
                        if cell == "P":
                            offset = (TILE_SIZE - PLAYER_SIZE) // 2
                            player_rect.topleft = (
                                col_idx * TILE_SIZE + offset,
                                row_idx * TILE_SIZE + offset,
                            )
                            break


        in_boloto = any(player_rect.colliderect(bolotto) for bolotto in boloto)

        if in_boloto:
            ACTUAL_PLY_SPEED = max(1, PLAYER_SPEED // 2)
            player_col = col["player_effect_boloto"]
        else:
            ACTUAL_PLY_SPEED = PLAYER_SPEED
            player_col = col["player"]

        if in_boloto and not was_in_boloto:
            print(f"Player speed reduced to {ACTUAL_PLY_SPEED} due to boloto effect.")
        elif not in_boloto and was_in_boloto:
            print(f"Player speed restored to {ACTUAL_PLY_SPEED}.")

        was_in_boloto = in_boloto

        if goal_rect and player_rect.colliderect(goal_rect):
            is_level_completed = True

    screen.fill(col["bg"])

    for wall in walls:
        pygame.draw.rect(screen, col["wall"], wall)
        pygame.draw.rect(screen, col["wall_border"], wall, width=1)

    for lava in hazard:
        pygame.draw.rect(screen, col["danger"], lava)
        pygame.draw.rect(screen, col["danger_border"], lava, width=1)

    for bolotto in boloto:
        pygame.draw.rect(screen, col["boloto"], bolotto)
        pygame.draw.rect(screen, col["boloto_border"], bolotto, width=1)

    if goal_rect:
        pygame.draw.rect(screen, col["goal"], goal_rect, border_radius=4)

    pygame.draw.rect(screen, player_col, player_rect, border_radius=6)

    if is_level_completed:
        win_surf = font.render(
            "УРОВЕНЬ ПРОЙДЕН! Нажмите R для рестарта",
            True,
            col["text"],
        )
        banner_rect = win_surf.get_rect(center=(SCREEN_WIDTH // 2, 30))
        pygame.draw.rect(
            screen, (20, 30, 40), banner_rect.inflate(20, 10), border_radius=6
        )
        screen.blit(win_surf, banner_rect)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
