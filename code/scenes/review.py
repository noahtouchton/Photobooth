"""Shows the photo just taken. Keep (or the shutter button, or waiting) returns
to the live view; Delete removes it; Print sends it to the Ivy 2."""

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
        self.buttons = [self.delete_button, self.keep_button]
        if app.printer.configured:
            self.buttons.append(ui.Button((width // 2 - 50, height - 52, 100, 44), "Print", self.print_photo))
            if app.prefs["auto_print"]:
                app.printer.print_photo(photo)

    def print_photo(self):
        self.app.printer.print_photo(self.photo)
        self.time_left = float(settings.REVIEW_SECONDS)

    def keep(self):
        self.app.change_scene("camera")

    def delete(self):
        storage.delete_photo(self.photo)
        self.app.show_toast("Deleted")
        self.app.change_scene("camera")

    def handle_event(self, event):
        if event.type == BUTTON_PRESSED:
            self.keep()
        else:
            for button in self.buttons:
                if button.handle_event(event):
                    return

    def update(self, dt):
        self.time_left -= dt
        if self.time_left <= 0:
            self.keep()

    def draw(self, screen):
        screen.fill(settings.BLACK)
        if self.image is not None:
            ui.blit_centered(screen, self.image)
        for button in self.buttons:
            button.draw(screen)
        # bar showing how long until it goes back by itself
        fraction = max(0.0, self.time_left / settings.REVIEW_SECONDS)
        pygame.draw.rect(screen, settings.ACCENT, (0, 0, int(screen.get_width() * fraction), 4))
