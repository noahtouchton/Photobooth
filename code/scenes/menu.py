import pygame
import settings
from events import BUTTON_PRESSED
from scenes.base import Scene

class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        font = pygame.font.Font(None, 64)
        self.label = font.render("Menu goes here", True, settings.WHITE)

    def handle_events(self, event):
        if event.type == BUTTON_PRESSED:
            self.app.change_scene("idle")

    def draw(self, screen):
        screen.fill((40,20,30))
        screen.blit(self.label, self.label.get_rect(center=screen.get_rect().center))