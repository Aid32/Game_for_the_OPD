import pygame
import sys
from constants import *
from settings import settings_menu
from utils import get_video_frame, draw_text_with_outline

pygame.init()

# ========== ШРИФТЫ ==========
font = pygame.font.Font(FONT_PATH, 30)
font_big = pygame.font.Font(FONT_PATH, 60)
font_medium = pygame.font.Font(FONT_PATH, 40)
font_small = pygame.font.Font(FONT_PATH, 20)

# ========== РЕСУРСЫ ==========
menu_bg = pygame.image.load(MENU_BG_IMAGE)
menu_bg = pygame.transform.scale(menu_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
btn_play_img = pygame.image.load(BTN_PLAY)
btn_settings_img = pygame.image.load(BTN_SETTINGS)
btn_quit_img = pygame.image.load(BTN_QUIT)

class Button:
    def __init__(self, x, y, width, height, text, image=None, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.image = image
        self.action = action
        self.hovered = False

    def draw(self, surface):
        if self.image:
            img = pygame.transform.scale(self.image, (self.rect.width, self.rect.height))
            if self.hovered:
                img.set_alpha(200)
            surface.blit(img, (self.rect.x, self.rect.y))

        text_surface = font.render(self.text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered and self.action:
                return self.action()
        return None



def start_game():
    return "game"


def open_settings():
    return "settings"


def quit_game():
    pygame.quit()
    sys.exit()


# ==================== ГЛАВНОЕ МЕНЮ ====================
def main_menu(screen, clock, sound_manager):
    play_btn = Button(300, 250, 300, 80, "ИГРАТЬ", btn_play_img, start_game)
    settings_btn = Button(300, 360, 300, 80, "НАСТРОЙКИ", btn_settings_img, open_settings)
    quit_btn = Button(300, 470, 300, 80, "ВЫХОД", btn_quit_img, quit_game)

    while True:
        screen.blit(menu_bg, (0, 0))

        title = font.render("КОТ-ПРОКАЗНИК", True, (255, 255, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 120))
        screen.blit(title, title_rect)

        play_btn.draw(screen)
        settings_btn.draw(screen)
        quit_btn.draw(screen)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            result = play_btn.handle_event(event)
            if result == "game":
                return

            result = settings_btn.handle_event(event)
            if result == "settings":
                settings_menu(screen, clock, sound_manager)

            quit_btn.handle_event(event)

        clock.tick(30)


# ==================== МЕНЮ ПОБЕДЫ ====================
def show_victory_screen(screen, clock, score, current_mischief, total_mischief):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(200)
    overlay.fill((0, 0, 0))

    btn_width = 240
    btn_height = 45
    btn_continue = pygame.Rect(SCREEN_WIDTH // 2 - btn_width // 2, 390, btn_width, btn_height)
    btn_menu = pygame.Rect(SCREEN_WIDTH // 2 - btn_width // 2, 455, btn_width, btn_height)

    while True:
        screen.blit(overlay, (0, 0))

        draw_text_with_outline(screen, "🎉 ПОБЕДА!", font_big,
                               SCREEN_WIDTH // 2 - 130, 150, (255, 215, 0))
        draw_text_with_outline(screen, f"Очки: {score}", font_medium,
                               SCREEN_WIDTH // 2 - 70, 240, (255, 255, 255))
        draw_text_with_outline(screen, f"Пакости: {current_mischief}/{total_mischief}", font_medium,
                               SCREEN_WIDTH // 2 - 130, 290, (200, 200, 200))

        mouse_pos = pygame.mouse.get_pos()

        # Кнопка "Следующий уровень"
        btn_color = (100, 200, 100) if btn_continue.collidepoint(mouse_pos) else (50, 150, 50)
        pygame.draw.rect(screen, btn_color, btn_continue)
        pygame.draw.rect(screen, (255, 255, 255), btn_continue, 2)
        draw_text_with_outline(screen, "СЛЕДУЮЩИЙ УРОВЕНЬ", font_small,
                               btn_continue.x + 6, btn_continue.y + 10, (255, 255, 255))

        # Кнопка "Главное меню"
        btn_color = (200, 100, 100) if btn_menu.collidepoint(mouse_pos) else (150, 50, 50)
        pygame.draw.rect(screen, btn_color, btn_menu)
        pygame.draw.rect(screen, (255, 255, 255), btn_menu, 2)
        draw_text_with_outline(screen, "ГЛАВНОЕ МЕНЮ", font_small,
                               btn_menu.x + 20, btn_menu.y + 10, (255, 255, 255))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_continue.collidepoint(mouse_pos):
                    return "next_level"
                if btn_menu.collidepoint(mouse_pos):
                    return "main_menu"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "main_menu"

        clock.tick(30)


# ==================== МЕНЮ ПРОИГРЫША ====================
def show_game_over_screen(screen, clock, score, current_mischief, total_mischief):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(200)
    overlay.fill((0, 0, 0))

    btn_width = 250
    btn_height = 50
    btn_retry = pygame.Rect(SCREEN_WIDTH // 2 - btn_width // 2, 350, btn_width, btn_height)
    btn_menu = pygame.Rect(SCREEN_WIDTH // 2 - btn_width // 2, 420, btn_width, btn_height)

    while True:
        screen.blit(overlay, (0, 0))

        draw_text_with_outline(screen, "💀 ПРОИГРЫШ!", font_big,
                               SCREEN_WIDTH // 2 - 170, 130, (255, 50, 50))
        draw_text_with_outline(screen, f"Очки: {score}", font_medium,
                               SCREEN_WIDTH // 2 - 80, 230, (255, 255, 255))
        draw_text_with_outline(screen, f"Пакости: {current_mischief}/{total_mischief}", font_small,
                               SCREEN_WIDTH // 2 - 130, 280, (200, 200, 200))

        mouse_pos = pygame.mouse.get_pos()

        # Кнопка "Повторить"
        btn_color = (100, 200, 100) if btn_retry.collidepoint(mouse_pos) else (50, 150, 50)
        pygame.draw.rect(screen, btn_color, btn_retry)
        pygame.draw.rect(screen, (255, 255, 255), btn_retry, 2)
        draw_text_with_outline(screen, "ПОВТОРИТЬ", font_small,
                               btn_retry.x + 40, btn_retry.y + 10, (255, 255, 255))

        # Кнопка "Главное меню"
        btn_color = (200, 100, 100) if btn_menu.collidepoint(mouse_pos) else (150, 50, 50)
        pygame.draw.rect(screen, btn_color, btn_menu)
        pygame.draw.rect(screen, (255, 255, 255), btn_menu, 2)
        draw_text_with_outline(screen, "ГЛАВНОЕ МЕНЮ", font_small,
                               btn_menu.x + 40, btn_menu.y + 10, (255, 255, 255))

        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_retry.collidepoint(mouse_pos):
                    return "retry"
                if btn_menu.collidepoint(mouse_pos):
                    return "main_menu"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "main_menu"

        clock.tick(30)