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

# ТОЧНЫЕ координаты стульев на фоне (подобранные под реальные позиции)
# 4 группы по 3 стула
CHAIRS = [
    # Группа 1 (левая) - x=200
    (200, 340),  # верхний
    (200, 420),  # средний
    (200, 510),  # нижний
    # Группа 2 - x=450
    (450, 340),
    (450, 420),
    (450, 510),
    # Группа 3 - x=700
    (700, 340),
    (700, 420),
    (700, 510),
    # Группа 4 (правая) - x=950
    (950, 340),
    (950, 420),
    (950, 510),
]


class Visitor:
    def __init__(self, name, chair_index, patience=60000):
        self.name = name
        self.chair_index = chair_index
        self.patience = 100.0
        self.max_patience_ms = patience
        self.order = None
        self.state = 'entering'
        self.x = 1250
        self.y = 650
        self.target_x = 0
        self.target_y = 0
        self.eat_timer = 0
        self.think_timer = 0

    def update(self, dt, chairs):
        cx, cy = chairs[self.chair_index]
        self.target_x, self.target_y = cx, cy

        if self.state == 'entering':
            speed = 0.08
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            if abs(dx) < 3 and abs(dy) < 3:
                self.state = 'sitting'
            else:
                self.x += dx * speed
                self.y += dy * speed

        elif self.state == 'sitting':
            pass

        elif self.state == 'thinking':
            self.think_timer += dt
            if self.think_timer > 1500:
                self.think_timer = 0
                self.state = 'waiting'

        elif self.state == 'waiting':
            self.patience -= (dt / self.max_patience_ms) * 100
            if self.patience <= 0:
                self.patience = 0
                self.state = 'leaving'
                if self.order:
                    self.order.cancel()

        elif self.state == 'eating':
            self.eat_timer += dt
            if self.eat_timer > 4000:
                self.state = 'leaving'

        elif self.state == 'leaving':
            dx = 1280 - self.x
            dy = 700 - self.y
            self.x += dx * 0.1
            self.y += dy * 0.1
            if abs(dx) < 20 and abs(dy) < 20:
                self.state = 'gone'

    def choose_dish(self, dishes):
        return random.choice(dishes)

    def take_order(self, dish):
        if self.order is not None:
            return None
        from models import Order
        self.order = Order(self, [dish])
        return self.order

    def deliver(self):
        if not self.order:
            return 0
        if self.patience <= 0:
            self.order.cancel()
            return 0
        self.order.status = OrderStatus.DELIVERED
        payment = self.order.cost
        tip = int(payment * (self.patience / 100) * 0.3)
        self.order.status = OrderStatus.COMPLETED
        self.order = None
        self.state = 'eating'
        return payment + tip


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.target_x = x
        self.target_y = y
        self.speed = 0.12
        self.holding_order = None
        self.rect = pygame.Rect(x, y, 40, 40)

    def move_to(self, x, y):
        self.target_x = x
        self.target_y = y

    def update(self):
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        if abs(dx) > 2 or abs(dy) > 2:
            self.x += dx * self.speed
            self.y += dy * self.speed
        self.rect.topleft = (self.x, self.y)

    def reached_target(self):
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        return abs(dx) < 5 and abs(dy) < 5


class Kitchen:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.queue = []

    def add(self, order):
        self.queue.append(order)

    def update(self, dt):
        for order in list(self.queue):
            if order.status == OrderStatus.COOKING:
                order.cook_progress += dt
                if order.cook_progress >= order.total_cook_time:
                    order.status = OrderStatus.READY

    def take_ready(self):
        for order in self.queue:
            if order.status == OrderStatus.READY:
                self.queue.remove(order)
                return order
        return None

    def has_ready(self):
        return any(o.status == OrderStatus.READY for o in self.queue)


class GameDay:
    def __init__(self, number, start_hour=9, end_hour=23, duration_ms=300000):
        self.number = number
        self.start_hour = start_hour
        self.end_hour = end_hour
        self.duration = duration_ms
        self.elapsed = 0
        self.earned = 0
        self.tips = 0
        self.served = 0
        self.errors = 0
        self.left = 0

    def update(self, dt):
        self.elapsed += dt

    @property
    def finished(self):
        return self.elapsed >= self.duration

    @property
    def time_string(self):
        progress = self.elapsed / self.duration
        total_game_minutes = int(progress * (self.end_hour - self.start_hour) * 60)
        hour = self.start_hour + total_game_minutes // 60
        minute = total_game_minutes % 60
        return f'{hour:02d}:{minute:02d}'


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

        self.hint_text = 'Кликни по посетителю, чтобы он сделал заказ.'

        try:
            self.bg = pygame.image.load(ASSETS['bg_restaurant']).convert()
            self.bg = pygame.transform.scale(self.bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except FileNotFoundError:
            self.bg = None

    def _random_spawn_delay(self):
        return random.randint(SPAWN_MIN_INTERVAL, SPAWN_MAX_INTERVAL)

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
            return

        # Клик по посетителю
        for v in self.visitors:
            if v.state in ('gone', 'leaving', 'entering'):
                continue
            if abs(mx - v.x) < 35 and abs(my - v.y) < 40:
                self._interact_with_visitor(v)
                return

    def _interact_with_visitor(self, v):
        if v.state == 'sitting' and v.order is None:
            v.state = 'thinking'
            v.think_timer = 0
            self.hint_text = f'{v.name} думает над заказом...'
            return

        if v.state == 'thinking':
            self.hint_text = f'{v.name} ещё думает...'
            return

        if v.state == 'waiting':
            if v.order and v.order.status == OrderStatus.COOKING:
                self.hint_text = f'Заказ для {v.name} готовится на кухне.'
                return
            if v.order and v.order.status == OrderStatus.READY:
                self.hint_text = f'Заказ для {v.name} готов! Забери на кухне.'
                return

        if v.state == 'eating':
            self.hint_text = f'{v.name} ест, не мешай.'
            return

    def _execute_pending_action(self):
        if not hasattr(self, 'pending_action'):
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

        self.pending_action = None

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

        if self.player.reached_target() and hasattr(self, 'pending_action'):
            self._execute_pending_action()

        # Обработка думающих посетителей
        for v in self.visitors:
            if v.state == 'thinking':
                v.update(dt, CHAIRS)
                if v.state == 'waiting':
                    dish = v.choose_dish(self.dishes)
                    v.take_order(dish)
                    dialogue_text = f'Я бы хотел {dish.name}, пожалуйста.'
                    print(f"Вызываю dialogue.show с текстом: {dialogue_text}")  # Отладка
                    self.dialogue.show(v.name, dialogue_text)
                    self.hint_text = f'{v.name} заказал {dish.name}. Неси заказ на кухню.'

        self.kitchen.update(dt)
        self.day.update(dt)

        self.spawn_timer += dt
        if self.spawn_timer >= self.next_spawn_delay:
            self.spawn_timer = 0
            self.next_spawn_delay = self._random_spawn_delay()
            self.spawn_visitor()

        for v in self.visitors:
            if v.state not in ('thinking',):
                v.update(dt, CHAIRS)

        for v in self.visitors:
            if v.state == 'gone':
                if v.order and v.order.status not in (OrderStatus.COMPLETED, OrderStatus.CANCELLED):
                    self.day.left += 1
                    self.day.errors += 1
        self.visitors = [v for v in self.visitors if v.state != 'gone']

        self.hud.time = self.day.time_string
        self.hud.coins = self.day.earned + self.day.tips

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
            # Рисуем посетителя ТОЧНО на стуле (смещение -12 по X, -20 по Y от центра стула)
            self.characters['delone'].draw_chibi(surface, v.x - 12, v.y - 20, scale=0.1)

            # Полоска терпения
            bar_w = 35
            bar = pygame.Rect(v.x - bar_w // 2, v.y - 35, bar_w, 5)
            pygame.draw.rect(surface, (40, 40, 40), bar)
            fill = int(bar_w * v.patience / 100)
            color = (80, 200, 80) if v.patience > 50 else \
                    (220, 200, 60) if v.patience > 20 else (220, 60, 60)
            pygame.draw.rect(surface, color, (bar.x, bar.y, fill, bar.h))

            # Статус
            status = {'entering': 'Идёт...', 'sitting': 'Сел',
                      'thinking': 'Думает...', 'waiting': 'Ждёт заказ',
                      'eating': 'Ест', 'leaving': 'Уходит'}.get(v.state, '')
            if v.order and v.order.status == OrderStatus.COOKING:
                status = 'Готовится...'
            elif v.order and v.order.status == OrderStatus.READY:
                status = 'Готово!'
            st = self.font_small.render(status, True, COLORS['cream'])
            surface.blit(st, (v.x - st.get_width() // 2, v.y - 48))

        # Официант
        self.characters['heroine'].draw_chibi(surface, self.player.x - 12,
                                              self.player.y - 20, scale=0.1)

        # Индикатор что несём
        if self.player.holding_order:
            pygame.draw.circle(surface, COLORS['gold_light'],
                               (self.player.x + 10, self.player.y - 10), 6)
            pygame.draw.circle(surface, COLORS['gold'],
                               (self.player.x + 10, self.player.y - 10), 6, 2)

        self.hud.draw(surface)

        # Подсказка
        hint = self.font.render(self.hint_text, True, COLORS['gold_light'])
        hint_bg = pygame.Surface((hint.get_width() + 20, 30), pygame.SRCALPHA)
        hint_bg.fill((0, 0, 0, 150))
        surface.blit(hint_bg, (10, SCREEN_HEIGHT - 35))
        surface.blit(hint, (20, SCREEN_HEIGHT - 32))

        # Счётчик посетителей
        count_text = self.font.render(f'Посетителей: {len([v for v in self.visitors if v.state not in ("gone", "leaving", "entering")])}/{MAX_VISITORS}',
                                      True, COLORS['cream'])
        surface.blit(count_text, (SCREEN_WIDTH - 200, SCREEN_HEIGHT - 35))

        # Диалог
        self.dialogue.draw(surface)