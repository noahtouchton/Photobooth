"""The physical shutter button on GPIO 26 (pin 37).

gpiozero calls when_pressed on its own thread, so the callback only posts a
BUTTON_PRESSED event; the main loop does the rest. On a computer without GPIO
this quietly does nothing and the keyboard (space / enter) stands in.
"""

import pygame

import settings
from events import BUTTON_PRESSED


def _post_press():
    pygame.event.post(pygame.event.Event(BUTTON_PRESSED))


class ShutterButton:
    def __init__(self):
        self.button = None
        try:
            from gpiozero import Button
            self.button = Button(settings.BUTTON_PIN, pull_up=True,
                                 bounce_time=settings.BUTTON_BOUNCE)
            self.button.when_pressed = _post_press
            print(f"Shutter button on GPIO {settings.BUTTON_PIN}")
        except Exception as exc:  # no gpiozero, or not a Pi
            print(f"No GPIO button ({exc.__class__.__name__}); use space or enter")

    def close(self):
        if self.button is not None:
            self.button.close()
