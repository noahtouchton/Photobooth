import subprocess

import pygame

import settings
import storage
import ui
from events import BUTTON_PRESSED, PRINT_DONE
from hardware.button import ShutterButton
from hardware.camera import open_camera
from hardware.flash import FlashRing
from hardware.printer import PrintService
from scenes.camera_view import CameraScene
from scenes.gallery import GalleryScene
from scenes.menu import MenuScene
from scenes.printer import PrinterScene
from scenes.review import ReviewScene
from scenes.shoot import ShootScene
from scenes.wifi import WifiScene
from user_settings import UserSettings


class App:
    SCENES = {
        "camera": CameraScene,
        "shoot": ShootScene,
        "review": ReviewScene,
        "menu": MenuScene,
        "gallery": GalleryScene,
        "wifi": WifiScene,
        "printer": PrinterScene,
    }

    def __init__(self, fullscreen=False, camera="auto", on_pi=False):
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        if fullscreen:
            # Always lay out at 480 x 320 and let SDL scale to whatever the HDMI
            # output is (720 x 480 on the Pi: HDMI can't carry 480 x 320 itself).
            self.screen = pygame.display.set_mode(settings.SCREEN_SIZE, pygame.FULLSCREEN | pygame.SCALED)
            pygame.mouse.set_visible(False)  # touch screen: no pointer
        else:
            self.screen = pygame.display.set_mode(settings.SCREEN_SIZE)

        self.on_pi = on_pi
        self.clock = pygame.time.Clock()
        self.running = True
        self.power_off_requested = False

        storage.ensure_dirs()
        self.prefs = UserSettings()
        self.toast = ui.Toast()
        self.flash = FlashRing()
        self.flash.off()
        self.button = ShutterButton()
        self.printer = PrintService(self)
        self.camera = open_camera(camera)

        self.scene = None
        self.change_scene("camera")

    def change_scene(self, name, **kwargs):
        if self.scene is not None:
            self.scene.on_exit()
        self.scene = self.SCENES[name](self, **kwargs)

    def show_toast(self, message, seconds=2.0):
        self.toast.show(message, seconds)

    def request_power_off(self):
        self.power_off_requested = True
        self.running = False

    def run(self):
        try:
            while self.running:
                dt = self.clock.tick(settings.FPS) / 1000
                self.handle_events()
                self.scene.update(dt)
                self.toast.update(dt)
                self.scene.draw(self.screen)
                self.toast.draw(self.screen, getattr(self.scene, "toast_bottom", None))
                pygame.display.flip()
        finally:
            self.shutdown()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
            elif (event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN)
                    and not getattr(self.scene, "wants_text", False)):
                # keyboard stand-in for the shutter button (except while typing)
                pygame.event.post(pygame.event.Event(BUTTON_PRESSED))
            elif event.type == PRINT_DONE:
                self.printer.on_done(event)  # any screen: a print can finish anywhere
            else:
                self.scene.handle_event(event)

    def shutdown(self):
        if self.scene is not None:
            self.scene.on_exit()
        self.flash.close()
        self.button.close()
        self.camera.stop()
        pygame.quit()
        if self.power_off_requested and self.on_pi:
            subprocess.run(["sudo", "shutdown", "-h", "now"])
