import pygame
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT


class Button:
    def __init__(self, x, y, width, height, text, font, callback=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.callback = callback
        self.hovered = False
        self.animation_offset = 0

    def draw(self, surface):
        if self.hovered:
            self.animation_offset = min(self.animation_offset + 2, 5)
            bg_color = (50, 30, 70)
            border_color = COLORS['gold_light']
            text_color = COLORS['gold_light']
            glow = True
        else:
            self.animation_offset = max(self.animation_offset - 2, 0)
            bg_color = COLORS['panel_bg']
            border_color = COLORS['gold']
            text_color = COLORS['cream']
            glow = False

        draw_rect = self.rect.copy()
        draw_rect.x -= self.animation_offset

        if glow:
            glow_rect = draw_rect.copy()
            glow_rect.inflate_ip(8, 8)
            glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (212, 175, 55, 30), glow_surface.get_rect(), border_radius=12)
            surface.blit(glow_surface, (glow_rect.x, glow_rect.y))

        for i in range(draw_rect.height):
            ratio = i / draw_rect.height
            r = int(bg_color[0] * (1 - ratio * 0.3))
            g = int(bg_color[1] * (1 - ratio * 0.3))
            b = int(bg_color[2] * (1 - ratio * 0.3))
            pygame.draw.line(surface, (r, g, b),
                             (draw_rect.x, draw_rect.y + i),
                             (draw_rect.x + draw_rect.width, draw_rect.y + i))

        pygame.draw.rect(surface, border_color, draw_rect, width=2, border_radius=8)

        corner_size = 8
        corners = [
            (draw_rect.topleft, 1, 1),
            (draw_rect.topright, -1, 1),
            (draw_rect.bottomleft, 1, -1),
            (draw_rect.bottomright, -1, -1)
        ]
        for corner, dx, dy in corners:
            pygame.draw.circle(surface, COLORS['gold_light'],
                               (corner[0] + dx * corner_size, corner[1] + dy * corner_size), 3)

        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=draw_rect.center)
        surface.blit(text_surf, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.callback:
                self.callback()
                return True
        return False


class Transition:
    def __init__(self):
        self.active = False
        self.alpha = 0
        self.target_alpha = 0
        self.speed = 8
        self.callback = None

    def start(self, callback):
        self.active = True
        self.target_alpha = 255
        self.callback = callback

    def update(self):
        if not self.active:
            return

        if self.target_alpha == 255:
            self.alpha = min(self.alpha + self.speed, 255)
            if self.alpha >= 255:
                if self.callback:
                    self.callback()
                self.target_alpha = 0
        else:
            self.alpha = max(self.alpha - self.speed, 0)
            if self.alpha <= 0:
                self.active = False

    def draw(self, surface):
        if self.alpha > 0:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, self.alpha))
            surface.blit(overlay, (0, 0))


class HUD:
    def __init__(self, font_ui, font_small):
        self.font = font_ui
        self.font_small = font_small
        self.day = 12
        self.weekday = 'ВТОРНИК'
        self.time = '19:45'
        self.coins = 12580

    def draw(self, surface):
        panel = pygame.Rect(0, 0, SCREEN_WIDTH, 60)
        pygame.draw.rect(surface, COLORS['red_dark'], panel)
        pygame.draw.line(surface, COLORS['gold'], (0, 60), (SCREEN_WIDTH, 60), 2)

        menu_items = ['ГЛАВНАЯ', 'ПЕРСОНАЖИ', 'ЗАДАНИЯ', 'ИНВЕНТАРЬ', 'НАСТРОЙКИ']
        x = 120
        for item in menu_items:
            txt = self.font_small.render(item, True, COLORS['cream'])
            surface.blit(txt, (x, 20))
            x += 180

        day_text = self.font.render(f'ДЕНЬ {self.day}', True, COLORS['gold_light'])
        wd_text = self.font_small.render(self.weekday, True, COLORS['cream'])
        time_text = self.font.render(self.time, True, COLORS['cream'])
        coins_text = self.font.render(f'{self.coins}', True, COLORS['gold_light'])

        surface.blit(day_text, (820, 10))
        surface.blit(wd_text, (820, 35))
        surface.blit(time_text, (980, 20))
        surface.blit(coins_text, (1130, 20))

        pygame.draw.circle(surface, COLORS['gold'], (1110, 30), 10)
        pygame.draw.circle(surface, COLORS['gold_dark'], (1110, 30), 10, 2)


class DialogueBox:
    def __init__(self, font_name, font_text, width=1200, height=200):
        self.width = width
        self.height = height
        self.rect = pygame.Rect(
            (SCREEN_WIDTH - width) // 2,
            SCREEN_HEIGHT - height - 20,
            width, height
        )
        self.font_name = font_name
        self.font_text = font_text
        self.name = ''
        self.text = ''
        self.visible = False
        self.char_index = 0
        self.timer = 0
        self.displayed_text = ''  # Для отладки

    def show(self, name, text):
        self.name = name
        self.text = text
        self.char_index = 0
        self.visible = True
        self.timer = 0
        self.displayed_text = text  # Сохраняем для отладки
        print(f"DialogueBox.show: name={name}, text={text}")  # Отладка

    def hide(self):
        self.visible = False

    def update(self, dt):
        if not self.visible:
            return
        self.timer += dt
        if self.timer > 30:
            self.char_index = min(self.char_index + 2, len(self.text))
            self.timer = 0

    def draw(self, surface):
        if not self.visible:
            return

        # Фон окна
        pygame.draw.rect(surface, COLORS['red_dark'], self.rect)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, width=3)

        for corner in [self.rect.topleft, self.rect.topright,
                       self.rect.bottomleft, self.rect.bottomright]:
            pygame.draw.circle(surface, COLORS['gold_light'], corner, 6)

        # Табличка с именем
        name_box = pygame.Rect(self.rect.x + 20, self.rect.y - 25, 300, 30)
        pygame.draw.rect(surface, COLORS['panel_bg'], name_box)
        pygame.draw.rect(surface, COLORS['gold'], name_box, width=2)
        name_surf = self.font_name.render(self.name, True, COLORS['gold_light'])
        surface.blit(name_surf, (name_box.x + 15, name_box.y + 3))

        # Текст — рисуем ВЕСЬ сразу, не по буквам
        displayed = self.text[:self.char_index] if self.char_index < len(self.text) else self.text

        # Перенос строк
        words = displayed.split(' ')
        lines = []
        current_line = ''
        for word in words:
            test = current_line + word + ' '
            if self.font_text.size(test)[0] < self.width - 60:
                current_line = test
            else:
                lines.append(current_line)
                current_line = word + ' '
        if current_line:
            lines.append(current_line)

        # Рисуем текст БЕЛЫМ цветом
        y = self.rect.y + 40
        for line in lines:
            txt = self.font_text.render(line.strip(), True, (255, 255, 255))  # Белый текст
            surface.blit(txt, (self.rect.x + 30, y))
            y += 35