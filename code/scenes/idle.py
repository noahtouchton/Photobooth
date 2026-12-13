import pygame
import settings
from events import BUTTON_PRESSED
from scenes.base import Scene

class IdelScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        big_font = pygame.font.Font(None, 96)
        small_font = pygame.font.Font(None, 48)
        self.title = big_font.render("Photobooth", True, settings.WHITE)
        self.prompt = small_font.render("Press the button to start", True, settings.WHITE)

    def handle_events(self, event):
        if event.type == BUTTON_PRESSED:
            self.app.change_scene("menu")

    def draw(self, screen):
        screen.fill(settings.BG_COLOR)
        area = screen.get_rect()
        screen.blit(self.title, self.title.get_rect(center=(area.centerx, area.centery - 40)))
        screen.blit(self.prompt, self.prompt.get_rect(center=(area.centerx, area.centery + 50)))