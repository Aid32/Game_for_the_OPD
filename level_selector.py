import pygame
import sys
from constants import SCREEN_WIDTH, SCREEN_HEIGHT
from levels import LEVELS


def level_selector(screen, clock):
    # ========== ШРИФТЫ И ФОН ==========
    font = pygame.font.Font('Font/ofont.ru_Warm Pixel.ttf', 30)
    font_small = pygame.font.Font('Font/ofont.ru_Warm Pixel.ttf', 20)
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0, 0, 0))

    # ========== КНОПКИ УРОВНЕЙ ==========
    level_buttons = []
    btn_w, btn_h = 200, 60
    start_x = (SCREEN_WIDTH - btn_w * 2 - 50) // 2
    start_y = 150

    for i, level in enumerate(LEVELS):
        row, col = i // 2, i % 2
        x = start_x + col * (btn_w + 50)
        y = start_y + row * (btn_h + 30)
        level_buttons.append({
            "rect": pygame.Rect(x, y, btn_w, btn_h),
            "level": level,
            "text": f"{level['id']}. {level['name']}"
        })

    # ========== КНОПКА НАЗАД ==========
    back_btn = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 80, 200, 50)


    while True:
        screen.blit(overlay, (0, 0))

        # Заголовок
        title = font.render("ВЫБОР УРОВНЯ", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 60)))

        # Кнопки уровней
        mouse_pos = pygame.mouse.get_pos()
        for btn in level_buttons:
            hovered = btn["rect"].collidepoint(mouse_pos)
            color = (100, 150, 200) if hovered else (60, 80, 100)
            pygame.draw.rect(screen, color, btn["rect"])
            pygame.draw.rect(screen, (255, 255, 255), btn["rect"], 2)
            text = font_small.render(btn["text"], True, (255, 255, 255))
            screen.blit(text, text.get_rect(center=btn["rect"].center))

        # Кнопка назад
        hovered = back_btn.collidepoint(mouse_pos)
        color = (150, 100, 100) if hovered else (80, 50, 50)
        pygame.draw.rect(screen, color, back_btn)
        pygame.draw.rect(screen, (255, 255, 255), back_btn, 2)
        text = font_small.render("НАЗАД", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=back_btn.center))

        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for btn in level_buttons:
                    if btn["rect"].collidepoint(mouse_pos):
                        return btn["level"]["id"]
                if back_btn.collidepoint(mouse_pos):
                    return None

        clock.tick(30)