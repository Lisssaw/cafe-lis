import pygame
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT


class OrderMenu:
    """Экран выбора блюд при приёме заказа."""
    def __init__(self, dishes):
        self.dishes = dishes
        self.selected = []
        self.visible = False
        self.font = pygame.font.SysFont('georgia', 22)
        self.font_big = pygame.font.SysFont('georgia', 30, bold=True)

    def open(self):
        self.selected = []
        self.visible = True

    def close(self):
        self.visible = False

    def handle_event(self, event):
        if not self.visible or event.type != pygame.MOUSEBUTTONDOWN:
            return None
        for i, dish in enumerate(self.dishes):
            row = pygame.Rect(SCREEN_WIDTH // 2 - 250, 200 + i * 50, 500, 40)
            if row.collidepoint(event.pos):
                if dish in self.selected:
                    self.selected.remove(dish)
                else:
                    self.selected.append(dish)
        # Кнопка «Подтвердить»
        ok = pygame.Rect(SCREEN_WIDTH // 2 - 100, 560, 200, 50)
        if ok.collidepoint(event.pos):
            return list(self.selected)
        # Кнопка «Отмена»
        cancel = pygame.Rect(SCREEN_WIDTH // 2 - 100, 620, 200, 40)
        if cancel.collidepoint(event.pos):
            return []
        return None

    def draw(self, surface):
        if not self.visible:
            return
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(SCREEN_WIDTH // 2 - 300, 120, 600, 560)
        pygame.draw.rect(surface, COLORS['panel_bg'], panel, border_radius=12)
        pygame.draw.rect(surface, COLORS['gold'], panel, width=3, border_radius=12)

        title = self.font_big.render('Выберите блюда', True, COLORS['gold_light'])
        surface.blit(title, (title.get_rect(center=(SCREEN_WIDTH // 2, 160)).center))

        for i, dish in enumerate(self.dishes):
            row = pygame.Rect(SCREEN_WIDTH // 2 - 250, 200 + i * 50, 500, 40)
            bg = COLORS['red_dark'] if dish in self.selected else (40, 30, 60)
            pygame.draw.rect(surface, bg, row, border_radius=6)
            pygame.draw.rect(surface, COLORS['gold'], row, width=1, border_radius=6)
            label = f'{dish.name}  —  {dish.price} монет  ({dish.cook_time // 1000}с)'
            txt = self.font.render(label, True, COLORS['cream'])
            surface.blit(txt, (row.x + 15, row.y + 8))

        ok = pygame.Rect(SCREEN_WIDTH // 2 - 100, 560, 200, 50)
        pygame.draw.rect(surface, COLORS['red'], ok, border_radius=8)
        pygame.draw.rect(surface, COLORS['gold'], ok, width=2, border_radius=8)
        ok_t = self.font_big.render('Подтвердить', True, COLORS['cream'])
        surface.blit(ok_t, (ok_t.get_rect(center=ok.center).center))

        cancel = pygame.Rect(SCREEN_WIDTH // 2 - 100, 620, 200, 40)
        pygame.draw.rect(surface, COLORS['panel_bg'], cancel, border_radius=8)
        pygame.draw.rect(surface, COLORS['gold'], cancel, width=2, border_radius=8)
        c_t = self.font.render('Отмена', True, COLORS['cream'])
        surface.blit(c_t, (c_t.get_rect(center=cancel.center).center))