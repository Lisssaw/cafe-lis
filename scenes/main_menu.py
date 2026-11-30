import pygame
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT, ASSETS
from ui import Button, Transition


def draw_text_with_shadow(surface, text, font, x, y, fill_color,
                         shadow_color=(0, 0, 0), shadow_offset=3, shadow_alpha=140):
    """Рисует текст с мягкой тенью (без обводки)."""
    shadow_surf = font.render(text, True, shadow_color)
    shadow_surf.set_alpha(shadow_alpha)
    surface.blit(shadow_surf, (x + shadow_offset, y + shadow_offset))

    main_surf = font.render(text, True, fill_color)
    surface.blit(main_surf, (x, y))


class MainMenu:
    def __init__(self, game):
        self.game = game

        # Шрифты
        try:
            self.font_title = pygame.font.Font('assets/fonts/title.ttf', 90)
            self.font_subtitle = pygame.font.Font('assets/fonts/ui.ttf', 28)  # Чуть крупнее
            self.font_button = pygame.font.Font('assets/fonts/ui.ttf', 32)
            self.font_menu_label = pygame.font.Font('assets/fonts/ui.ttf', 26, bold=True)  # Увеличил
            self.font_small = pygame.font.Font('assets/fonts/ui.ttf', 18)
        except FileNotFoundError:
            self.font_title = pygame.font.SysFont('georgia', 90, bold=True)
            self.font_subtitle = pygame.font.SysFont('georgia', 28)
            self.font_button = pygame.font.SysFont('georgia', 32, bold=True)
            self.font_menu_label = pygame.font.SysFont('georgia', 26, bold=True)
            self.font_small = pygame.font.SysFont('georgia', 18)

        self.transition = Transition()

        # Кнопки меню
        btn_w, btn_h = 320, 65
        btn_x = SCREEN_WIDTH - btn_w - 100
        self.buttons = [
            Button(btn_x, 310, btn_w, btn_h, 'НАЧАТЬ ИГРУ', self.font_button,
                   callback=self.start_game),
            Button(btn_x, 390, btn_w, btn_h, 'ПРОДОЛЖИТЬ', self.font_button),
            Button(btn_x, 470, btn_w, btn_h, 'НАСТРОЙКИ', self.font_button,
                   callback=self.open_settings),
            Button(btn_x, 550, btn_w, btn_h, 'ВЫХОД', self.font_button,
                   callback=self.quit_game),
        ]

        # Надпись "ГЛАВНОЕ МЕНЮ" — по центру над кнопками
        self.btn_center_x = btn_x + btn_w // 2
        self.menu_label_y = 270

        try:
            self.bg = pygame.image.load(ASSETS['bg_menu']).convert()
            self.bg = pygame.transform.scale(self.bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except FileNotFoundError:
            self.bg = None

    def start_game(self):
        self.transition.start(lambda: self.game.change_scene('game'))

    def open_settings(self):
        print("Настройки открыты")

    def quit_game(self):
        self.game.running = False

    def handle_event(self, event):
        if self.transition.active:
            return
        for btn in self.buttons:
            if btn.handle_event(event):
                return

    def draw(self, surface):
        # Фон
        if self.bg:
            surface.blit(self.bg, (0, 0))
        else:
            for y in range(SCREEN_HEIGHT):
                ratio = y / SCREEN_HEIGHT
                r = int(25 + 30 * ratio)
                g = int(18 + 20 * ratio)
                b = int(45 + 40 * ratio)
                pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        # === НАЗВАНИЕ ИГРЫ — белый текст с тенью ===
        draw_text_with_shadow(surface, 'Нефритовые', self.font_title,
                              60, 60,
                              fill_color=(255, 255, 255),
                              shadow_color=(0, 0, 0),
                              shadow_offset=4,
                              shadow_alpha=180)

        draw_text_with_shadow(surface, 'ЛОЗЫ', self.font_title,
                              60, 155,
                              fill_color=(255, 255, 255),
                              shadow_color=(0, 0, 0),
                              shadow_offset=4,
                              shadow_alpha=180)

        # === ПОДПИСЬ "РЕСТОРАН" — теперь белая с тенью ===
        draw_text_with_shadow(surface, '— РЕСТОРАН —', self.font_subtitle,
                              60, 250,
                              fill_color=(255, 255, 255),
                              shadow_color=(0, 0, 0),
                              shadow_offset=3,
                              shadow_alpha=160)

        # === НАДПИСЬ "ГЛАВНОЕ МЕНЮ" — белая, крупнее, с тенью ===
        menu_text = '— ГЛАВНОЕ МЕНЮ —'
        text_width = self.font_menu_label.size(menu_text)[0]
        label_x = self.btn_center_x - text_width // 2

        draw_text_with_shadow(surface, menu_text, self.font_menu_label,
                              label_x, self.menu_label_y,
                              fill_color=(255, 255, 255),
                              shadow_color=(0, 0, 0),
                              shadow_offset=3,
                              shadow_alpha=160)

        # === КНОПКИ ===
        for btn in self.buttons:
            btn.draw(surface)

        # Переход поверх всего
        self.transition.draw(surface)

    def update(self, dt):
        self.transition.update()