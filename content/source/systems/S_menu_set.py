
import pygame

WHITE = (240, 240, 240)
DARK = (25, 28, 36)
GRAY = (100, 100, 110)
ACCENT = (75, 165, 175)
HOVER = (95, 190, 200)

font = pygame.font.SysFont("consolas", 22)
title_font = pygame.font.SysFont("consolas", 38, bold=True)

resolutions = [
    (800, 600),
    (1024, 768),
    (1280, 720),
    (1600, 900)
]

resolution_index = 0
fps_options = [30, 60, 120, 144, 240]
fps_index = 1

fullscreen = False
volume = 0.5
FPS = 60

# Кнопки
resolution_button = pygame.Rect(300, 190, 200, 45)
fullscreen_button = pygame.Rect(300, 260, 200, 45)
fps_button = pygame.Rect(300, 330, 200, 45)
volume_slider = pygame.Rect(300, 420, 200, 8)
back_button = pygame.Rect(300, 490, 200, 45)


def handle_event(event):

    global resolution_index
    global fullscreen, FPS, fps_index, volume

    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

        if resolution_button.collidepoint(event.pos):

            resolution_index = (resolution_index + 1) % len(resolutions)

            if not fullscreen:
                pygame.display.set_mode(resolutions[resolution_index])

        elif fullscreen_button.collidepoint(event.pos):

            fullscreen = not fullscreen

            if fullscreen:
                pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            else:
                pygame.display.set_mode(resolutions[resolution_index])

        elif fps_button.collidepoint(event.pos):

            fps_index = (fps_index + 1) % len(fps_options)
            FPS = fps_options[fps_index]

        elif volume_slider.inflate(0, 30).collidepoint(event.pos):

            volume = max(0, min(1,
                (event.pos[0] - volume_slider.x) / volume_slider.width
            ))

            pygame.mixer.music.set_volume(volume)

        elif back_button.collidepoint(event.pos):
            return "main"

    if event.type == pygame.MOUSEMOTION:

        if pygame.mouse.get_pressed()[0]:

            if volume_slider.inflate(0, 30).collidepoint(event.pos):

                volume = max(0, min(1,
                    (event.pos[0] - volume_slider.x) / volume_slider.width
                ))

                pygame.mixer.music.set_volume(volume)

    return None


def draw(screen):

    mouse = pygame.mouse.get_pos()

    screen_width, screen_height = screen.get_size()

    title = title_font.render("SETTINGS", True, WHITE)
    screen.blit(title, title.get_rect(
        center=(screen_width // 2, 110)
    ))

    # Разрешение
    resolution_text = font.render(
        f"{resolutions[resolution_index][0]} x {resolutions[resolution_index][1]}",
        True, WHITE
    )

    pygame.draw.rect(screen, DARK, resolution_button, border_radius=6)
    screen.blit(resolution_text, resolution_text.get_rect(
        center=resolution_button.center
    ))

    # Полноэкранный режим
    fullscreen_text = font.render(
        f"Fullscreen: {'ON' if fullscreen else 'OFF'}",
        True, WHITE
    )

    pygame.draw.rect(screen, DARK, fullscreen_button, border_radius=6)
    screen.blit(fullscreen_text, fullscreen_text.get_rect(
        center=fullscreen_button.center
    ))

    # FPS
    fps_text = font.render(f"FPS: {FPS}", True, WHITE)

    pygame.draw.rect(screen, DARK, fps_button, border_radius=6)
    screen.blit(fps_text, fps_text.get_rect(
        center=fps_button.center
    ))

    # Громкость
    volume_text = font.render(
        f"Volume: {int(volume * 100)}%", True, WHITE
    )

    screen.blit(volume_text, (300, 380))

    pygame.draw.rect(screen, GRAY, volume_slider, border_radius=5)

    slider_width = int(volume_slider.width * volume)

    pygame.draw.rect(
        screen, ACCENT,
        (volume_slider.x, volume_slider.y, slider_width, 8),
        border_radius=5
    )

    pygame.draw.circle(
        screen, WHITE,
        (volume_slider.x + slider_width, volume_slider.centery), 9
    )

    # Назад
    back_color = HOVER if back_button.collidepoint(mouse) else DARK

    pygame.draw.rect(screen, back_color, back_button, border_radius=6)

    back_text = font.render("BACK", True, WHITE)
    screen.blit(back_text, back_text.get_rect(
        center=back_button.center
    ))
