import json
import random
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
            # Ждёт клика игрока, терпение НЕ падает
            pass

        elif self.state == 'thinking':
            # Думает над заказом (1.5 секунды)
            self.think_timer += dt
            if self.think_timer > 1500:
                self.think_timer = 0
                self.state = 'waiting'

        elif self.state == 'waiting':
            # Ждёт заказ, терпение ПАДАЕТ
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