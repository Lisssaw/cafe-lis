import pygame
import random
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT, ASSETS
from ui import HUD, DialogueBox
from characters import create_characters
from models import (Player, Visitor, Kitchen, GameDay, Dish, OrderStatus)


VISITOR_NAMES = ['Делоне Эрвье', 'Марк Вандер', 'Софи Лоран',
                 'Анри Дюваль', 'Клэр Монро', 'Жан Пьер', 'Эмили Роуз']

MAX_VISITORS = 5
SPAWN_MIN_INTERVAL = 8000
SPAWN_MAX_INTERVAL = 18000

CHAIRS = [
    (210, 340), (210, 430), (210, 520),
    (360, 340), (360, 430), (360, 520),
    (580, 340), (580, 430), (580, 520),
    (720, 340), (720, 430), (720, 520),
    (940, 340), (940, 430), (940, 520),
    (1090, 340), (1090, 430), (1090, 520),
]

# НОВЫЙ РАЗМЕР МОДЕЛЕК
CHAR_SCALE = 0.1


class GameScene:
    def __init__(self, game):
        self.game = game
        self.characters = create_characters()
        self.hud = HUD(pygame.font.SysFont('georgia', 22, bold=True),
                       pygame.font.SysFont('georgia', 16))
        self.dialogue = DialogueBox(pygame.font.SysFont('georgia', 22, bold=True),
                                    pygame.font.SysFont('georgia', 20))

        self.font = pygame.font.SysFont('georgia', 18)
        self.font_big = pygame.font.SysFont('georgia', 24, bold=True)
        self.font_small = pygame.font.SysFont('georgia', 14)

        self.kitchen = Kitchen(150, 120)
        self.player = Player(1150, 620)
        self.day = GameDay(1, start_hour=9, end_hour=23, duration_ms=300000)

        self.dishes = Dish.load_menu()

        self.visitors = []
        self.spawn_timer = 0
        self.next_spawn_delay = self._random_spawn_delay()

        self.hint_text = 'Кликни по посетителю, чтобы принять заказ.'
        self.pending_action = None
        self.pending_visitor = None

        try:
            self.bg = pygame.image.load(ASSETS['bg_restaurant']).convert()
            self.bg = pygame.transform.scale(self.bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except FileNotFoundError:
            self.bg = None

    def _random_spawn_delay(self):
        return random.randint(SPAWN_MIN_INTERVAL, SPAWN_MAX_INTERVAL)

    def _draw_chibi_centered(self, surface, character, center_x, center_y, scale):
        img = character.chibi
        if img is None:
            pygame.draw.rect(surface, (100, 100, 200),
                             (center_x - 15, center_y - 20, 30, 40))
            return
        w = int(img.get_width() * scale)
        h = int(img.get_height() * scale)
        scaled = pygame.transform.scale(img, (w, h))
        draw_x = center_x - w // 2
        draw_y = center_y - h // 2
        surface.blit(scaled, (draw_x, draw_y))

    def handle_event(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        mx, my = event.pos

        # Клик по диалогу — закрыть
        if self.dialogue.visible:
            self.dialogue.hide()
            return

        # Клик по кухне
        if (abs(mx - self.kitchen.x) < 100 and abs(my - self.kitchen.y) < 60):
            self.player.move_to(self.kitchen.x, self.kitchen.y + 50)
            self.pending_action = 'kitchen'
            self.pending_visitor = None
            return

        # Клик по посетителю
        for v in self.visitors:
            if v.state in ('gone', 'leaving', 'entering'):
                continue
            if abs(mx - v.x) < 30 and abs(my - v.y) < 30:
                # Игрок идёт к посетителю
                self.player.move_to(v.x, v.y + 30)
                self.pending_action = 'visitor'
                self.pending_visitor = v
                self.hint_text = f'Иду к {v.name}...'
                return

    def _execute_pending_action(self):
        if self.pending_action is None:
            return

        action = self.pending_action

        if action == 'kitchen':
            if self.player.holding_order and self.player.holding_order.status == OrderStatus.ACCEPTED:
                self.player.holding_order.send_to_kitchen()
                self.kitchen.add(self.player.holding_order)
                self.player.holding_order = None
                self.hint_text = 'Заказ передан на кухню.'
            elif self.kitchen.has_ready():
                ready = self.kitchen.take_ready()
                if ready:
                    self.player.holding_order = ready
                    self.hint_text = f'Заказ для {ready.visitor.name} готов! Неси к гостю.'
            else:
                self.hint_text = 'На кухне нет готовых заказов.'

        elif action == 'visitor':
            v = self.pending_visitor
            if v and v.state == 'sitting' and v.order is None:
                # Посетитель начинает думать (1.5 сек)
                v.state = 'thinking'
                v.think_timer = 0
                self.hint_text = f'{v.name} думает над заказом...'

        self.pending_action = None
        self.pending_visitor = None

    def spawn_visitor(self):
        occupied = set(v.chair_index for v in self.visitors
                       if v.state not in ('gone', 'leaving', 'entering'))
        if len(occupied) >= MAX_VISITORS:
            return

        free = [i for i in range(len(CHAIRS)) if i not in occupied]
        if not free:
            return

        idx = random.choice(free)
        name = random.choice(VISITOR_NAMES)
        patience = random.randint(40000, 70000)
        v = Visitor(name, idx, patience=patience)
        self.visitors.append(v)

    def update(self, dt):
        self.player.update()

        # Если дошла до цели — выполнить действие
        if self.player.reached_target() and self.pending_action is not None:
            self._execute_pending_action()

        # Обработка думающих посетителей
        for v in self.visitors:
            if v.state == 'thinking':
                v.update(dt, CHAIRS)
                # Когда думание закончилось — выбирает блюдо
                if v.state == 'waiting':
                    dish = v.choose_dish(self.dishes)
                    v.take_order(dish)
                    dialogue_text = f'Я бы хотел {dish.name}, пожалуйста.'
                    self.dialogue.show(v.name, dialogue_text)
                    self.hint_text = f'{v.name} заказал {dish.name}. Неси заказ на кухню.'

        # Кухня
        self.kitchen.update(dt)

        # День
        self.day.update(dt)

        # Спавн посетителей
        self.spawn_timer += dt
        if self.spawn_timer >= self.next_spawn_delay:
            self.spawn_timer = 0
            self.next_spawn_delay = self._random_spawn_delay()
            self.spawn_visitor()

        # Обновление посетителей (кроме думающих — они уже обновлены выше)
        for v in self.visitors:
            if v.state != 'thinking':
                v.update(dt, CHAIRS)

        # Удаление ушедших
        for v in self.visitors:
            if v.state == 'gone':
                if v.order and v.order.status not in (OrderStatus.COMPLETED, OrderStatus.CANCELLED):
                    self.day.left += 1
                    self.day.errors += 1
        self.visitors = [v for v in self.visitors if v.state != 'gone']

        # HUD
        self.hud.time = self.day.time_string
        self.hud.coins = self.day.earned + self.day.tips

        # Конец дня
        if self.day.finished:
            self.game.end_day({
                'served': self.day.served,
                'orders': self.day.served,
                'errors': self.day.errors,
                'left': self.day.left,
                'earned': self.day.earned,
                'tips': self.day.tips,
            })

    def draw(self, surface):
        if self.bg:
            surface.blit(self.bg, (0, 0))
        else:
            surface.fill((60, 30, 20))

        # Кухня
        kitchen_rect = pygame.Rect(self.kitchen.x - 80, self.kitchen.y - 40, 200, 80)
        pygame.draw.rect(surface, COLORS['red_dark'], kitchen_rect, border_radius=8)
        pygame.draw.rect(surface, COLORS['gold'], kitchen_rect, width=2, border_radius=8)
        kt = self.font_big.render('КУХНЯ', True, COLORS['gold_light'])
        surface.blit(kt, (self.kitchen.x - 30, self.kitchen.y - 25))

        # Прогресс заказов на кухне
        for i, order in enumerate(self.kitchen.queue):
            bar_x = self.kitchen.x - 60 + i * 50
            bar_y = self.kitchen.y + 20
            if order.status == OrderStatus.COOKING:
                prog = order.cook_progress / order.total_cook_time
                pygame.draw.rect(surface, (40, 40, 40), (bar_x, bar_y, 40, 12))
                pygame.draw.rect(surface, COLORS['gold'],
                                 (bar_x, bar_y, int(40 * prog), 12))
            elif order.status == OrderStatus.READY:
                pygame.draw.rect(surface, (80, 200, 80), (bar_x, bar_y, 40, 12))

        # Посетители
        for v in self.visitors:
            if v.state == 'gone':
                continue

            self._draw_chibi_centered(surface, self.characters['delone'],
                                      v.x, v.y, CHAR_SCALE)

            # Полоска терпения
            bar_w = 40
            bar_h = 6
            bar_x = v.x - bar_w // 2
            bar_y = v.y - 40
            pygame.draw.rect(surface, (40, 40, 40), (bar_x, bar_y, bar_w, bar_h))
            fill = int(bar_w * v.patience / 100)
            if v.patience > 50:
                color = (80, 200, 80)
            elif v.patience > 20:
                color = (220, 200, 60)
            else:
                color = (220, 60, 60)
            pygame.draw.rect(surface, color, (bar_x, bar_y, fill, bar_h))

            # Статус
            status = {'entering': 'Идёт...', 'sitting': 'Ждёт',
                      'thinking': 'Думает...', 'waiting': 'Ждёт заказ',
                      'eating': 'Ест', 'leaving': 'Уходит'}.get(v.state, '')
            if v.order and v.order.status == OrderStatus.COOKING:
                status = 'Готовится...'
            elif v.order and v.order.status == OrderStatus.READY:
                status = 'Готово!'
            st = self.font_small.render(status, True, COLORS['cream'])
            st_x = v.x - st.get_width() // 2
            st_y = v.y - 55
            surface.blit(st, (st_x, st_y))

        # Официант
        self._draw_chibi_centered(surface, self.characters['heroine'],
                                  self.player.x, self.player.y, CHAR_SCALE)

        # Индикатор что несём
        if self.player.holding_order:
            pygame.draw.circle(surface, COLORS['gold_light'],
                               (self.player.x + 10, self.player.y - 15), 6)
            pygame.draw.circle(surface, COLORS['gold'],
                               (self.player.x + 10, self.player.y - 15), 6, 2)

        self.hud.draw(surface)

        # Подсказка
        hint = self.font.render(self.hint_text, True, COLORS['gold_light'])
        hint_bg = pygame.Surface((hint.get_width() + 20, 30), pygame.SRCALPHA)
        hint_bg.fill((0, 0, 0, 150))
        surface.blit(hint_bg, (10, SCREEN_HEIGHT - 35))
        surface.blit(hint, (20, SCREEN_HEIGHT - 32))

        # Счётчик посетителей
        active = len([v for v in self.visitors
                      if v.state not in ('gone', 'leaving', 'entering')])
        count_text = self.font.render(f'Посетителей: {active}/{MAX_VISITORS}',
                                      True, COLORS['cream'])
        surface.blit(count_text, (SCREEN_WIDTH - 200, SCREEN_HEIGHT - 35))

        # Диалог
        self.dialogue.draw(surface)