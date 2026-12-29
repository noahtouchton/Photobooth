"""Camera backends with one interface:

    cam.start()                 begin the live preview
    cam.get_preview()           newest preview frame as a pygame Surface, or None
    cam.capture(path)           save a full-size JPEG (blocking; run it on a thread)
    cam.stop()

PiCamera uses picamera2 (the Pi camera module, libcamera stack). OpenCVCamera
uses a webcam (handy on a laptop). FakeCamera draws a moving test pattern, so
the app runs anywhere. open_camera() picks the first one that works.

Each backend grabs preview frames on its own thread, so the main loop never
waits for the camera. A lock keeps a capture and a preview grab from using the
camera at the same time.
"""

import math
import threading
import time

import pygame

import settings

# pygame 2.1.3 renamed fromstring to frombytes; the Pi may have an older pygame
_frombytes = getattr(pygame.image, "frombytes", None) or pygame.image.fromstring


class _ThreadedCamera:
    name = "camera"

    def __init__(self):
        self._lock = threading.Lock()
        self._latest = None
        self._running = False
        self._thread = None

    # --- implemented by each backend ---
    def _open_preview(self):
        pass

    def _grab(self):
        """Return one preview frame as a Surface (called on the grab thread)."""
        raise NotImplementedError

    def _capture(self, path):
        raise NotImplementedError

    def _close(self):
        pass

    # --- shared ---
    def start(self):
        self._open_preview()
        self._running = True
        self._thread = threading.Thread(target=self._grab_loop, daemon=True)
        self._thread.start()

    def _grab_loop(self):
        while self._running:
            try:
                with self._lock:
                    frame = self._grab()
                if frame is not None:
                    if settings.MIRROR_PREVIEW:
                        frame = pygame.transform.flip(frame, True, False)
                    self._latest = frame
            except Exception as exc:
                print("Preview grab failed:", exc)
                time.sleep(0.5)
            time.sleep(0.001)  # let a waiting capture take the lock

    def get_preview(self):
        return self._latest

    def capture(self, path):
        with self._lock:
            self._capture(path)

    def stop(self):
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2)
        self._close()


class PiCamera(_ThreadedCamera):
    name = "picamera2"

    def __init__(self):
        super().__init__()
        from picamera2 import Picamera2
        from libcamera import Transform

        self.cam = Picamera2()
        transform = Transform(hflip=settings.CAMERA_HFLIP, vflip=settings.CAMERA_VFLIP)
        # "BGR888" in picamera2 means the bytes are in R, G, B order, which is
        # what pygame calls "RGB". (RGB888 would give B, G, R: swapped colours.)
        self.preview_config = self.cam.create_preview_configuration(
            main={"size": settings.PREVIEW_SIZE, "format": "BGR888"},
            transform=transform)
        self.cam.align_configuration(self.preview_config)
        self.still_config = self.cam.create_still_configuration(transform=transform)
        self.size = self.preview_config["main"]["size"]

    def _open_preview(self):
        self.cam.configure(self.preview_config)
        self.cam.start()

    def _grab(self):
        array = self.cam.capture_array("main")
        width, height = self.size
        # tobytes() makes a packed copy (the array can have row padding)
        return _frombytes(array[:, :width].tobytes(), (width, height), "RGB")

    def _capture(self, path):
        self.cam.switch_mode_and_capture_file(self.still_config, str(path))

    def _close(self):
        self.cam.stop()
        self.cam.close()


class OpenCVCamera(_ThreadedCamera):
    name = "opencv"

    def __init__(self, index=0):
        super().__init__()
        import cv2

        self.cv2 = cv2
        self.cap = cv2.VideoCapture(index)
        if not self.cap.isOpened():
            raise RuntimeError("no webcam")
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self._last_bgr = None

    def _grab(self):
        ok, bgr = self.cap.read()
        if not ok:
            return None
        self._last_bgr = bgr
        rgb = self.cv2.cvtColor(bgr, self.cv2.COLOR_BGR2RGB)
        height, width = rgb.shape[:2]
        return _frombytes(rgb.tobytes(), (width, height), "RGB")

    def _capture(self, path):
        ok, bgr = self.cap.read()
        if not ok:
            bgr = self._last_bgr
        if bgr is None:
            raise RuntimeError("webcam returned no frame")
        self.cv2.imwrite(str(path), bgr)

    def _close(self):
        self.cap.release()


class FakeCamera(_ThreadedCamera):
    name = "fake"

    def _pattern(self, size):
        width, height = size
        surface = pygame.Surface(size)
        t = time.monotonic()
        for i in range(8):  # moving colour bands
            hue = (i * 45 + t * 40) % 360
            color = pygame.Color(0)
            color.hsva = (hue, 55, 70, 100)
            pygame.draw.rect(surface, color, (i * width // 8, 0, width // 8 + 1, height))
        cx = width / 2 + math.sin(t) * width / 4
        pygame.draw.circle(surface, (240, 240, 240), (int(cx), height // 2), height // 5)
        pygame.draw.circle(surface, (30, 30, 30), (int(cx), height // 2), height // 5, max(2, height // 60))
        return surface

    def _grab(self):
        time.sleep(1 / 30)
        return self._pattern(settings.PREVIEW_SIZE)

    def _capture(self, path):
        time.sleep(0.4)  # pretend the sensor takes a moment
        pygame.image.save(self._pattern((1600, 1200)), str(path))


def open_camera(preferred="auto"):
    """Return a started camera. preferred: auto, picamera2, opencv or fake."""
    order = {
        "auto": [PiCamera, OpenCVCamera, FakeCamera],
        "picamera2": [PiCamera, FakeCamera],
        "opencv": [OpenCVCamera, FakeCamera],
        "fake": [FakeCamera],
    }[preferred]
    for backend in order:
        try:
            camera = backend()
            camera.start()
            print("Camera:", camera.name)
            return camera
        except Exception as exc:
            print(f"Camera {backend.name} unavailable: {exc.__class__.__name__}: {exc}")
    raise RuntimeError("no camera backend worked")
