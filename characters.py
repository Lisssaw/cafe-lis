import pygame
from config import ASSETS


class Character:
    def __init__(self, name, full_img_path, chibi_img_path, x=0, y=0):
        self.name = name
        self.x = x
        self.y = y

        # Загружаем с альфа-каналом
        try:
            self.full = pygame.image.load(full_img_path).convert_alpha()
            # Убираем белый фон
            self.full = self._remove_white_bg(self.full)
        except FileNotFoundError:
            self.full = None

        try:
            self.chibi = pygame.image.load(chibi_img_path).convert_alpha()
            self.chibi = self._remove_white_bg(self.chibi)
        except FileNotFoundError:
            self.chibi = None

    def _remove_white_bg(self, image):
        """Убираем белый фон, делая его прозрачным."""
        image = image.convert_alpha()
        for x in range(image.get_width()):
            for y in range(image.get_height()):
                pixel = image.get_at((x, y))
                # Если пиксель близок к белому
                if pixel[0] > 240 and pixel[1] > 240 and pixel[2] > 240:
                    image.set_at((x, y), (0, 0, 0, 0))  # Делаем прозрачным
        return image

    def draw_full(self, surface, x, y, scale=0.5):
        if self.full:
            w = int(self.full.get_width() * scale)
            h = int(self.full.get_height() * scale)
            img = pygame.transform.scale(self.full, (w, h))
            surface.blit(img, (x, y))
        else:
            pygame.draw.rect(surface, (100, 100, 200), (x, y, 120, 200))

    def draw_chibi(self, surface, x, y, scale=0.8):
        if self.chibi:
            w = int(self.chibi.get_width() * scale)
            h = int(self.chibi.get_height() * scale)
            img = pygame.transform.scale(self.chibi, (w, h))
            surface.blit(img, (x, y))
        else:
            pygame.draw.circle(surface, (100, 100, 200), (x + 30, y + 30), 30)


def create_characters():
    return {
        'heroine': Character(
            'Официантка',
            ASSETS['heroine_full'],
            ASSETS['heroine_chibi']
        ),
        'delone': Character(
            'Делоне Эрвье',
            ASSETS['guest_blue_full'],
            ASSETS['guest_blue_chibi']
        ),
        'red_guest': Character(
            'Гостья',
            ASSETS['guest_red_full'],
            ASSETS['guest_red_chibi']
        ),
        'hawaii_guest': Character(
            'Гость',
            ASSETS['guest_hawaii_full'],
            ASSETS['guest_hawaii_chibi']
        ),
    }