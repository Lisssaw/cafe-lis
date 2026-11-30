import json
import pygame
from enum import Enum


class OrderStatus(Enum):
    NONE = 'нет'
    ACCEPTED = 'Принят'
    COOKING = 'Готовится'
    READY = 'Готов'
    DELIVERED = 'Доставлен'
    COMPLETED = 'Завершён'
    CANCELLED = 'Отменён'


class Dish:
    def __init__(self, data):
        self.id = data['id']
        self.name = data['name']
        self.price = data['price']
        self.cook_time = data['cook_time']
        self.type = data['type']

    @staticmethod
    def load_menu(path='data/menu.json'):
        with open(path, 'r', encoding='utf-8') as f:
            return [Dish(d) for d in json.load(f)]


class Order:
    def __init__(self, visitor, dishes):
        self.visitor = visitor
        self.dishes = dishes
        self.status = OrderStatus.ACCEPTED
        self.cook_progress = 0
        self.total_cook_time = sum(d.cook_time for d in dishes)

    @property
    def cost(self):
        return sum(d.price for d in self.dishes)

    def update_cooking(self, dt):
        if self.status != OrderStatus.COOKING:
            return
        self.cook_progress += dt
        if self.cook_progress >= self.total_cook_time:
            self.status = OrderStatus.READY

    def cancel(self):
        self.status = OrderStatus.CANCELLED


class Visitor:
    def __init__(self, name, table_index, patience=60000):
        self.name = name
        self.table_index = table_index
        self.patience = 100.0
        self.max_patience_ms = patience
        self.order = None
        self.state = 'walking'
        self.x = 1200
        self.y = 650
        self.target_x = 0
        self.target_y = 0
        self.eat_timer = 0

    def update(self, dt, tables):
        tx, ty = tables[self.table_index]
        self.target_x, self.target_y = tx, ty - 30

        if self.state == 'walking':
            speed = 0.12
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            if abs(dx) < 2 and abs(dy) < 2:
                self.state = 'waiting'
            else:
                self.x += dx * speed
                self.y += dy * speed

        elif self.state == 'waiting':
            self.patience -= (dt / self.max_patience_ms) * 100
            if self.patience <= 0:
                self.patience = 0
                self.state = 'leaving'
                if self.order:
                    self.order.cancel()

        elif self.state == 'eating':
            self.eat_timer += dt
            if self.eat_timer > 5000:
                self.state = 'leaving'

        elif self.state == 'leaving':
            dx = 1250 - self.x
            dy = 680 - self.y
            self.x += dx * 0.1
            self.y += dy * 0.1
            if abs(dx) < 10 and abs(dy) < 10:
                self.state = 'gone'

    def take_order(self, dishes):
        if self.order is not None:
            return None
        self.order = Order(self, dishes)
        return self.order

    def send_to_kitchen(self):
        if self.order and self.order.status == OrderStatus.ACCEPTED:
            self.order.status = OrderStatus.COOKING
            return True
        return False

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
        self.speed = 0.15
        self.holding_order = None
        self.rect = pygame.Rect(x, y, 40, 40)

    def move_to(self, x, y):
        """Установить цель движения (клик)."""
        self.target_x = x
        self.target_y = y

    def update(self):
        """Движение к цели."""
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
            order.update_cooking(dt)
            if order.status == OrderStatus.READY:
                self.queue.remove(order)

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
        self.duration = duration_ms  # 5 минут реального времени = 14 часов игрового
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
        """Конвертируем реальное время в игровое (9:00 → 23:00)."""
        progress = self.elapsed / self.duration  # 0.0 → 1.0
        total_game_minutes = int(progress * (self.end_hour - self.start_hour) * 60)
        hour = self.start_hour + total_game_minutes // 60
        minute = total_game_minutes % 60
        return f'{hour:02d}:{minute:02d}'