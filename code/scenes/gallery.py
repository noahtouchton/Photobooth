"""Browse saved photos. Tap the left or right side (or swipe) to move, Delete
asks once more before removing. The shutter button goes back to the live view."""

import pygame

import settings
import storage
import ui
from events import BUTTON_PRESSED
from scenes.base import Scene

SWIPE_MIN = 50          # pixels of sideways drag that count as a swipe
CONFIRM_SECONDS = 3.0   # how long the Delete button waits for the second tap


class GalleryScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        width, height = app.screen.get_size()
        self.size = (width, height)
        self.photos = storage.list_photos()
        self.index = 0
        self.image = None
        self.counter = None
        self.press_pos = None
        self.confirm_left = 0.0

        self.back_button = ui.Button((8, 6, 84, 40), "Back", self.back, size=24)
        self.delete_button = ui.Button((width - 108, 6, 100, 40), "Delete", self.delete,
                                       size=24, color=settings.DANGER)
        self.print_button = None
        if app.printer.configured:
            self.print_button = ui.Button((width // 2 - 50, 6, 100, 40), "Print", self.print_photo, size=24)
        self.empty_text = ui.text("No photos yet", 32, settings.GREY)
        self.load_current()

    def load_current(self):
        self.confirm_left = 0.0
        self.delete_button.set_label("Delete")
        if not self.photos:
            self.image = None
            self.counter = None
            return
        self.index %= len(self.photos)
        image = storage.load_preview(self.photos[self.index])
        self.image = ui.scale_to_fit(image, self.size) if image is not None else None
        self.counter = ui.shadow_text(f"{self.index + 1} / {len(self.photos)}", 24)

    def step(self, direction):
        if self.photos:
            self.index += direction
            self.load_current()

    def delete(self):
        if not self.photos:
            return
        if self.confirm_left <= 0:  # first tap: ask
            self.confirm_left = CONFIRM_SECONDS
            self.delete_button.set_label("Sure?")
            return
        storage.delete_photo(self.photos.pop(self.index))
        self.app.show_toast("Deleted")
        self.load_current()

    def print_photo(self):
        if self.photos:
            self.app.printer.print_photo(self.photos[self.index])

    def back(self):
        self.app.change_scene("camera")

    def handle_event(self, event):
        if event.type == BUTTON_PRESSED:
            self.back()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.step(-1)
            elif event.key == pygame.K_RIGHT:
                self.step(1)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.press_pos = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.back_button.handle_event(event) or self.delete_button.handle_event(event):
                return
            if self.print_button is not None and self.photos and self.print_button.handle_event(event):
                return
            start = self.press_pos or event.pos
            dx = event.pos[0] - start[0]
            if dx <= -SWIPE_MIN:
                self.step(1)        # swipe left: next photo
            elif dx >= SWIPE_MIN:
                self.step(-1)
            elif event.pos[0] < self.size[0] // 3:
                self.step(-1)       # tap on the left third
            elif event.pos[0] > self.size[0] * 2 // 3:
                self.step(1)        # tap on the right third
            self.press_pos = None

    def update(self, dt):
        if self.confirm_left > 0:
            self.confirm_left -= dt
            if self.confirm_left <= 0:
                self.delete_button.set_label("Delete")

    def draw(self, screen):
        screen.fill(settings.BLACK)
        if self.image is not None:
            ui.blit_centered(screen, self.image)
        elif not self.photos:
            ui.blit_centered(screen, self.empty_text)
        self.back_button.draw(screen)
        if self.photos:
            self.delete_button.draw(screen)
            if self.print_button is not None:
                self.print_button.draw(screen)
        if self.counter is not None:
            screen.blit(self.counter, self.counter.get_rect(midbottom=(screen.get_width() // 2, screen.get_height() - 8)))
