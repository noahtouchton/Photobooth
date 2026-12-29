"""Live view: the home screen. Shutter button starts a shot, touch opens the
menu or the gallery."""

import pygame

import settings
import storage
import ui
from events import BUTTON_PRESSED
from scenes.base import Scene
from user_settings import MODE_NAMES


class CameraScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        width, height = app.screen.get_size()
        self.menu_button = ui.Button((8, height - 52, 84, 44), "Menu", lambda: app.change_scene("menu"))
        self.gallery_rect = pygame.Rect(width - 80, height - 60, 72, 52)

        prefs = app.prefs
        parts = [MODE_NAMES[prefs["mode"]],
                 f"{prefs['timer']}s timer" if prefs["timer"] else "No timer",
                 "Flash" if prefs["flash"] else "No flash"]
        self.status = ui.shadow_text("  |  ".join(parts), 20)

        self.thumb = None
        photos = storage.list_photos()
        if photos:
            preview = storage.load_preview(photos[0])
            if preview is not None:
                self.thumb = pygame.transform.smoothscale(
                    preview, storage.fit_size(preview.get_size(), self.gallery_rect.inflate(-6, -6).size))
        self.app.flash.off()

    def handle_event(self, event):
        if event.type == BUTTON_PRESSED:
            self.app.change_scene("shoot")
        elif self.menu_button.handle_event(event):
            pass
        elif event.type == pygame.MOUSEBUTTONUP and self.gallery_rect.collidepoint(event.pos):
            self.app.change_scene("gallery")
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
            self.app.change_scene("menu")
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_g:
            self.app.change_scene("gallery")

    def draw(self, screen):
        frame = self.app.camera.get_preview()
        if frame is None:
            screen.fill(settings.BLACK)
            msg = ui.text("Starting camera...", 28, settings.GREY)
            screen.blit(msg, msg.get_rect(center=screen.get_rect().center))
        else:
            ui.blit_fill(screen, frame)

        screen.blit(self.status, (10, 8))
        self.menu_button.draw(screen)
        if self.thumb is not None:
            ui.panel(screen, self.gallery_rect, settings.WHITE, alpha=230, radius=6)
            screen.blit(self.thumb, self.thumb.get_rect(center=self.gallery_rect.center))
