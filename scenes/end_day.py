import pygame
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT
from ui import Button


class EndDayScene:
    def __init__(self, game, stats):
        self.game = game
        self.stats = stats
        self.font_title = pygame.font.SysFont('georgia', 48, bold=True)
        self.font_text = pygame.font.SysFont('georgia', 26)
        self.font_big = pygame.font.SysFont('georgia', 36, bold=True)

        # Кнопки
        btn_w, btn_h = 280, 55
        self.btn_next = Button(
            SCREEN_WIDTH // 2 - btn_w - 10, SCREEN_HEIGHT - 100,
            btn_w, btn_h, 'Следующий день', self.font_text,
            callback=self.next_day
        )
        self.btn_menu = Button(
            SCREEN_WIDTH // 2 + 10, SCREEN_HEIGHT - 100,
            btn_w, btn_h, 'Главное меню', self.font_text,
            callback=self.to_menu
        )

    def next_day(self):
        self.game.change_scene('game')

    def to_menu(self):
        self.game.change_scene('menu')

    def handle_event(self, event):
        self.btn_next.handle_event(event)
        self.btn_menu.handle_event(event)

    def draw(self, surface):
        # Затемнение фона
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        # Панель статистики
        panel_w, panel_h = 600, 450
        panel = pygame.Rect(
            (SCREEN_WIDTH - panel_w) // 2,
            (SCREEN_HEIGHT - panel_h) // 2 - 30,
            panel_w, panel_h
        )
        pygame.draw.rect(surface, COLORS['panel_bg'], panel)
        pygame.draw.rect(surface, COLORS['gold'], panel, width=3)

        # Заголовок
        title = self.font_title.render('ДЕНЬ ЗАВЕРШЁН', True, COLORS['cream'])
        title_rect = title.get_rect(centerx=panel.centerx, y=panel.y + 20)
        surface.blit(title, title_rect)

        # Разделитель
        pygame.draw.line(surface, COLORS['gold'],
                         (panel.x + 40, panel.y + 80),
                         (panel.x + panel_w - 40, panel.y + 80), 2)

        # Статистика
        rows = [
            ('👥 Обслужено клиентов:', str(self.stats['served'])),
            ('📋 Выполнено заказов:', str(self.stats['orders'])),
            ('❌ Ошибок:', str(self.stats['errors'])),
            ('🚶 Ушло клиентов:', str(self.stats['left'])),
        ]
        y = panel.y + 100
        for label, value in rows:
            lbl = self.font_text.render(label, True, COLORS['cream'])
            val = self.font_text.render(value, True, COLORS['cream'])
            surface.blit(lbl, (panel.x + 40, y))
            surface.blit(val, (panel.x + panel_w - 100, y))
            y += 40

        # Разделитель
        pygame.draw.line(surface, COLORS['gold'],
                         (panel.x + 40, y),
                         (panel.x + panel_w - 40, y), 2)
        y += 20

        # Заработок
        earned_lbl = self.font_text.render('Заработано:', True, COLORS['cream'])
        earned_val = self.font_text.render(
            f"{self.stats['earned']} монет", True, COLORS['cream'])
        surface.blit(earned_lbl, (panel.x + 40, y))
        surface.blit(earned_val, (panel.x + panel_w - 180, y))
        y += 40

        tips_lbl = self.font_text.render('Чаевые:', True, COLORS['cream'])
        tips_val = self.font_text.render(
            f"{self.stats['tips']} монет", True, COLORS['cream'])
        surface.blit(tips_lbl, (panel.x + 40, y))
        surface.blit(tips_val, (panel.x + panel_w - 180, y))
        y += 50

        # Итого
        total = self.stats['earned'] + self.stats['tips']
        total_lbl = self.font_big.render('ИТОГО:', True, COLORS['gold_light'])
        total_val = self.font_big.render(f'{total} монет', True, COLORS['gold_light'])
        surface.blit(total_lbl, (panel.x + 40, y))
        surface.blit(total_val, (panel.x + panel_w - 220, y))

        # Кнопки
        self.btn_next.draw(surface)
        self.btn_menu.draw(surface)