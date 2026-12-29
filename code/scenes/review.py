"""Shows the photo just taken. Keep (or the shutter button, or waiting) returns
to the live view; Delete removes it."""

import pygame

import settings
import storage
import ui
from events import BUTTON_PRESSED
from scenes.base import Scene


class ReviewScene(Scene):
    def __init__(self, app, photo):
        super().__init__(app)
        self.photo = photo
        width, height = app.screen.get_size()
        self.image = storage.load_preview(photo)
        if self.image is not None:
            self.image = ui.scale_to_fit(self.image, (width, height))
        self.time_left = float(settings.REVIEW_SECONDS)
        self.delete_button = ui.Button((8, height - 52, 100, 44), "Delete", self.delete,
                                       color=settings.DANGER)
        self.keep_button = ui.Button((width - 108, height - 52, 100, 44), "Keep", self.keep,
                                     color=settings.ACCENT, text_color=settings.BG_COLOR)

    def keep(self):
        self.app.change_scene("camera")

    def delete(self):
        storage.delete_photo(self.photo)
        self.app.show_toast("Deleted")
        self.app.change_scene("camera")

    def handle_event(self, event):
        if event.type == BUTTON_PRESSED:
            self.keep()
        elif not self.delete_button.handle_event(event):
            self.keep_button.handle_event(event)

    def update(self, dt):
        self.time_left -= dt
        if self.time_left <= 0:
            self.keep()

    def draw(self, screen):
        screen.fill(settings.BLACK)
        if self.image is not None:
            ui.blit_centered(screen, self.image)
        self.delete_button.draw(screen)
        self.keep_button.draw(screen)
        # bar showing how long until it goes back by itself
        fraction = max(0.0, self.time_left / settings.REVIEW_SECONDS)
        pygame.draw.rect(screen, settings.ACCENT, (0, 0, int(screen.get_width() * fraction), 4))
