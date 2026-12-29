"""Custom pygame event types. Anything that happens outside the main loop
(the GPIO button thread, a capture thread) reports back by posting one of these."""

import pygame

BUTTON_PRESSED = pygame.event.custom_type()   # shutter button (or space/enter)
CAPTURE_DONE = pygame.event.custom_type()     # attrs: path, error
COMPOSE_DONE = pygame.event.custom_type()     # attrs: path, error
FLASH_TEST_END = pygame.event.custom_type()   # menu: end of the flash test blink
WIFI_RESULT = pygame.event.custom_type()      # attrs: action, result, error (tasks.run_async)
PRINTER_RESULT = pygame.event.custom_type()   # attrs: action, result, error (printer screen)
PRINT_DONE = pygame.event.custom_type()       # attrs: result, error (handled by the App)
