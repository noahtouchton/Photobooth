"""Countdown, flash and capture, for one photo or a whole strip.

States:
    countdown  live view with a big number; ring fills as a countdown
    capturing  screen white (+ ring on) while a thread saves the full-size photo
    composing  a thread stacks the strip frames into one image
"""

import math
import threading

import pygame

import settings
import storage
import ui
from events import BUTTON_PRESSED, CAPTURE_DONE, COMPOSE_DONE
from scenes.base import Scene

FLASH_LEAD = 0.8  # ring on this long before the shot, so auto-exposure can adjust


class ShootScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        prefs = app.prefs
        self.strip = prefs["mode"] == "strip"
        self.total = settings.STRIP_SHOTS if self.strip else 1
        self.use_flash = prefs["flash"]
        self.parts = []
        self.last_frame = None
        self.elapsed = 0.0

        width, height = app.screen.get_size()
        self.cancel_button = ui.Button((8, height - 52, 96, 44), "Cancel", self.cancel)
        self.start_countdown(prefs["timer"])

    # --- sequence -----------------------------------------------------------
    def start_countdown(self, seconds):
        self.state = "countdown"
        self.duration = float(seconds)
        self.time_left = float(seconds)
        if seconds <= 0:
            self.start_capture()

    def start_capture(self):
        self.state = "capturing"
        self.elapsed = 0.0
        self.last_frame = self.app.camera.get_preview()
        if self.use_flash:
            self.app.flash.on()
        if self.strip:
            path = storage.new_photo_path(f"PART{len(self.parts) + 1}", settings.PARTS_DIR)
        else:
            path = storage.new_photo_path()
        threading.Thread(target=self._capture_worker, args=(path, not self.strip), daemon=True).start()

    def _capture_worker(self, path, make_preview):
        error = None
        try:
            self.app.camera.capture(path)
            if make_preview:
                storage.make_preview(path)
        except Exception as exc:
            error = str(exc)
        pygame.event.post(pygame.event.Event(CAPTURE_DONE, path=path, error=error))

    def _compose_worker(self, parts):
        path, error = None, None
        try:
            path = storage.compose_strip(parts, ui.font_path())
        except Exception as exc:
            error = str(exc)
        pygame.event.post(pygame.event.Event(COMPOSE_DONE, path=path, error=error))

    def on_capture_done(self, event):
        self.app.flash.off()
        if event.error:
            print("Capture failed:", event.error)
            self.app.show_toast("Capture failed")
            self.app.change_scene("camera")
            return
        if not self.strip:
            self.app.change_scene("review", photo=event.path)
            return
        self.parts.append(event.path)
        if len(self.parts) < self.total:
            self.start_countdown(settings.STRIP_GAP_SECONDS)
        else:
            self.state = "composing"
            self.elapsed = 0.0
            threading.Thread(target=self._compose_worker, args=(list(self.parts),), daemon=True).start()

    def on_compose_done(self, event):
        if event.error:
            print("Strip failed:", event.error)
            self.app.show_toast("Could not make the strip")
            self.app.change_scene("camera")
        else:
            self.app.change_scene("review", photo=event.path)

    def cancel(self):
        for part in self.parts:
            storage.delete_photo(part)
        self.app.change_scene("camera")

    # --- scene interface ----------------------------------------------------
    def handle_event(self, event):
        if event.type == CAPTURE_DONE and self.state == "capturing":
            self.on_capture_done(event)
        elif event.type == COMPOSE_DONE and self.state == "composing":
            self.on_compose_done(event)
        elif self.state == "countdown":
            if event.type == BUTTON_PRESSED:
                self.start_capture()  # press again to skip the wait
            else:
                self.cancel_button.handle_event(event)

    def update(self, dt):
        self.elapsed += dt
        if self.state != "countdown":
            return
        self.time_left -= dt
        if self.use_flash and self.duration > 0:
            if self.time_left <= FLASH_LEAD:
                self.app.flash.on()
            else:
                self.app.flash.progress(1 - self.time_left / self.duration)
        if self.time_left <= 0:
            self.start_capture()

    def draw(self, screen):
        area = screen.get_rect()
        if self.state == "countdown":
            frame = self.app.camera.get_preview()
            if frame is not None:
                ui.blit_fill(screen, frame)
            else:
                screen.fill(settings.BLACK)
            number = ui.shadow_text(str(max(1, math.ceil(self.time_left))), 160, offset=4)
            screen.blit(number, number.get_rect(center=area.center))
            self.cancel_button.draw(screen)
        elif self.state == "capturing":
            if self.use_flash:
                screen.fill(settings.WHITE)  # the screen faces the subject: it is a fill light
            else:
                if self.last_frame is not None:
                    ui.blit_fill(screen, self.last_frame)
                ui.panel(screen, area, settings.BLACK, alpha=120, radius=0)
        else:  # composing
            screen.fill(settings.BG_COLOR)
            dots = "." * (int(self.elapsed * 3) % 4)
            msg = ui.text("Making your strip" + dots, 32)
            screen.blit(msg, msg.get_rect(midleft=(area.centerx - 130, area.centery)))

        if self.strip and self.state != "composing":
            count = ui.shadow_text(f"{len(self.parts) + 1} / {self.total}", 26)
            screen.blit(count, count.get_rect(topright=(area.right - 10, 8)))

    def on_exit(self):
        self.app.flash.off()
