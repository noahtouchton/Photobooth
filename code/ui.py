"""Small drawing helpers and a touch button, shared by the scenes."""

import pygame

import settings

_fonts = {}


def font(size):
    """Cached font: assets/fonts/main.ttf if present, else pygame's default."""
    if size not in _fonts:
        path = settings.FONT_PATH if settings.FONT_PATH.exists() else None
        _fonts[size] = pygame.font.Font(str(path) if path else None, size)
    return _fonts[size]


def font_path():
    return settings.FONT_PATH if settings.FONT_PATH.exists() else None


def text(message, size, color=settings.WHITE):
    return font(size).render(message, True, color)


def shadow_text(message, size, color=settings.WHITE, offset=2):
    """Text with a dark drop shadow, readable over a live photo."""
    front = text(message, size, color)
    back = text(message, size, settings.BLACK)
    surface = pygame.Surface((front.get_width() + offset, front.get_height() + offset), pygame.SRCALPHA)
    surface.blit(back, (offset, offset))
    surface.blit(front, (0, 0))
    return surface


def blit_fill(screen, image):
    """Scale image to cover the whole screen, cropping the overflow (centered)."""
    screen_w, screen_h = screen.get_size()
    img_w, img_h = image.get_size()
    scale = max(screen_w / img_w, screen_h / img_h)
    size = (max(1, round(img_w * scale)), max(1, round(img_h * scale)))
    if size != (img_w, img_h):
        image = pygame.transform.scale(image, size)
    screen.blit(image, image.get_rect(center=screen.get_rect().center))


def scale_to_fit(image, size):
    """Copy of image scaled to fit inside size, keeping its aspect ratio.
    Do this once when loading, not every frame: smoothscale is slow on a Pi."""
    img_w, img_h = image.get_size()
    scale = min(size[0] / img_w, size[1] / img_h)
    new_size = (max(1, round(img_w * scale)), max(1, round(img_h * scale)))
    if new_size == (img_w, img_h):
        return image
    return pygame.transform.smoothscale(image, new_size)


def blit_centered(screen, image, area=None):
    area = area or screen.get_rect()
    screen.blit(image, image.get_rect(center=area.center))


def panel(screen, rect, color=settings.PANEL, alpha=200, radius=10):
    """Translucent rounded rectangle."""
    surface = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(surface, (*color, alpha), surface.get_rect(), border_radius=radius)
    screen.blit(surface, rect.topleft)


class Button:
    """A rectangle with a label that calls on_tap when touched."""

    def __init__(self, rect, label, on_tap, size=26, color=settings.PANEL,
                 text_color=settings.WHITE, alpha=220):
        self.rect = pygame.Rect(rect)
        self.on_tap = on_tap
        self.size = size
        self.color = color
        self.text_color = text_color
        self.alpha = alpha
        self.set_label(label)

    def set_label(self, label):
        self.label = label
        self._rendered = text(label, self.size, self.text_color)

    def handle_event(self, event):
        """Returns True if the tap was on this button."""
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.rect.collidepoint(event.pos):
            self.on_tap()
            return True
        return False

    def draw(self, screen):
        panel(screen, self.rect, self.color, self.alpha)
        screen.blit(self._rendered, self._rendered.get_rect(center=self.rect.center))


class Toast:
    """A short message along the bottom of the screen that fades away."""

    def __init__(self):
        self.surface = None
        self.time_left = 0.0

    def show(self, message, seconds=2.0):
        self.surface = text(message, 24)
        self.time_left = seconds

    def update(self, dt):
        self.time_left = max(0.0, self.time_left - dt)

    def draw(self, screen, bottom=None):
        """bottom: y of the message's lower edge (default: above the bottom buttons)."""
        if self.time_left <= 0 or self.surface is None:
            return
        if bottom is None:
            bottom = screen.get_height() - 62
        rect = self.surface.get_rect(midbottom=(screen.get_width() // 2, bottom))
        box = rect.inflate(24, 14)
        panel(screen, box, settings.BLACK, alpha=int(200 * min(1.0, self.time_left / 0.4)))
        screen.blit(self.surface, rect)
