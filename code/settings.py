"""Fixed settings for the camera. Things the user changes on the device
(mode, timer, flash) live in user_settings.py instead."""

from pathlib import Path

# --- Display ---------------------------------------------------------------
# The MPI3508 is 480 x 320. On the Pi the app goes fullscreen and uses the
# display's real size; on a desktop it opens a window this size.
SCREEN_SIZE = (480, 320)
FPS = 30
TITLE = "Photobooth"

# --- Colors (R, G, B) ------------------------------------------------------
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (140, 140, 150)
BG_COLOR = (20, 20, 30)
PANEL = (35, 35, 48)
ACCENT = (255, 190, 60)
DANGER = (220, 70, 70)

# --- Hardware --------------------------------------------------------------
BUTTON_PIN = 26            # shutter button, pin 37; other leg to GND pin 39 (internal pull-up)
BUTTON_BOUNCE = 0.05       # seconds

RING_LED_COUNT = 8         # 8-LED WS2812 ring on GPIO 12 (pin 32), driven by tools/flashd.py
RING_BRIGHTNESS = 0.3      # 8 LEDs at full white draw ~0.5 A from the Pi 5 V pin
FLASHD_ADDRESS = ("127.0.0.1", 5005)

# Camera: the live preview is small and fast, the saved photo is full size.
PREVIEW_SIZE = (480, 360)  # 4:3 like the sensor; cropped to fill the 3:2 screen
MIRROR_PREVIEW = True      # the lens faces the subject, so show a mirror image
CAMERA_HFLIP = False       # flip the sensor itself if the module is mounted rotated
CAMERA_VFLIP = False

# --- Shooting --------------------------------------------------------------
STRIP_SHOTS = 4
STRIP_GAP_SECONDS = 3      # countdown before each strip shot after the first
REVIEW_SECONDS = 10        # review screen returns to the camera after this
TIMER_CHOICES = [0, 3, 5, 10]

# --- Paths -----------------------------------------------------------------
BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"
FONT_PATH = ASSETS_DIR / "fonts" / "main.ttf"   # optional; default font if missing
PHOTOS_DIR = BASE_DIR / "photos"
PREVIEWS_DIR = PHOTOS_DIR / ".previews"         # screen-size copies for the gallery
PARTS_DIR = PHOTOS_DIR / ".parts"               # the single frames of each strip
USER_SETTINGS_FILE = BASE_DIR / "user_settings.json"
