"""Run slow work (Wi-Fi scans, Bluetooth, printing) on a thread and report back
to the main loop with an event, so the screen never freezes."""

import threading

import pygame


def run_async(event_type, func, *args, **extra):
    """Call func(*args) on a thread, then post event_type with .result and .error
    (None, or the exception's message) plus any extra attributes."""

    def worker():
        result, error = None, None
        try:
            result = func(*args)
        except Exception as exc:  # reported to the scene, not raised
            error = exc
        pygame.event.post(pygame.event.Event(event_type, result=result, error=error, **extra))

    threading.Thread(target=worker, daemon=True).start()
