import pygame
import sys
from constants import SCREEN_WIDTH, SCREEN_HEIGHT
from level_selector import level_selector
from settings import settings_menu


class PauseMenu:
    def __init__(self, screen, clock, sound_manager):
        self.screen = screen
        self.clock = clock
        self.sound_manager = sound_manager

        # ========== ШРИФТЫ И ФОН ==========
        self.font = pygame.font.Font('Font/ofont.ru_Warm Pixel.ttf', 30)
        self.font_small = pygame.font.Font('Font/ofont.ru_Warm Pixel.ttf', 20)
        self.overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.overlay.set_alpha(180)
        self.overlay.fill((0, 0, 0))
        self.last_frame = None

        # ========== КНОПКИ ==========
        self.buttons = []
        self.create_buttons()
        self.selected_button = 0
        self.running = True

    def set_background(self, frame):
        self.last_frame = frame.copy()

    def create_buttons(self):
        btn_width = 250
        btn_height = 50
        center_x = SCREEN_WIDTH // 2 - btn_width // 2
        self.buttons = [
            {"rect": pygame.Rect(center_x, 150, btn_width, btn_height), "text": "ПРОДОЛЖИТЬ", "action": "resume"},
            {"rect": pygame.Rect(center_x, 210, btn_width, btn_height), "text": "ВЫБОР УРОВНЯ", "action": "levels"},
            {"rect": pygame.Rect(center_x, 270, btn_width, btn_height), "text": "НАСТРОЙКИ", "action": "settings"},
            {"rect": pygame.Rect(center_x, 330, btn_width, btn_height), "text": "ГЛАВНОЕ МЕНЮ", "action": "main_menu"},
        ]

    def draw(self):
        # Фон
        if self.last_frame:
            self.screen.blit(self.last_frame, (0, 0))
        self.screen.blit(self.overlay, (0, 0))

        # Заголовок
        title = self.font.render("ПАУЗА", True, (255, 255, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)

        # Кнопки
        mouse_pos = pygame.mouse.get_pos()
        for btn in self.buttons:
            hovered = btn["rect"].collidepoint(mouse_pos)
            color = (150, 150, 150) if hovered else (80, 80, 80)
            pygame.draw.rect(self.screen, color, btn["rect"])
            pygame.draw.rect(self.screen, (255, 255, 255), btn["rect"], 2)

            text = self.font_small.render(btn["text"], True, (255, 255, 255))
            text_rect = text.get_rect(center=btn["rect"].center)
            self.screen.blit(text, text_rect)

        # Подсказка
        hint = self.font_small.render("ESC - продолжить", True, (200, 200, 200))
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        self.screen.blit(hint, hint_rect)

    def handle_event(self, event):
        # Управление клавиатурой
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "resume"

            if event.key == pygame.K_DOWN:
                self.selected_button = (self.selected_button + 1) % len(self.buttons)
            elif event.key == pygame.K_UP:
                self.selected_button = (self.selected_button - 1) % len(self.buttons)
            elif event.key == pygame.K_RETURN:
                return self.buttons[self.selected_button]["action"]

        # Управление мышью
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pygame.mouse.get_pos()
            for btn in self.buttons:
                if btn["rect"].collidepoint(mouse_pos):
                    return btn["action"]

        return None

    def run(self):
        while self.running:
            self.draw()
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                result = self.handle_event(event)

                if result == "resume":
                    return "resume"
                elif result == "levels":
                    level_result = level_selector(self.screen, self.clock)
                    if level_result:
                        return level_result
                elif result == "settings":
                    settings_menu(self.screen, self.clock, self.sound_manager)
                    self.create_buttons()
                elif result == "main_menu":
                    return "main_menu"

            self.clock.tick(30)